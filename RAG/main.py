import json
import logging
import os
import re
from contextlib import asynccontextmanager
from pathlib import Path
from uuid import uuid4

from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException, Request
from pydantic import BaseModel, Field
from sqlalchemy import Column, Engine, MetaData, Table, URL, create_engine, inspect
from sqlalchemy.exc import SQLAlchemyError
from sqlglot import exp, parse
from sqlglot.errors import OptimizeError, ParseError
from sqlglot.optimizer.qualify import qualify

from langchain_community.utilities import SQLDatabase
from langchain_community.vectorstores import Chroma
from langchain_core.example_selectors import SemanticSimilarityExampleSelector
from langchain_core.prompts import FewShotPromptTemplate, PromptTemplate
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_huggingface import HuggingFaceEmbeddings

from RAG.few_shots import few_shots

logger = logging.getLogger(__name__)
MAX_ROWS = 50
CATALOG_SCHEMA = {
    "products": {
        "id": "INT",
        "seller_id": "INT",
        "product_name": "VARCHAR",
        "product_description": "TEXT",
        "price": "DECIMAL",
        "special_offer": "VARCHAR",
        "created_at": "TIMESTAMP",
        "category": "VARCHAR",
        "stock": "INT",
        "status": "VARCHAR",
        "updated_at": "TIMESTAMP",
    },
    "categories": {"category_id": "INT", "name": "VARCHAR"},
}
PUBLIC_SCHEMA = {
    "ai_public_products": {
        "id": "INT",
        "product_name": "VARCHAR",
        "product_description": "TEXT",
        "price": "DECIMAL",
        "special_offer": "VARCHAR",
        "category": "VARCHAR",
        "availability": "VARCHAR",
    },
}
PUBLIC_EXAMPLES = [
    {
        "Question": "Show me cinnamon products.",
        "SQLQuery": "SELECT id AS product_id, product_name, price, special_offer, availability FROM ai_public_products WHERE LOWER(product_name) LIKE '%cinnamon%' ORDER BY price LIMIT 8",
    },
    {
        "Question": "Show me seed products that are in stock.",
        "SQLQuery": "SELECT id AS product_id, product_name, price, special_offer, availability FROM ai_public_products WHERE category = 'Seeds' AND availability = 'In stock' ORDER BY price LIMIT 8",
    },
    {
        "Question": "Find affordable coffee in stock.",
        "SQLQuery": "SELECT id AS product_id, product_name, price, special_offer, availability FROM ai_public_products WHERE LOWER(product_name) LIKE '%coffee%' AND availability = 'In stock' ORDER BY price LIMIT 8",
    },
]
ALLOWED_NODES = frozenset(
    """
    select from table tablealias identifier column alias distinct where group having
    order ordered limit subquery join and or not eq neq gt gte lt lte is in between
    like add sub mul div neg paren count sum avg min max round coalesce nullif
    trim lower upper case if literal null boolean star
    """.split()
)


def required_env(name: str) -> str:
    value = os.getenv(name)
    if not value:
        raise RuntimeError(f"Set {name} in RAG/.env.local or in the server environment.")
    return value


def create_catalog_engine(*, public: bool = False) -> Engine:
    return create_engine(
        URL.create(
            "mysql+pymysql",
            username="agrilink_public_reader" if public else "agrilink_reader",
            password=required_env("AGRILINK_PUBLIC_READER_PASSWORD" if public else "AGRILINK_READER_PASSWORD"),
            host="127.0.0.1",
            port=3306,
            database="agrilink",
        ),
        connect_args={"connect_timeout": 3, "read_timeout": 5},
        pool_pre_ping=True,
    )


def create_database(engine: Engine) -> SQLDatabase:
    metadata = MetaData()
    inspector = inspect(engine)

    for table_name, allowed_columns in CATALOG_SCHEMA.items():
        columns = [
            Column(column["name"], column["type"], nullable=column["nullable"])
            for column in inspector.get_columns(table_name)
            if column["name"] in allowed_columns
        ]
        Table(table_name, metadata, *columns)

    return SQLDatabase(
        engine,
        metadata=metadata,
        include_tables=list(CATALOG_SCHEMA),
        sample_rows_in_table_info=0,
        lazy_table_reflection=True,
    )



def validate_catalog_sql(sql: str, *, public: bool = False) -> str:
    schema = PUBLIC_SCHEMA if public else CATALOG_SCHEMA
    try:
        statements = parse(sql, read="mysql")
        if len(statements) != 1 or not isinstance(statements[0], exp.Select):
            raise ValueError("Expected a single SELECT query.")
        statement = statements[0]

        allowed_nodes = ALLOWED_NODES - {"join", "subquery"} if public else ALLOWED_NODES
        if any(node.key not in allowed_nodes for node in statement.walk()):
            raise ValueError("The query uses an unsupported SQL operation.")

        tables = list(statement.find_all(exp.Table))
        if not tables or any(
            not isinstance(table.this, exp.Identifier)
            or table.catalog
            or table.db
            or table.name not in schema
            for table in tables
        ):
            raise ValueError("The query references a table outside the catalog.")

        if any(not isinstance(star.parent, exp.Count) for star in statement.find_all(exp.Star)):
            raise ValueError("Select named columns instead of using a wildcard.")

        statement = qualify(
            statement,
            dialect="mysql",
            schema=schema,
            expand_stars=False,
            validate_qualify_columns=True,
        )

        limit = statement.args.get("limit")
        if limit is None:
            count = MAX_ROWS
        else:
            value = limit.expression
            if not isinstance(value, exp.Literal) or not value.is_int or int(value.this) < 1:
                raise ValueError("Expected a positive integer row limit.")
            count = min(int(value.this), MAX_ROWS)
        return statement.limit(count).sql(dialect="mysql", comments=False)
    except (ParseError, OptimizeError) as error:
        raise ValueError("The query could not be validated against the catalog.") from error


def create_query_prompt(examples, embeddings, instructions: str) -> FewShotPromptTemplate:
    vectorstore = Chroma.from_texts(
        texts=[example["Question"] for example in examples],
        embedding=embeddings,
        metadatas=examples,
        collection_name=f"agrilink_examples_{uuid4().hex}",
    )
    return FewShotPromptTemplate(
        example_selector=SemanticSimilarityExampleSelector(
            vectorstore=vectorstore,
            k=2,
            input_keys=["question"],
        ),
        example_prompt=PromptTemplate.from_template("Question: {Question}\nSQL: {SQLQuery}"),
        prefix=instructions,
        suffix="Schema:\n{schema}\n\nQuestion: {question}\nSQL:",
        input_variables=["schema", "question"],
    )


@asynccontextmanager
async def lifespan(app: FastAPI):
    load_dotenv(Path(__file__).with_name(".env.local"), interpolate=False)
    api_key = required_env("GOOGLE_API_KEY")
    public_engine = create_catalog_engine(public=True)
    engine = None
    try:
        with public_engine.connect() as connection:
            connection.exec_driver_sql("SELECT id FROM ai_public_products LIMIT 1")

        embeddings = HuggingFaceEmbeddings(
            model_name="sentence-transformers/all-MiniLM-L6-v2"
        )
        if os.getenv("AGRILINK_READER_PASSWORD"):
            engine = create_catalog_engine()
            database = create_database(engine)
            examples = {}
            for example in few_shots:
                try:
                    validate_catalog_sql(example["SQLQuery"])
                except ValueError:
                    continue
                examples.setdefault(example["Question"], example)
            if len(examples) >= 2:
                app.state.query_prompt = create_query_prompt(
                    list(examples.values()),
                    embeddings,
                    (
                        "Write one MariaDB SELECT for the AgriLink product catalog. "
                        "Use only the supplied schema, return plain SQL without Markdown. "
                        "Use COUNT(*) for listings and SUM(stock) for inventory units. "
                        "For orders, payments, customer data, seller revenue, or questions "
                        "the schema cannot answer, return exactly OUT_OF_SCOPE."
                    ),
                )
                app.state.schema = database.get_table_info()
                app.state.engine = engine
        app.state.public_prompt = create_query_prompt(
            PUBLIC_EXAMPLES,
            embeddings,
            (
                "Write one MariaDB SELECT for public AgriLink product discovery. "
                "Use only the supplied schema and return plain SQL without Markdown. "
                "For product lists include id AS product_id, product_name, price and availability. "
                "Availability is 'In stock' or 'Out of stock'. Prices in the schema are listed prices. "
                "Return OUT_OF_SCOPE for private stock quantities, orders, payments, "
                "customer details, seller revenue, or questions outside the public catalog."
            ),
        )
        app.state.public_schema = "\n".join(
            f"{table}({', '.join(columns)})" for table, columns in PUBLIC_SCHEMA.items()
        )
        app.state.public_engine = public_engine
        app.state.llm = ChatGoogleGenerativeAI(
            model="gemini-3.5-flash-lite",
            api_key=api_key,
            temperature=0,
            max_retries=2,
            timeout=20,
        )
        yield
    finally:
        public_engine.dispose()
        if engine is not None:
            engine.dispose()


app = FastAPI(title="AgriLink Catalog Q&A", lifespan=lifespan)


class AskRequest(BaseModel):
    question: str = Field(min_length=1, max_length=500)


@app.post("/ask")
def ask(payload: AskRequest, request: Request):
    return answer_catalog_question(payload, request)


@app.post("/public/ask")
def ask_public(payload: AskRequest, request: Request):
    return answer_catalog_question(payload, request, public=True)


def answer_catalog_question(payload: AskRequest, request: Request, *, public: bool = False):
    question = payload.question.strip()
    if not question:
        raise HTTPException(status_code=422, detail="Enter a catalog question.")

    service = request.app.state
    if not public and not getattr(service, "engine", None):
        raise HTTPException(status_code=503, detail="The seller catalog connection is not configured.")
    try:
        template, schema = (service.public_prompt, service.public_schema) if public else (service.query_prompt, service.schema)
        prompt = template.format(schema=schema, question=question)
        generated = service.llm.invoke(prompt).text.strip()
    except Exception:
        logger.warning("Catalog query generation failed.")
        raise HTTPException(status_code=503, detail="The AI service is temporarily unavailable.")

    if generated == "OUT_OF_SCOPE":
        raise HTTPException(status_code=422, detail="This service answers product catalog questions only.")

    fenced = re.fullmatch(r"```(?:sql)?\s*([\s\S]+?)\s*```", generated, flags=re.IGNORECASE)
    try:
        sql = validate_catalog_sql(fenced.group(1) if fenced else generated, public=public)
    except ValueError:
        raise HTTPException(status_code=422, detail="Could not create a supported catalog query.")

    try:
        engine = service.public_engine if public else service.engine
        with engine.connect() as connection:
            result = connection.exec_driver_sql(f"SET STATEMENT max_statement_time=3 FOR {sql}")
            columns = list(result.keys())
            rows = [dict(row) for row in result.mappings()]
    except SQLAlchemyError:
        logger.warning("Catalog query execution failed.")
        raise HTTPException(status_code=503, detail="The catalog query could not be completed.")

    if not rows:
        return {"answer": "No matching catalog results were found.", "columns": columns, "rows": []}

    try:
        answer = service.llm.invoke([
            ("system", "Answer the catalog question using only the supplied query rows."),
            ("human", f"Question: {question}\nRows: {json.dumps(rows, default=str)}"),
        ]).text.strip()
    except Exception:
        logger.warning("Catalog answer generation failed.")
        answer = ""

    return {
        "answer": answer or "The catalog results are shown below.",
        "columns": columns,
        "rows": rows,
    }


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="Run or test AgriLink Catalog Q&A.")
    parser.add_argument("question", nargs="?", help="Send one question to POST /ask and exit.")
    args = parser.parse_args()

    if args.question is None:
        import uvicorn

        uvicorn.run(app, host="127.0.0.1", port=8000)
    else:
        from fastapi.testclient import TestClient

        with TestClient(app) as client:
            response = client.post("/ask", json={"question": args.question})

        print(f"HTTP {response.status_code}")
        print(json.dumps(response.json(), indent=2, ensure_ascii=False))
        raise SystemExit(0 if response.is_success else 1)
