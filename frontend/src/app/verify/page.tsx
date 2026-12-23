"use client";

import { useMemo, useState } from "react";
import {
  Activity, ArrowRight, FileText, Globe2,
  History, Link2, ScanSearch, ShieldCheck, Sparkles,
  Newspaper, XCircle
} from "lucide-react";

type GaugeProps = {
  title: string;
  color: string;
  score: number | null;
  description: string;
};

function ScoreGauge({ title, color, score, description }: GaugeProps) {
  const value = score === null ? 0 : Math.min(100, Math.max(0, score));
  const angle = -90 + value * 1.8;

  return (
    <article className="nvx-gauge-card">
      <div className="nvx-gauge-top">
        <span>AI MODEL SCORE</span>
        <i style={{ background: color }} />
      </div>

      <svg viewBox="0 0 220 140" className="nvx-gauge">
        <path
          d="M 24 116 A 86 86 0 0 1 196 116"
          className="nvx-gauge-track"
        />

        {score !== null && (
          <path
            d="M 24 116 A 86 86 0 0 1 196 116"
            className="nvx-gauge-progress"
            style={{
              stroke: color,
              strokeDasharray: `${value * 2.7} 270`,
            }}
          />
        )}

        <line
          x1="110"
          y1="116"
          x2="110"
          y2="39"
          className="nvx-gauge-needle"
          style={{
            transform: `rotate(${score === null ? -90 : angle}deg)`,
            transformOrigin: "110px 116px",
          }}
        />

        <circle cx="110" cy="116" r="7" className="nvx-gauge-hub" />

        <text x="24" y="137">0</text>
        <text x="196" y="137" textAnchor="end">100</text>
      </svg>

      <div className="nvx-gauge-score">
        {score === null ? "--" : value}
        <small>/100</small>
      </div>

      <h3>{title}</h3>
      <p>{description}</p>

      <span className="nvx-gauge-status">
        {score === null ? "Awaiting analysis" : "Analysis complete"}
      </span>
    </article>
  );
}

export default function VerifyPage() {
  const [mode, setMode] = useState<"text" | "url">("text");
  const [input, setInput] = useState("");
  const [language, setLanguage] = useState("auto");
  const [detection, setDetection] = useState("both");
  const [notice, setNotice] = useState("");

  const wordCount = useMemo(
    () => input.trim() ? input.trim().split(/\s+/).length : 0,
    [input]
  );

  const analyzeNews = () => {
    if (!input.trim()) {
      setNotice("Please enter news headline, article or URL.");
      return;
    }

    if (
      mode === "url" &&
      !/^https?:\/\/\S+/i.test(input.trim())
    ) {
      setNotice("Please enter a valid HTTP or HTTPS URL.");
      return;
    }

    setNotice(
      "Input validated. Connect the FastAPI prediction endpoint to receive actual model results."
    );
  };

  return (
    <main className="nvx-page">

      {/* SPLIT HERO HEADER */}
      <header className="nvx-page-heading">
        <div className="nvx-heading-main">
          <span className="nvx-eyebrow">
            <i /> NEWS INTELLIGENCE
          </span>
          <h1>
            Know what's <em>true.</em>
          </h1>
        </div>

        <div className="nvx-heading-support">
          <span className="nvx-support-label">AI-POWERED NEWS ANALYSIS</span>
          <p>
            Analyze news articles and headlines with intelligent NLP models
            to identify fake-news and clickbait signals.
          </p>
          <div className="nvx-language-support">
            <span>ENGLISH</span>
            <i />
            <span>HINDI</span>
          </div>
        </div>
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

            <button
              className="nvx-analyze-button"
              onClick={analyzeNews}
            >
              <ScanSearch size={19} />
              Analyze News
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

            <p className="nvx-empty">
              Publisher, author, domain and publication date
              will appear here after URL extraction is integrated.
            </p>
          </article>

          {/* EXPLANATION */}
          <article className="nvx-card">
            <div className="nvx-card-heading">
              <div className="nvx-icon soft">
                <Sparkles size={19} />
              </div>
              <div>
                <span className="nvx-overline">AI INSIGHTS</span>
                <h3>AI Explanation</h3>
              </div>
            </div>
            <p className="nvx-empty">
              The system will explain why the model classified
              the news in a particular category.
            </p>
          </article>

        </div>

        {/* RIGHT COLUMN */}
        <div className="nvx-right-column">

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

              <ScoreGauge
                title="Reliable"
                color="#26966f"
                score={null}
                description="Reliability score"
              />

              <ScoreGauge
                title="Fake"
                color="#d95757"
                score={null}
                description="Fake news score"
              />

              <ScoreGauge
                title="Clickbait"
                color="#e5a12d"
                score={null}
                description="Clickbait score"
              />

            </div>

            <p className="nvx-score-note">
              Actual model scores will appear after backend analysis.
              No sample or fabricated scores are displayed.
            </p>
          </section>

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
              <ScanSearch size={23} />
              <p>
                Suspicious words and phrases detected by the
                clickbait model will appear here.
              </p>
            </div>
          </article>

          {/* DETECTION SUMMARY */}
          <article className="nvx-card">

            <div className="nvx-card-heading">
              <div className="nvx-icon soft">
                <Newspaper size={19} />
              </div>

              <div>
                <span className="nvx-overline">MODEL INSIGHTS</span>
                <h3>AI Detection Summary</h3>
              </div>
            </div>

            {[
              "Fake News Prediction",
              "Clickbait Prediction",
              "Headline Consistency",
              "Evidence Verification"
            ].map((item, index) => (
              <div className="nvx-summary-row" key={item}>
                <span>{item}</span>
                <b>
                  {index < 2 ? "Waiting" : "Coming Soon"}
                </b>
              </div>
            ))}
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

          <span className="nvx-pending">0 RECORDS</span>
        </div>

        <div className="nvx-history-empty">
          <History size={22} />

          <div>
            <h3>No verification history yet</h3>
            <p>
              Your completed news analysis records will
              appear here after history storage is integrated.
            </p>
          </div>
        </div>
      </section>

      <footer className="nvx-footer">
        <span>NewsVerify <b>AI</b></span>
        <span>Analyze carefully. Interpret responsibly.</span>
      </footer>

    </main>
  );
}