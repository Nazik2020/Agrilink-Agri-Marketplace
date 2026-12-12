import { useEffect, useId, useRef, useState } from "react";
import { Box, ChartColumn, Leaf, MessageCircle, Minus, RotateCcw, Search, Send, Sprout, X } from "lucide-react";
import { Link } from "react-router-dom";
import agriLinkLogo from "../../assets/navbar/agrilink_logo.png";
import { buildApiUrl } from "../../config/api";
import ProductImage from "../marketplace/ProductImage";

const suggestions = [
  {
    icon: Sprout,
    label: "Check seed stock",
    question: "How many units are in stock in the Seeds category?",
  },
  {
    icon: ChartColumn,
    label: "Compare inventory value",
    question: "Which category has the highest average inventory value per active in-stock listing?",
  },
  {
    icon: Box,
    label: "Find products to restock",
    question: "How many active listings are out of stock in each category?",
  },
];

const marketplaceSuggestions = [
  { icon: Search, label: "Find cinnamon", question: "Show me cinnamon products." },
  { icon: Sprout, label: "Available seeds", question: "Show me seed products that are in stock." },
  { icon: Box, label: "Find coffee", question: "Which coffee products are in stock?" },
  { icon: ChartColumn, label: "Compare prices", question: "Show the cheapest available products priced below 100." },
];
const priceFormat = new Intl.NumberFormat("en-US", { style: "currency", currency: "USD" });

function ChatProducts({ products, onView }) {
  return (
    <ul className="mt-2 space-y-2">
      {products.map((product) => (
        <li key={product.id} className="grid grid-cols-[3.5rem_minmax(0,1fr)] items-center gap-2.5 rounded-xl border border-slate-200 bg-white p-2 min-[360px]:grid-cols-[3.5rem_minmax(0,1fr)_auto]">
          <ProductImage
            src={product.image_path ? buildApiUrl(`/get_image.php?path=${encodeURIComponent(product.image_path)}`) : null}
            alt=""
            className="size-14 rounded-lg object-cover"
          />
          <div className="min-w-0">
            <p className="break-words text-xs font-semibold text-slate-900">{product.name}</p>
            <p className="font-bold text-emerald-900">{priceFormat.format(product.price)}</p>
            <p className="mt-0.5 text-[11px] text-slate-600">
              <span className={product.in_stock ? "font-medium text-emerald-800" : "font-medium text-slate-600"}>
                {product.in_stock ? "In stock" : "Out of stock"}
              </span>
              {product.rating != null && ` · ${product.rating}/5`}
            </p>
          </div>
          <Link
            to={`/product/${product.id}`}
            onClick={onView}
            aria-label={`View ${product.name}`}
            className="col-start-2 inline-flex min-h-9 items-center justify-center justify-self-start rounded-lg bg-emerald-800 px-3 text-xs font-semibold text-white hover:bg-emerald-900 focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-emerald-700 min-[360px]:col-start-auto"
          >
            View
          </Link>
        </li>
      ))}
    </ul>
  );
}

function CatalogResults({ columns, rows }) {
  if (!columns.length || !rows.length) return null;

  const [labelColumn, valueColumn] = columns;
  const chartRows = rows.map((row) => ({
    label: row[labelColumn],
    value: row[valueColumn] === null || row[valueColumn] === "" ? NaN : Number(row[valueColumn]),
  }));
  const showChart = columns.length === 2 && rows.length > 1 && rows.length <= 8 &&
    /count|total|units|stock|value|price|average/i.test(valueColumn) &&
    chartRows.every(({ label, value }) => typeof label === "string" && Number.isFinite(value) && value >= 0);
  const maxValue = showChart ? Math.max(...chartRows.map(({ value }) => value)) : 0;

  return (
    <div className="mt-4 overflow-hidden rounded-xl border border-emerald-100 bg-white">
      {showChart && maxValue > 0 && (
        <div aria-hidden="true" className="space-y-3 border-b border-emerald-100 bg-emerald-50/50 p-4">
          {chartRows.map(({ label, value }, index) => (
            <div key={index} className="grid grid-cols-[minmax(0,9rem)_minmax(1.5rem,1fr)_auto] items-center gap-3 text-xs">
              <span className="truncate text-slate-600">{label}</span>
              <div className="h-2 overflow-hidden rounded-full bg-emerald-100">
                <div className="h-full rounded-full bg-emerald-600" style={{ width: `${value / maxValue * 100}%` }} />
              </div>
              <span className="tabular-nums text-emerald-950">{value.toLocaleString()}</span>
            </div>
          ))}
        </div>
      )}
      <div tabIndex={0} role="region" aria-label="Scrollable catalog results" className="max-h-64 overflow-auto focus-visible:outline-2 focus-visible:outline-emerald-600">
        <table className="min-w-full text-left text-sm">
          <thead className="sticky top-0 bg-slate-50 text-slate-600">
            <tr>
              {columns.map((column, index) => (
                <th key={index} scope="col" className="px-4 py-2.5 font-semibold">
                  {column.replace(/_/g, " ")}
                </th>
              ))}
            </tr>
          </thead>
          <tbody className="divide-y divide-slate-100">
            {rows.map((row, index) => (
              <tr key={index}>
                {columns.map((column, columnIndex) => (
                  <td key={columnIndex} className="break-words px-4 py-2.5 text-slate-700">
                    {row[column] == null ? "—" : String(row[column])}
                  </td>
                ))}
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}

export default function CatalogAssistant({ onClose, onMinimize }) {
  const compact = Boolean(onClose);
  const headingId = useId();
  const inputId = useId();
  const Heading = compact ? "h2" : "h1";
  const [question, setQuestion] = useState("");
  const [turns, setTurns] = useState([]);
  const [pending, setPending] = useState(false);
  const activeRequest = useRef(null);
  const input = useRef(null);
  const transcript = useRef(null);
  const sequence = useRef(0);

  useEffect(() => () => activeRequest.current?.abort(), []);

  useEffect(() => {
    if (turns.length && transcript.current) {
      transcript.current.scrollTop = transcript.current.scrollHeight;
    }
  }, [turns]);

  async function ask(text, retryId) {
    const submitted = text.trim();
    if (!submitted || submitted.length > 500 || activeRequest.current) return;

    const id = retryId ?? ++sequence.current;
    const controller = new AbortController();
    activeRequest.current = controller;
    setQuestion("");
    setPending(true);
    setTurns((current) => retryId == null
      ? [...current, { id, question: submitted }]
      : current.map((turn) => turn.id === id ? { id, question: submitted } : turn));
    input.current?.focus();

    try {
      const response = await fetch(buildApiUrl("/ask_catalog.php"), {
        method: "POST",
        credentials: "same-origin",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ question: submitted, surface: compact ? "storefront" : "seller" }),
        signal: controller.signal,
      });
      const result = await response.json().catch(() => null);
      const update = response.ok && typeof result?.answer === "string"
        ? { result }
        : {
          error: result?.message || "The assistant could not answer right now. Try again.",
          needsSignIn: response.status === 401,
        };
      setTurns((current) => current.map((turn) => turn.id === id ? { ...turn, ...update } : turn));
    } catch (error) {
      if (error.name !== "AbortError") {
        setTurns((current) => current.map((turn) => turn.id === id
          ? { ...turn, error: "Could not connect to Catalog Assistant. Try again." }
          : turn));
      }
    } finally {
      activeRequest.current = null;
      if (!controller.signal.aborted) setPending(false);
    }
  }

  return (
    <section aria-labelledby={headingId} className={compact ? "flex h-full min-h-0 flex-col" : "mx-auto max-w-5xl"}>
      <header className={compact
        ? "flex shrink-0 items-center justify-between gap-2 bg-emerald-950 px-3 py-3 text-white sm:px-4"
        : "mb-5 flex flex-wrap items-center justify-between gap-4 sm:mb-6"}>
        <div className="flex min-w-0 items-center gap-2.5">
          {compact ? (
            <img src={agriLinkLogo} alt="" className="size-10 shrink-0 rounded-full bg-white object-contain p-1.5" />
          ) : (
            <span className="grid size-12 shrink-0 place-items-center rounded-2xl bg-emerald-100 text-emerald-800">
              <Leaf size={24} aria-hidden="true" />
            </span>
          )}
          <div className="min-w-0">
            <Heading id={headingId} className={compact ? "text-sm font-bold sm:text-base" : "text-2xl font-bold tracking-tight text-slate-900 sm:text-3xl"}>
              {compact ? "AgriLink AI Assistant" : "Catalog Assistant"}
            </Heading>
            <p className={compact ? "mt-0.5 text-xs text-emerald-100" : "mt-1 text-sm text-slate-600"}>
              {compact ? "Your agricultural marketplace helper" : "Ask about products, availability, and prices."}
            </p>
          </div>
        </div>
        <div className="flex shrink-0 items-center gap-0.5">
          {turns.length > 0 && !compact && (
          <button type="button" disabled={pending} onClick={() => {
            setTurns([]);
            input.current?.focus();
          }}
            className="inline-flex min-h-11 items-center gap-2 rounded-xl border border-slate-200 bg-white px-4 text-sm font-semibold text-slate-700 hover:bg-slate-50 focus-visible:outline-2 focus-visible:outline-emerald-600 disabled:opacity-50">
            <RotateCcw size={16} aria-hidden="true" /> New chat
          </button>
          )}
          {compact && (
            <>
              <button type="button" onClick={onMinimize} aria-label="Minimize chat" className="grid size-9 place-items-center rounded-lg hover:bg-white/15 focus-visible:outline-2 focus-visible:outline-white sm:size-10">
                <Minus size={19} aria-hidden="true" />
              </button>
              <button type="button" onClick={onClose} aria-label="Close chat" className="grid size-9 place-items-center rounded-lg hover:bg-white/15 focus-visible:outline-2 focus-visible:outline-white sm:size-10">
                <X size={19} aria-hidden="true" />
              </button>
            </>
          )}
        </div>
      </header>

      <div className={compact ? "flex min-h-0 flex-1 flex-col bg-white" : "flex min-h-[32rem] flex-col overflow-hidden rounded-3xl border border-slate-200 bg-white shadow-sm"}>
        <div ref={transcript} role="log" aria-label="Catalog conversation" aria-live="polite"
          className={compact ? "min-h-0 flex-1 overflow-y-auto overscroll-contain" : "max-h-[62dvh] min-h-[22rem] flex-1 overflow-y-auto overscroll-contain"}>
          {turns.length === 0 ? (
            <div className={compact ? "p-4" : "flex min-h-[24rem] flex-col justify-center bg-emerald-50/60 px-5 py-10 sm:px-9 lg:px-12"}>
              {compact ? (
                <div className="flex items-start gap-2">
                  <img src={agriLinkLogo} alt="" className="size-7 shrink-0 rounded-full border border-emerald-100 object-contain p-0.5" />
                  <p className="rounded-xl rounded-tl-sm bg-slate-100 px-3 py-2.5 text-sm leading-relaxed text-slate-800">
                    Hi! I can help you find products, compare prices, and check availability. How can I help?
                  </p>
                </div>
              ) : (
                <>
                  <MessageCircle size={30} aria-hidden="true" className="mb-4 text-emerald-700" />
                  <h2 className="max-w-xl text-2xl font-bold tracking-tight text-emerald-950 sm:text-4xl">What would you like to know about the catalog?</h2>
                </>
              )}
              <div className={compact ? "mt-3 grid grid-cols-2 gap-2 pl-9 max-[340px]:grid-cols-1" : "mt-7 grid gap-2.5 md:grid-cols-3"}>
                {(compact ? marketplaceSuggestions : suggestions).map(({ icon: Icon, label, question: example }) => (
                  <button key={label} type="button" onClick={() => ask(example)}
                    className={compact
                      ? "flex min-h-10 min-w-0 items-center gap-1.5 rounded-xl border border-slate-200 bg-white p-2 text-left text-xs font-semibold text-emerald-950 hover:border-emerald-300 hover:bg-emerald-50 focus-visible:outline-2 focus-visible:outline-emerald-600"
                      : "flex min-h-12 items-center gap-3 rounded-xl border border-emerald-200 bg-white px-3 py-3 text-left text-sm font-semibold text-emerald-950 transition-colors hover:bg-emerald-100/70 focus-visible:outline-2 focus-visible:outline-emerald-600"}>
                    <Icon size={18} aria-hidden="true" className="shrink-0 text-emerald-700" />
                    {label}
                  </button>
                ))}
              </div>
            </div>
          ) : (
            <div className={compact ? "space-y-4 p-3" : "space-y-6 px-4 py-5 sm:px-7"}>
              {turns.map(({ id, question: sent, result, error, needsSignIn }) => (
                <div key={id} className="space-y-3">
                  <p className={`ml-auto w-fit max-w-[88%] whitespace-pre-wrap break-words rounded-2xl rounded-tr-sm px-3 py-2.5 text-sm leading-relaxed ${compact ? "bg-green-100 text-emerald-950" : "bg-emerald-800 text-white sm:max-w-[72%]"}`}>
                    <span className="sr-only">You: </span>{sent}
                  </p>
                  <div className="flex items-start gap-2 sm:gap-3">
                    {compact ? (
                      <img src={agriLinkLogo} alt="" className="size-7 shrink-0 rounded-full border border-emerald-100 object-contain p-0.5" />
                    ) : (
                      <span className="grid size-8 shrink-0 place-items-center rounded-xl bg-emerald-100 text-emerald-800">
                        <Leaf size={16} aria-hidden="true" />
                      </span>
                    )}
                    <div className="min-w-0 max-w-full rounded-2xl rounded-tl-sm border border-slate-200 bg-slate-50 px-4 py-3 text-sm leading-relaxed text-slate-800">
                      <span className="sr-only">Catalog Assistant: </span>
                      {result ? (
                        <>
                          <p className="whitespace-pre-wrap break-words">{result.answer}</p>
                          {compact && result.products?.length
                            ? <ChatProducts products={result.products} onView={onClose} />
                            : <CatalogResults columns={result.columns} rows={result.rows} />}
                        </>
                      ) : error ? (
                        <div>
                          <p role="alert" className="text-red-700">{error}</p>
                          {needsSignIn && (
                            <Link to="/Login" state={{ openCatalogAssistant: true }} onClick={onClose}
                              className="mt-2 inline-flex min-h-11 items-center font-semibold text-emerald-800 underline underline-offset-2">
                              Sign in to continue
                            </Link>
                          )}
                          {!needsSignIn && (
                            <button type="button" onClick={() => ask(sent, id)} disabled={pending}
                              className="mt-1 inline-flex min-h-9 items-center font-semibold text-emerald-800 underline underline-offset-2 disabled:opacity-50">
                              Try again
                            </button>
                          )}
                        </div>
                      ) : (
                        <p className="text-slate-600">Checking the catalog…</p>
                      )}
                    </div>
                  </div>
                </div>
              ))}
            </div>
          )}
        </div>

        <form onSubmit={(event) => { event.preventDefault(); ask(question); }} className={compact ? "shrink-0 border-t border-slate-200 p-2.5" : "border-t border-slate-200 p-3 sm:p-5"}>
          {compact && turns.length > 0 && (
            <button type="button" disabled={pending} onClick={() => { setTurns([]); input.current?.focus(); }}
              className="mb-1 inline-flex min-h-8 items-center gap-1.5 px-1 text-xs font-semibold text-emerald-800 hover:underline disabled:opacity-50">
              <RotateCcw size={13} aria-hidden="true" /> New chat
            </button>
          )}
          <label htmlFor={inputId} className="sr-only">Ask a catalog question</label>
          <div className="flex items-end gap-2 rounded-2xl border border-slate-300 bg-white p-2 focus-within:border-emerald-600 focus-within:ring-2 focus-within:ring-emerald-100">
            <textarea ref={input} id={inputId} rows={compact ? 1 : 2} maxLength={500} value={question}
              placeholder={compact ? "Ask about products or prices…" : "Ask about the catalog…"}
              onChange={(event) => setQuestion(event.target.value)}
              onKeyDown={(event) => {
                if (event.key === "Enter" && !event.shiftKey && !event.nativeEvent.isComposing) {
                  event.preventDefault();
                  event.currentTarget.form.requestSubmit();
                }
              }}
              className="min-h-11 min-w-0 flex-1 resize-none bg-transparent px-2 py-2 text-base leading-6 text-slate-800 outline-none placeholder:text-slate-500" />
            <button type="submit" disabled={pending || !question.trim()} aria-label="Send question"
              className="grid size-11 shrink-0 place-items-center rounded-xl bg-emerald-800 text-white hover:bg-emerald-900 focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-emerald-700 disabled:cursor-not-allowed disabled:bg-slate-200 disabled:text-slate-500">
              <Send size={19} aria-hidden="true" />
            </button>
          </div>
        </form>
      </div>
    </section>
  );
}
