"use client";

import { useEffect, useMemo, useState } from "react";
import {
  Activity, ArrowRight, FileText, Globe2,
  History, Link2, ScanSearch, ShieldCheck, Sparkles,
  Newspaper, XCircle, Minimize2, Maximize2, X
} from "lucide-react";

type GaugeProps = {
  title: string;
  color: string;
  result: string;
  description: string;
  detail?: string;
  confidence?: number;
};

function ScoreGauge({ title, color, result, description, detail, confidence }: GaugeProps) {
  const ready = confidence !== undefined && Number.isFinite(confidence);
  const value = ready ? Math.max(0, Math.min(100, confidence)) : 0;
  const angle = -90 + (value / 100) * 180;
  return (
    <article className="nvx-gauge-card">
      <div className="nvx-gauge-top"><span>CALIBRATED CONFIDENCE</span><i style={{ background: color }} /></div>
      <div className="nvx-gauge" role="img" aria-label={ready ? `${title} calibrated confidence ${value.toFixed(1)} percent` : `${title} awaiting analysis`}>
        <svg viewBox="0 0 160 94" aria-hidden="true">
          <path d="M 15 82 A 65 65 0 0 1 145 82" className="nvx-gauge-track" />
          <path d="M 15 82 A 65 65 0 0 1 145 82" className="nvx-gauge-progress" stroke={color}
            pathLength="100" strokeDasharray={ready ? `${value} 100` : "0 100"} />
          <g transform={`rotate(${angle} 80 82)`}>
            <path d="M 80 82 L 80 29" className="nvx-gauge-needle" />
          </g>
          <circle cx="80" cy="82" r="5" className="nvx-gauge-hub" />
        </svg>
        <div className="nvx-gauge-scale"><span>0%</span><span>50%</span><span>100%</span></div>
      </div>
      <strong className="nvx-gauge-reading">{ready ? `${value.toFixed(1)}%` : "--"}</strong>
      <h3>{title}</h3>
      <p>{description}</p>
      <strong className="nvx-gauge-verdict" style={{ color }}>{ready ? result : "Awaiting analysis"}</strong>
      {detail && <small className="nvx-gauge-detail">{detail}</small>}
      <span className="nvx-gauge-status">{ready ? "Calibrated output" : "Awaiting analysis"}</span>
    </article>
  );
}

export default function VerifyPage() {
  const [mode, setMode] = useState<"text" | "url">("text");
  const [input, setInput] = useState("");
  const [language, setLanguage] = useState("auto");
  const [detection, setDetection] = useState("both");
  const [notice, setNotice] = useState("");
  const [isAnalyzing, setIsAnalyzing] = useState(false);
  const [analysisResult, setAnalysisResult] = useState<{
    fakeNews?: { label: string; language: string; confidence: number; confidence_percent: number; real_probability: number; fake_probability: number; model: string };
    clickbait?: { headline?: string; prediction: number; confidence: number; confidence_percent: number; clickbait_probability: number; non_clickbait_probability: number; model: string };
    headlineDrift?: { semantic_similarity: number; drift_analysis: { verdict: string; nli_label: string; nli_score: number } };
  } | null>(null);
  const [history, setHistory] = useState<Array<{id:string;date:string;headline:string;fakeNews:string;clickbait:string;drift:string}>>([]);
  useEffect(() => {
    try { const saved = localStorage.getItem("newsverify-history"); if (saved) setHistory(JSON.parse(saved)); } catch { setHistory([]); }
  }, []);
  const [summaryOpen, setSummaryOpen] = useState(false);
  const [summaryMinimized, setSummaryMinimized] = useState(false);
  const [summaryMaximized, setSummaryMaximized] = useState(false);

  const wordCount = useMemo(
    () => input.trim() ? input.trim().split(/\s+/).length : 0,
    [input]
  );

  const articleText = mode === "text" ? input.trim() : "";
  const sentenceCount = articleText
    ? (articleText.match(/[^.!?।]+[.!?।]?/g) || []).filter((part) => part.trim()).length
    : 0;
  const paragraphCount = articleText
    ? articleText.split(/\n\s*\n/).filter((part) => part.trim()).length
    : 0;
  const averageSentenceLength = sentenceCount
    ? Math.round(wordCount / sentenceCount)
    : 0;
  const readingMinutes = wordCount ? Math.max(1, Math.ceil(wordCount / 200)) : 0;

  const analyzeNews = async () => {
    const text = input.trim();
    if (!text) {
      setNotice("Please enter news headline or article.");
      setAnalysisResult(null);
      return;
    }

    if (mode === "url") {
      setNotice("URL extraction is not available yet. Please use Paste News and provide the article text.");
      setAnalysisResult(null);
      return;
    }

    const apiBase = (process.env.NEXT_PUBLIC_API_BASE_URL || "http://127.0.0.1:8000").replace(/\/+$/, "");
    const firstLine = text.split(/\r?\n/).map((line) => line.trim()).find(Boolean) || text;
    const headline = firstLine.split(/(?<=[.!?])\s+/)[0].slice(0, 1000);

    setIsAnalyzing(true);
    setNotice("");
    setAnalysisResult(null);

    try {
      const nextResult: NonNullable<typeof analysisResult> = {};

      if (detection === "both" || detection === "fake_news") {
        const response = await fetch(`${apiBase}/api/v1/fake-news/predict`, {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({
            headline: text.length <= 1000 && !text.includes("\n") ? text : headline,
            article: text,
            language,
          }),
        });
        const payload = await response.json();
        if (!response.ok || !payload.success) {
          throw new Error(payload.detail || "Fake News API request failed.");
        }
        nextResult.fakeNews = payload.data;
      }

      if (detection === "both" || detection === "clickbait") {
        const response = await fetch(`${apiBase}/api/v1/clickbait/predict`, {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ headline }),
        });
        const payload = await response.json();
        if (!response.ok || !payload.success) {
          throw new Error(payload.detail || "Clickbait API request failed.");
        }
        nextResult.clickbait = payload.data;
      }

      try {
        const driftResponse = await fetch(`${apiBase}/api/v1/headline-drift/predict`, {
          method: "POST", headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ headline, article: text }),
        });
        const driftPayload = await driftResponse.json();
        if (driftResponse.ok && driftPayload.success) nextResult.headlineDrift = driftPayload.data;
      } catch { /* Drift remains unavailable if the semantic service is offline. */ }

      setAnalysisResult(nextResult);
      const record = {
        id: String(Date.now()), date: new Date().toLocaleString(), headline,
        fakeNews: nextResult.fakeNews?.label || "Not run",
        clickbait: nextResult.clickbait ? (nextResult.clickbait.prediction === 1 ? "Detected" : "Not detected") : "Not run",
        drift: nextResult.headlineDrift?.drift_analysis.verdict || "Unavailable",
      };
      const updated = [record, ...history].slice(0, 20);
      setHistory(updated);
      localStorage.setItem("newsverify-history", JSON.stringify(updated));
      setNotice("Analysis completed. Model results are displayed in the dashboard.");
    } catch (error) {
      setNotice(error instanceof Error ? error.message : "Analysis failed. Check that the FastAPI backend is running.");
    } finally {
      setIsAnalyzing(false);
    }
  };

  return (
    <main className="nvx-page">

      {/* CENTERED VERIFY HEADER */}
      <header className="nvx-page-heading nvx-centered-heading">
        <h1>
          Know what's <em>true.</em>
        </h1>
        <p>
          Analyze news articles and headlines <span>(fake-news and clickbait)</span>
        </p>
      </header>

      {/* MAIN GRID */}
      <section className="nvx-workspace">

        {/* LEFT COLUMN */}
        <div className="nvx-left-column">

          {/* NEWS INPUT */}
          <article className="nvx-card nvx-input-card">

            <div className="nvx-card-heading">
              <div className="nvx-icon">
                <ScanSearch size={21} />
              </div>

              <div>
                <span className="nvx-overline">START ANALYSIS</span>
                <h2>What would you like to verify?</h2>
              </div>
            </div>

            <div className="nvx-tabs">
              <button
                className={mode === "text" ? "active" : ""}
                onClick={() => {
                  setMode("text");
                  setNotice("");
                }}
              >
                <FileText size={16} />
                Paste News
              </button>

              <button
                className={mode === "url" ? "active" : ""}
                onClick={() => {
                  setMode("url");
                  setNotice("");
                }}
              >
                <Link2 size={16} />
                News URL
              </button>
            </div>

            <label className="nvx-label">
              {mode === "text" ? "NEWS HEADLINE OR ARTICLE" : "ARTICLE URL"}
            </label>

            {mode === "text" ? (
              <textarea
                value={input}
                onChange={(e) => {
                  setInput(e.target.value);
                  setNotice("");
                }}
                placeholder="Paste your news headline or complete article here..."
                rows={8}
              />
            ) : (
              <input
                className="nvx-url-input"
                type="url"
                value={input}
                onChange={(e) => {
                  setInput(e.target.value);
                  setNotice("");
                }}
                placeholder="https://example.com/news-article"
              />
            )}

            <div className="nvx-text-meta">
              <span>{wordCount} Words</span>
              <span>{input.length} Characters</span>

              <button
                onClick={() => {
                  setInput("");
                  setNotice("");
                }}
                disabled={!input}
              >
                <XCircle size={14} /> Clear
              </button>
            </div>

            <div className="nvx-controls">
              <label>
                Language
                <select
                  value={language}
                  onChange={(e) => setLanguage(e.target.value)}
                >
                  <option value="auto">Auto Detect</option>
                  <option value="en">English</option>
                  <option value="hi">Hindi</option>
                </select>
              </label>

              <label>
                Detection Type
                <select
                  value={detection}
                  onChange={(e) => setDetection(e.target.value)}
                >
                  <option value="both">Fake News + Clickbait</option>
                  <option value="fake_news">Fake News Only</option>
                  <option value="clickbait">Clickbait Only</option>
                </select>
              </label>
            </div>

            {notice && (
              <div className="nvx-notice" role="status">
                {notice}
              </div>
            )}

            {analysisResult && (
              <article className="nvx-analysis-result" aria-live="polite">
                <h3>Model Results</h3>
                {analysisResult.fakeNews && (
                  <p><strong>Fake News:</strong> {analysisResult.fakeNews.label} · {analysisResult.fakeNews.language.toUpperCase()} · Confidence {analysisResult.fakeNews.confidence_percent}%</p>
                )}
                {analysisResult.clickbait && (
                  <p><strong>Clickbait:</strong> {analysisResult.clickbait.prediction === 1 ? "Clickbait detected" : "Not classified as clickbait"} · Confidence {analysisResult.clickbait.confidence_percent}%</p>
                )}
                <small>Decision scores are model margins, not calibrated probabilities.</small>
              </article>
            )}

            <button
              className="nvx-analyze-button"
              onClick={analyzeNews}
              disabled={isAnalyzing}
            >
              <ScanSearch size={19} />
              {isAnalyzing ? "Analyzing..." : "Analyze News"}
              <ArrowRight size={17} />
            </button>

            <p className="nvx-privacy">
              <ShieldCheck size={13} />
              Your news is ready for AI analysis.
            </p>
          </article>

          {/* STATISTICS */}
          <article className="nvx-card">
            <div className="nvx-card-heading">
              <div className="nvx-icon soft">
                <Activity size={19} />
              </div>
              <div>
                <span className="nvx-overline">CONTENT OVERVIEW</span>
                <h3>Text Statistics</h3>
              </div>
            </div>

            <div className="nvx-stat-grid">
              <div>
                <strong>{wordCount}</strong>
                <span>Words</span>
              </div>

              <div>
                <strong>{input.length}</strong>
                <span>Characters</span>
              </div>

              <div>
                <strong>
                  {language === "auto"
                    ? "Auto"
                    : language === "en"
                    ? "English"
                    : "Hindi"}
                </strong>
                <span>Language</span>
              </div>
            </div>
          </article>

          {/* SOURCE DETAILS */}
          <article className="nvx-card">
            <div className="nvx-card-heading">
              <div className="nvx-icon soft">
                <Globe2 size={19} />
              </div>

              <div>
                <span className="nvx-overline">PUBLISHER DETAILS</span>
                <h3>Source Information</h3>
              </div>
            </div>

            <div className="nvx-source-details">
              <p><strong>Input type:</strong> {mode === "text" ? "Pasted article text" : "News URL"}</p>
              <p><strong>Domain:</strong> {mode === "url" ? (() => { try { return new URL(input).hostname; } catch { return "Invalid URL"; } })() : "Not supplied"}</p>
              <p><strong>Publisher / author / date:</strong> Not available in pasted text.</p>
              <small>Publisher metadata requires article extraction; it is not inferred from article body text.</small>
            </div>
          </article>

        </div>

        {/* RIGHT COLUMN */}
        <div className="nvx-right-column">

          {/* TOP RIGHT STACK: scores above, summary below */}
          <div className="nvx-top-right-stack">
          {/* THREE METERS */}
          <section className="nvx-meter-section">

            <div className="nvx-section-heading">
              <div>
                <span className="nvx-overline">RESULT DASHBOARD</span>
                <h2>News Detection Scores</h2>
              </div>

              <span className="nvx-pending">PENDING</span>
            </div>

            <div className="nvx-gauge-grid">
              <ScoreGauge title="Reliability" color="#26966f" result={analysisResult?.fakeNews ? (analysisResult.fakeNews.label === "Real" ? "Classified Real" : "Classified Fake") : "Awaiting analysis"} description="Fake-news model verdict" confidence={analysisResult?.fakeNews?.confidence_percent} detail={analysisResult?.fakeNews ? `Model: ${analysisResult.fakeNews.model}` : undefined} />
              <ScoreGauge title="Fake News" color="#d95757" result={analysisResult?.fakeNews?.label || "Awaiting analysis"} description={analysisResult?.fakeNews ? `Language: ${analysisResult.fakeNews.language.toUpperCase()}` : "Fake-news classification"} confidence={analysisResult?.fakeNews?.confidence_percent} detail={analysisResult?.fakeNews ? `Model: ${analysisResult.fakeNews.model}` : undefined} />
              <ScoreGauge title="Clickbait" color="#e5a12d" result={analysisResult?.clickbait ? (analysisResult.clickbait.prediction === 1 ? "Detected" : "Not detected") : "Awaiting analysis"} description="Clickbait model verdict" confidence={analysisResult?.clickbait?.confidence_percent} detail={analysisResult?.clickbait ? `Model: ${analysisResult.clickbait.model}` : undefined} />
            </div>
            <p className="nvx-score-note">Calibrated model confidence is shown as a percentage. It is not a guarantee that a news claim is true.</p>


          </section>

          {/* AI DETECTION SUMMARY — INDEPENDENT CARD */}
          <article className="nvx-card nvx-summary-card">
            <button
              type="button"
              className="nvx-summary-launcher"
              onClick={() => {
                setSummaryOpen(true);
                setSummaryMinimized(false);
              }}
            >
              <span className="nvx-summary-launch-icon"><Sparkles size={20} /></span>
              <span className="nvx-summary-launch-copy">
                <small>AI INSIGHTS</small>
                <strong>AI Detection Summary</strong>
                <em>Click to open the detailed analysis popup</em>
              </span>
              <span className="nvx-summary-launch-status">{analysisResult ? "ANALYSIS COMPLETE" : "AWAITING ANALYSIS"}</span>
              <ArrowRight size={18} />
            </button>
          </article>
          </div>

          {/* HIGHLIGHTED WORDS */}
          <article className="nvx-card">

            <div className="nvx-card-heading">
              <div className="nvx-icon amber">
                <Sparkles size={19} />
              </div>

              <div>
                <span className="nvx-overline">LANGUAGE SIGNALS</span>
                <h3>Highlighted Words</h3>
              </div>
            </div>

            <div className="nvx-highlight-legend">
              <span><i className="red" /> Strong signal</span>
              <span><i className="amber-dot" /> Potential clickbait</span>
            </div>

            <div className="nvx-highlight-empty">
              {analysisResult?.clickbait ? <div className="nvx-highlight-result">
                <strong>{analysisResult.clickbait.prediction === 1 ? "Clickbait classification: Detected" : "Clickbait classification: Not detected"}</strong>
                <p>Analyzed headline: {analysisResult.clickbait.headline || "See submitted headline."}</p>
                <small>Word-level explanations are not returned by the current clickbait model.</small>
              </div> : <><ScanSearch size={23} /><p>Run Clickbait Detection to see the model verdict here.</p></>}
            </div>
          </article>

          {/* ARTICLE INSIGHTS */}
          <article className="nvx-card nvx-article-insights">
            <div className="nvx-card-heading">
              <div className="nvx-icon soft">
                <FileText size={19} />
              </div>
              <div>
                <span className="nvx-overline">READING ANALYTICS</span>
                <h3>Article Insights</h3>
              </div>
            </div>
            <div className="nvx-insight-grid">
              <div><strong>{mode === "text" ? sentenceCount : "--"}</strong><span>Sentences</span></div>
              <div><strong>{mode === "text" ? paragraphCount : "--"}</strong><span>Paragraphs</span></div>
              <div><strong>{mode === "text" && wordCount ? averageSentenceLength : "--"}</strong><span>Avg. words / sentence</span></div>
              <div><strong>{mode === "text" && wordCount ? `${readingMinutes} min` : "--"}</strong><span>Reading time</span></div>
            </div>
            <p className="nvx-empty">
              {mode === "url"
                ? "Article insights will be calculated after the URL content is extracted."
                : wordCount
                ? "Reading metrics are calculated from the text you entered."
                : "Paste an article to see its reading and structure metrics."}
            </p>
          </article>

        </div>
      </section>

      {/* HISTORY */}
      <section className="nvx-history" id="history">

        <div className="nvx-section-heading">
          <div>
            <span className="nvx-overline">YOUR ACTIVITY</span>
            <h2>Verification History</h2>
          </div>

          <span className="nvx-pending">{history.length} RECORDS</span>
        </div>
        {history.length ? <div className="nvx-history-list">
          {history.map((item) => <article className="nvx-history-item" key={item.id}>
            <div><strong>{item.headline}</strong><small>{item.date}</small></div>
            <span>Fake News: {item.fakeNews}</span><span>Clickbait: {item.clickbait}</span><span>Headline: {item.drift}</span>
          </article>)}
          <button type="button" className="nvx-history-clear" onClick={() => {setHistory([]); localStorage.removeItem("newsverify-history");}}>Clear history</button>
        </div> : <div className="nvx-history-empty"><History size={22}/><div><h3>No verification history yet</h3><p>Completed analyses are saved in this browser.</p></div></div>}
      </section>

      {summaryOpen && !summaryMinimized && (
        <div
          className="nvx-summary-overlay"
          onMouseDown={(event) => {
            if (event.target === event.currentTarget) setSummaryOpen(false);
          }}
        >
          <section
            className={`nvx-summary-window ${summaryMaximized ? "maximized" : ""}`}
            role="dialog"
            aria-modal="true"
            aria-labelledby="nvx-summary-title"
          >
            <header className="nvx-summary-window-header">
              <div>
                <span className="nvx-overline">NEWSVERIFY AI · AI INSIGHTS</span>
                <h2 id="nvx-summary-title">AI Explanation</h2>
              </div>
              <div className="nvx-window-controls">
                <button
                  type="button"
                  aria-label="Minimize summary"
                  title="Minimize"
                  onClick={() => setSummaryMinimized(true)}
                >
                  <Minimize2 size={16} />
                </button>
                <button
                  type="button"
                  aria-label={summaryMaximized ? "Restore summary" : "Maximize summary"}
                  title={summaryMaximized ? "Restore" : "Maximize"}
                  onClick={() => setSummaryMaximized((value) => !value)}
                >
                  {summaryMaximized ? <Minimize2 size={16} /> : <Maximize2 size={16} />}
                </button>
                <button
                  type="button"
                  aria-label="Close summary"
                  title="Close"
                  onClick={() => {
                    setSummaryOpen(false);
                    setSummaryMaximized(false);
                  }}
                >
                  <X size={17} />
                </button>
              </div>
            </header>
            <div className="nvx-summary-window-body">
              <div className="nvx-summary-status">
                <span className="nvx-summary-pulse" />
                {analysisResult ? "MODEL ANALYSIS COMPLETE" : "AWAITING ANALYSIS"}
              </div>
              <h3>{analysisResult ? "Detection results" : "Your analysis report will appear here"}</h3>
              <p>
                {analysisResult
                  ? "These results are returned by the connected prediction APIs. Decision scores are model margins, not probability estimates."
                  : "Enter a news headline or article and run the analysis to view the trained model outputs here."}
              </p>
              <div className="nvx-summary-report-grid">
                <div><small>FAKE NEWS</small><strong>{analysisResult?.fakeNews?.label || "Not run"}</strong></div>
                <div><small>CLICKBAIT</small><strong>{analysisResult?.clickbait ? (analysisResult.clickbait.prediction === 1 ? "Detected" : "Not detected") : "Not run"}</strong></div>
                <div><small>HEADLINE CONSISTENCY</small><strong>Not connected</strong></div>
                <div><small>EVIDENCE CHECK</small><strong>Not implemented</strong></div>
              </div>
              <p className="nvx-summary-disclaimer">
                Fake News and Clickbait use their trained models. Headline Drift and external evidence verification are not included in this frontend request yet.
              </p>
            </div>
          </section>
        </div>
      )}

      {summaryOpen && summaryMinimized && (
        <button
          type="button"
          className="nvx-summary-minimized"
          onClick={() => setSummaryMinimized(false)}
        >
          <Newspaper size={17} />
          <span>AI Explanation</span>
          <Maximize2 size={15} />
        </button>
      )}

      <footer className="nvx-footer">
        <span>NewsVerify <b>AI</b></span>
        <span>Analyze carefully. Interpret responsibly.</span>
      </footer>

    </main>
  );
}