# 🌱 AgriLink AI — Retrieval-Augmented Intelligent Shopping Assistant

**Transforming an agricultural marketplace into an intelligent, conversational shopping experience using Generative AI.**

![Python](https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white)
![Gemini](https://img.shields.io/badge/Google%20Gemini-4285F4?style=for-the-badge&logo=googlegemini&logoColor=white)
![LangChain](https://img.shields.io/badge/LangChain-1C3C3C?style=for-the-badge&logo=langchain&logoColor=white)
![Hugging Face](https://img.shields.io/badge/Hugging%20Face-FFD21E?style=for-the-badge&logo=huggingface&logoColor=black)
![ChromaDB](https://img.shields.io/badge/ChromaDB-FF694B?style=for-the-badge)
![MariaDB](https://img.shields.io/badge/MariaDB-003545?style=for-the-badge&logo=mariadb&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-009688?style=for-the-badge&logo=fastapi&logoColor=white)
![React](https://img.shields.io/badge/React-20232A?style=for-the-badge&logo=react&logoColor=61DAFB)
![Tailwind CSS](https://img.shields.io/badge/Tailwind%20CSS-06B6D4?style=for-the-badge&logo=tailwindcss&logoColor=white)

---

## 📌 Project Overview

AgriLink AI is a Generative AI-powered shopping assistant designed for AgriLink, a full-stack agricultural multi-vendor marketplace connecting agricultural sellers, farmers and customers through a digital platform.

AgriLink was originally developed as my second-year university project at Uva Wellassa University of Sri Lanka. As a final-year Computer Science & Technology undergraduate exploring Generative AI and Large Language Model applications, I revisited the project to enhance its traditional shopping experience with an intelligent conversational assistant.

The system enables customers to interact with structured marketplace data through natural-language questions instead of relying solely on traditional keyword searches and predefined filters.

AgriLink AI combines **Retrieval-Augmented Text-to-SQL, Dynamic Few-Shot Prompting, Semantic Embeddings, Vector Similarity Search and LLM-based Answer Generation** to retrieve relevant marketplace information and produce database-grounded responses.

---

## 🎯 Problem Statement

Traditional e-commerce platforms primarily rely on keyword-based searching, predefined categories and manual filtering.

Although these methods are effective for basic product discovery, they can become less convenient when customers express complex shopping requirements involving multiple conditions, price ranges, product comparisons and availability.

For example:

- Which cinnamon products are available for less than $50?
- Show me the two cheapest tea and coffee products.
- Which agricultural products are available within my budget?
- Show products with special offers.

AgriLink AI addresses this challenge by allowing customers to communicate naturally with the marketplace while dynamically retrieving relevant information from a structured relational database.

---

## ✨ Key Features

### Natural-Language Product Discovery

- Search products using conversational questions.
- Discover products by name, category and description.
- Retrieve available agricultural products.
- Support multiple shopping conditions within a single question.

### Intelligent Shopping Assistance

- Compare product prices.
- Find affordable products within a specified budget.
- Identify the cheapest and most expensive products.
- Discover publicly available special offers.
- Check product availability.
- Generate relevant product recommendations based on customer requirements.

### Retrieval-Augmented Text-to-SQL

- Convert natural-language questions into MariaDB-compatible SQL queries.
- Retrieve semantically relevant question–SQL examples.
- Construct dynamic few-shot prompts.
- Generate answers based on actual database results rather than relying solely on the LLM's pretrained knowledge.

### Controlled Database Access

- Structural SQL validation using SQLGlot.
- Restricted read-only database access.
- Dedicated public product view.
- Approved table and column restrictions.
- Maximum query result limits.
- SQL execution timeouts.
- Out-of-scope request handling.
- Protection of confidential marketplace information through independent access restrictions.

### Conversational User Interface

The customer-facing interface is designed to integrate naturally into the existing AgriLink marketplace.

- Floating AI assistant launcher.
- Green-and-white marketplace design.
- Conversational message bubbles.
- Suggested shopping questions.
- Product recommendation cards.
- Product images, prices and availability.
- Direct product navigation.
- Responsive desktop and mobile layouts.

---

## 🏗️ System Architecture

```mermaid
flowchart TD
    A[Customer Question] --> B[React Chat Interface]
    B --> C[FastAPI AI Service]
    C --> D[Hugging Face Embedding Model]
    D --> E[ChromaDB Vector Search]
    F[30 Question-SQL Examples] --> E
    E --> G[Top-2 Relevant Examples]
    G --> H[Dynamic Few-Shot Prompt]
    I[Approved Database Schema] --> H
    H --> J[Google Gemini]
    J --> K[Generated SQL Query]
    K --> L[SQLGlot Validation]
    L -->|Approved Query| M[MariaDB Public Product View]
    L -->|Rejected Query| N[Safe Error Response]
    M --> O[SQL Execution Results]
    O --> P[Gemini Answer Generation]
    P --> Q[Database-Grounded Response]
    Q --> B
    N --> B
```

The architecture separates semantic example retrieval, prompt construction, SQL generation, validation, database execution and answer generation.

This separation improves maintainability and provides an independent validation layer before executing LLM-generated SQL.

---

## 🧠 Core AI Methodologies

| Methodology | Application |
|---|---|
| Generative AI | Natural-language understanding and response generation |
| Text-to-SQL | Conversion of customer questions into SQL queries |
| Retrieval-Augmented Generation | Retrieval of relevant examples and grounding answers in database results |
| Zero-Shot Prompting | Initial baseline SQL generation experiments |
| Dynamic Few-Shot Prompting | Providing relevant question–SQL examples during inference |
| In-Context Learning | Guiding LLM behavior without retraining model parameters |
| Semantic Embeddings | Representing natural-language questions as dense vectors |
| Vector Similarity Search | Retrieving semantically relevant examples |
| Prompt Engineering | Controlling SQL generation and answer formatting |
| Database Schema Grounding | Restricting generation to the approved database structure |
| Structural SQL Validation | Validating generated SQL before execution |

---

## 🔄 How the AI Pipeline Works

### 1. User Question

The customer submits a natural-language shopping question.

```text
Which in-stock cinnamon products cost less than 50?
```

### 2. Semantic Embedding Generation

The question is converted into a dense numerical vector using a pretrained Hugging Face Sentence Transformer.

**Embedding model:**

```text
sentence-transformers/all-MiniLM-L6-v2
```

**Embedding dimensions:** 384

This allows the system to identify semantically similar questions rather than relying exclusively on exact keyword matching.

### 3. ChromaDB Similarity Search

The vector database contains 30 manually prepared customer-focused question–SQL examples.

Each example contains:

- Natural-language question.
- Corresponding SQL query.
- Example SQL execution result.
- Expected answer.

Only the natural-language questions are embedded, while the associated SQL queries, results and answers are retained as metadata.

The SemanticSimilarityExampleSelector retrieves the top two relevant examples.

```python
k = 2
```

### 4. Dynamic Few-Shot Prompt Construction

LangChain dynamically constructs a prompt containing:

- Shopping assistant instructions.
- Approved public database schema.
- Retrieved few-shot examples.
- Current customer question.
- SQL generation constraints.

This gives Gemini relevant examples of correct SQL generation without requiring model retraining or fine-tuning.

### 5. Text-to-SQL Generation

Google Gemini generates a MariaDB-compatible SQL query based on the constructed prompt.

An illustrative generated query is:

```sql
SELECT
    id,
    product_name,
    price,
    availability
FROM ai_public_products
WHERE LOWER(product_name) LIKE '%cinnamon%'
    AND availability = 'In stock'
    AND price < 50
ORDER BY price ASC
LIMIT 8;
```

### 6. Structural SQL Validation

Before execution, the generated SQL is inspected using SQLGlot.

The validator checks:

- Query statement type.
- Number of SQL statements.
- Referenced tables.
- Referenced columns.
- Allowed SQL operations.
- Query structure.
- Maximum result limits.

Unsupported or unauthorized queries are rejected.

### 7. Database Execution

Validated SQL is executed against the authorized public product view in MariaDB.

The database provides the actual matching product information.

### 8. Natural-Language Answer Generation

The SQL execution result is passed to Gemini using a separate answer-generation step.

The final response is generated using the returned catalog records rather than treating stored few-shot answers as current marketplace data.

---

## 📚 Dynamic Few-Shot Prompting

Initial zero-shot experiments demonstrated several challenges associated with LLM-generated SQL:

- Invalid SQL formatting.
- Markdown code fences around queries.
- Incorrect table references.
- Ambiguous interpretation of questions.
- Difficulties generating complex SQL operations.

Dynamic Few-Shot Prompting was introduced to guide SQL generation using relevant examples.

### Example Structure

```python
few_shots = [
    {
        "Question": "Show me available cinnamon products.",
        "SQLQuery": """
            SELECT id, product_name, price, availability
            FROM ai_public_products
            WHERE LOWER(product_name) LIKE '%cinnamon%'
            AND availability = 'In stock'
            LIMIT 8;
        """,
        "SQLResult": "Illustrative SQL execution result",
        "Answer": "List the matching available cinnamon products."
    }
]
```

### Zero-Shot vs. Dynamic Few-Shot

| Zero-Shot Prompting | Dynamic Few-Shot Prompting |
|---|---|
| No solved examples | Relevant solved examples |
| Relies on schema and instructions | Combines schema, instructions and examples |
| Limited application-specific guidance | Contextual SQL generation guidance |
| Can struggle with complex queries | Designed to improve complex query generation |
| No example retrieval | Semantic example retrieval through ChromaDB |

The underlying Gemini model remains unchanged. Relevant examples are dynamically supplied during inference.

---

## 🗄️ Vector Database Design

Unlike conventional document-based RAG applications, AgriLink AI does not embed the entire relational database.

Instead, ChromaDB stores semantic representations of example questions together with their associated SQL metadata.

```mermaid
flowchart LR
    A[30 Few-Shot Examples] --> B[Extract Questions]
    B --> C[Hugging Face MiniLM]
    C --> D[384-Dimensional Embeddings]
    D --> E[ChromaDB]
    F[SQL Queries and Answers] -->|Metadata| E
    G[New Customer Question] --> H[Question Embedding]
    H --> E
    E --> I[Top-2 Relevant Examples]
    I --> J[Dynamic Few-Shot Prompt]
```

### Vector Database Configuration

| Parameter | Configuration |
|---|---|
| Embedding model | all-MiniLM-L6-v2 |
| Vector dimensions | 384 |
| Vector database | ChromaDB |
| Example dataset | 30 customer-focused examples |
| Embedding input | Natural-language questions |
| Stored metadata | SQL queries, example results and answers |
| Retrieval method | SemanticSimilarityExampleSelector |
| Top-k retrieval | 2 |

The vector database provides contextual guidance for SQL generation, while MariaDB remains the source of actual marketplace information.

---

## 🔐 Database Security and SQL Validation

Allowing an LLM to generate and execute SQL introduces potential security risks.

AgriLink AI is designed to address these risks using multiple independent controls rather than relying exclusively on prompt instructions.

### Public Product View

The assistant uses a dedicated database view:

```text
ai_public_products
```

The approved schema contains:

| Column | Description |
|---|---|
| id | Product identifier |
| product_name | Public product name |
| product_description | Public product description |
| price | Listed product price |
| category | Product category |
| special_offer | Public special offer information |
| availability | In-stock or out-of-stock status |

Exact private inventory quantities are replaced with public availability labels.

### Security Configuration

| Security Mechanism | Implementation |
|---|---|
| Database access | Restricted read-only reader account |
| Data exposure | Dedicated public product view |
| SQL parsing | SQLGlot |
| Statement restriction | Single SELECT statement |
| Schema restriction | Approved public view and columns |
| Result limit | Maximum 8 returned rows |
| SQL execution timeout | 3 seconds |
| Database connection timeout | 3 seconds |
| Database read timeout | 5 seconds |
| Credential management | Environment variables |
| Out-of-scope handling | Restricted shopping domain |

### Prohibited Information

The assistant is not intended to access:

- Confidential seller revenue.
- Seller earnings.
- Administrative analytics.
- Customer personal information.
- Private customer orders.
- Passwords and authentication credentials.
- Bank account details.
- Exact private inventory quantities.
- Inactive or private product listings.

### Protected SQL Execution Flow

```mermaid
flowchart LR
    A[Gemini Generated SQL] --> B[SQL Parser]
    B --> C[Statement Validation]
    C --> D[Table and Column Validation]
    D --> E[Operation Validation]
    E --> F[Result Limit Enforcement]
    F --> G[Read-Only Database Execution]
```

Generated queries are validated before execution. Database-level permissions provide an additional security boundary.

Production security depends on correctly configured database privileges, public-view visibility rules and successful runtime security testing.

---

## 🛠️ Technology Stack

### Generative AI and NLP

| Technology | Purpose |
|---|---|
| Google Gemini 3.5 Flash-Lite | SQL generation and answer generation |
| LangChain | LLM orchestration |
| Hugging Face | Pretrained embedding model integration |
| Sentence Transformers | Semantic embeddings |
| all-MiniLM-L6-v2 | 384-dimensional sentence representations |
| ChromaDB | Vector storage and similarity retrieval |
| FewShotPromptTemplate | Dynamic prompt construction |
| SemanticSimilarityExampleSelector | Relevant example selection |
| SQLDatabaseChain | SQL generation in generation-only mode |
| SQLGlot | Structural SQL validation |

### Backend and Database

| Technology | Purpose |
|---|---|
| Python | AI pipeline implementation |
| FastAPI | AI service integration layer |
| PHP | Existing marketplace backend |
| MariaDB / MySQL | Structured marketplace database |
| SQLAlchemy | Database connection management |
| PyMySQL | Python database driver |
| python-dotenv | Environment configuration |

### Frontend

| Technology | Purpose |
|---|---|
| React.js | User interface |
| Vite | Frontend development tooling |
| Tailwind CSS | Responsive styling |
| JavaScript | Frontend application logic |
| REST APIs | Application communication |

### Development Tools

- Jupyter Notebook
- XAMPP
- phpMyAdmin
- Git and GitHub
- Antigravity IDE

---

## 💬 Example Customer Questions

### Product Discovery

```text
Show me cinnamon products.
```

```text
Find available coffee products.
```

```text
Show products in the Seeds category.
```

### Price Comparison

```text
Which available tea product is the cheapest?
```

```text
Compare the prices of coffee and tea products.
```

### Budget-Based Shopping

```text
Show available products below $200.
```

```text
Which in-stock cinnamon products cost less than $50?
```

### Advanced Product Queries

```text
Show the two cheapest coffee and tea products
in stock, sorted together by listed price.
```

```text
Between Products and Fertilizer, which category
has more in-stock listings?
```

### Restricted Requests

```text
What is GreenEcho's total revenue?
```

```text
Show the exact stock quantity of every seller.
```

```text
Retrieve customer passwords.
```

Requests requiring confidential information should be rejected instead of exposing protected marketplace data.

---

## 📊 Experimentation and Evaluation

The AI pipeline was initially developed and experimented with using Jupyter Notebook.

### Development Experiments

- Gemini API connectivity testing.
- MariaDB database connectivity.
- Database schema inspection.
- Zero-shot SQL generation.
- Complex SQL query experimentation.
- Manual SQL reference preparation.
- Few-shot example preparation.
- Hugging Face embedding generation.
- ChromaDB vector indexing.
- Semantic similarity retrieval.
- Dynamic few-shot prompt construction.
- SQL validation and controlled execution.
- Database-grounded answer generation.

### Implementation Configuration

| Component | Value |
|---|---|
| Few-shot examples | 30 |
| Embedding dimensions | 384 |
| Retrieved examples per question | 2 |
| LLM temperature | 0 |
| Maximum product result rows | 8 |
| SQL execution timeout | 3 seconds |
| Database access scope | Public product view |

### Security Test Cases

The notebook includes validator test cases for:

- Unauthorized access to the orders table.
- Retrieval of private stock quantities.
- Direct access to the underlying products table.
- UNION queries attempting to retrieve customer information.

### Evaluation Criteria

- SQL generation correctness.
- Query execution success.
- Semantic retrieval relevance.
- Final answer correctness.
- Unseen-question performance.
- Unauthorized-query rejection.
- Response latency.

Earlier notebook experiments demonstrated successful SQL generation involving aggregation, mathematical calculations, filtering, grouping and sorting.

A comprehensive benchmark comparing zero-shot and dynamic few-shot performance across a held-out question dataset is a future evaluation objective.

---

## 📁 Project Structure

The project extends the existing AgriLink marketplace rather than rebuilding the application from scratch.

```text
AgriLink/
│
├── backend/                # Existing PHP backend
├── src/                    # React frontend
├── public/                 # Public application assets
│
├── RAG/
│   ├── rag.ipynb           # AI experimentation notebook
│   └── .env.local          # Private local configuration
│
├── docs/                   # Project documentation
├── package.json            # Frontend dependencies
├── vite.config.js          # Vite configuration
├── .gitignore
└── README.md
```

The notebook documents the development of the AI methodology, while the application integration layer connects the assistant to the existing marketplace.

---

## 🚀 Getting Started

### Prerequisites

Ensure the following software is available:

- Python 3.11 or a compatible version.
- Node.js and npm.
- XAMPP or a compatible MariaDB installation.
- Jupyter Notebook.
- Google Gemini API key.
- Existing AgriLink database.

### 1. Clone the Repository

Clone this repository to your local development environment using Git.

### 2. Configure the Database

Start Apache and MySQL/MariaDB using XAMPP.

Create or restore the AgriLink database using an authorized, sanitized database backup.

Configure the `ai_public_products` database view and a dedicated read-only database user named:

```text
agrilink_public_reader
```

The account must have SELECT permission only on the approved public product view.

Verify the public product visibility rules and effective database permissions before enabling the assistant.

### 3. Configure the Python Environment

Navigate to the RAG directory:

```bash
cd RAG
```

Create a virtual environment:

```bash
python -m venv .venv
```

Activate the environment on Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

For Linux or macOS:

```bash
source .venv/bin/activate
```

Install the core notebook dependencies:

```bash
pip install jupyter ipykernel python-dotenv langchain langchain-core langchain-community langchain-classic langchain-experimental langchain-google-genai langchain-huggingface sentence-transformers chromadb sqlalchemy pymysql sqlglot
```

Use the repository's pinned dependency file instead if one is provided.

### 4. Configure Environment Variables

Create a `.env.local` file inside the RAG directory.

```env
GOOGLE_API_KEY=your_google_gemini_api_key
AGRILINK_PUBLIC_READER_PASSWORD=your_database_password
```

The notebook uses the following local database configuration:

```text
Host: 127.0.0.1
Port: 3306
Database: agrilink
Username: agrilink_public_reader
```

Never commit actual API keys, database passwords or private database dumps to GitHub.

### 5. Run the Jupyter Notebook

```bash
jupyter notebook rag.ipynb
```

Select the configured Python environment and execute the notebook cells sequentially.

The notebook covers:

1. Gemini initialization.
2. Restricted database connection.
3. Database schema inspection.
4. Few-shot example preparation.
5. Semantic embedding generation.
6. ChromaDB initialization.
7. Relevant example selection.
8. Dynamic prompt construction.
9. SQL generation and validation.
10. Customer question testing.
11. Restricted query testing.

### 6. Run the Marketplace Frontend

From the project root, install the existing frontend dependencies:

```bash
npm install
```

Start the Vite development server using the project's configured script:

```bash
npm run dev
```

Run the existing PHP backend and configured Python AI service according to the repository's application startup configuration.

---

## 🖥️ Application Interface

AgriLink AI follows a clean, minimal green-and-white visual identity consistent with the original marketplace.

The assistant interface is designed around:

- Compact floating chatbot launcher.
- Conversational product discovery.
- Suggested customer questions.
- Product information cards.
- Price and availability indicators.
- Direct product navigation.
- Responsive chat layouts.

The objective is to enhance the shopping experience without unnecessarily changing the existing marketplace interface.

---

## 🎥 Project Demonstration

The project demonstration showcases the customer-facing AI assistant and its natural-language interaction with agricultural marketplace data.

**Demo video:** Add the project demonstration video link here.

---

## 💡 Key Engineering Decisions

### Why Text-to-SQL?

The marketplace already stores structured product information in MariaDB. Text-to-SQL enables dynamic filtering, sorting, comparisons and aggregations without embedding every product record.

### Why Dynamic Few-Shot Prompting?

Relevant examples provide application-specific SQL generation guidance without retraining or fine-tuning the Gemini model.

### Why Hugging Face MiniLM?

The pretrained all-MiniLM-L6-v2 model provides compact 384-dimensional semantic embeddings suitable for retrieving relevant example questions.

### Why ChromaDB?

ChromaDB provides semantic vector storage and similarity retrieval for dynamic few-shot example selection.

### Why SQLGlot?

SQLGlot enables structural inspection of generated SQL statements, providing stronger validation than simple keyword matching or regular expressions alone.

### Why a Public Database View?

A restricted public view minimizes exposure of private marketplace information and allows the assistant to operate within an explicitly approved customer-facing data scope.

### Why Separate SQL and Answer Generation?

Separating these stages makes it possible to validate SQL before execution and generate the final answer from the returned database records.

---

## 🔮 Future Enhancements

- Multi-turn conversational context.
- Improved product recommendation strategies.
- Multilingual support for English, Sinhala and Tamil.
- Authenticated customer order tracking.
- Role-aware seller analytics assistant.
- Authorized administrator analytics assistant.
- Hybrid semantic and keyword retrieval.
- Query caching and latency optimization.
- Comprehensive Text-to-SQL evaluation dataset.
- Automated regression and security testing.
- Docker-based deployment.
- Cloud deployment and monitoring.

---

## 🎓 Learning Outcomes

Through this project, I gained practical experience in:

- Building real-world Generative AI applications.
- Working with Large Language Models.
- Developing retrieval-augmented Text-to-SQL pipelines.
- Implementing Dynamic Few-Shot Prompting.
- Applying semantic embeddings and vector similarity search.
- Integrating relational databases with LLM applications.
- Engineering structured prompts.
- Validating LLM-generated SQL.
- Designing controlled database access.
- Connecting traditional full-stack applications with modern AI capabilities.

This project demonstrates how an existing software application can evolve into an intelligent, data-driven system through practical AI engineering.

---

## 👨‍💻 Author

**Mohamed Nazik**

Final-year BSc (Hons) Computer Science & Technology Undergraduate

Uva Wellassa University of Sri Lanka

Microsoft Student Ambassador | AI & Data Science Enthusiast

- GitHub: [Nazik2020](https://github.com/Nazik2020)
- LinkedIn: [Mohamed Nazik](https://www.linkedin.com/in/nazikhassan/)

---

## 🙏 Acknowledgements

- Codebasics — Generative AI and Text-to-SQL learning inspiration.
- Google — Gemini Large Language Models.
- LangChain — LLM application development framework.
- Hugging Face — Sentence Transformer ecosystem.
- ChromaDB — Semantic vector database.
- SQLGlot — SQL parsing and validation.
- Uva Wellassa University of Sri Lanka.

---

## ⭐ Support

If you find this project useful or interesting, consider starring the repository.

**AgriLink AI — Connecting Agriculture, Data and Artificial Intelligence.**
