"use client";

import { useEffect, useRef, useState } from "react";
import { motion } from "motion/react";
import Link from "next/link";
import gsap from "gsap";

import {
  ShieldCheck,
  Search,
  Sun,
  Moon,
  Menu,
  X,
  ArrowRight,
  Newspaper,
  Globe,
  Activity,
} from "lucide-react";


function Robot() {

  return (
    <motion.div
      className="nv-robot-stage nv-custom-robot"
      animate={{ y: [0, -9, 0] }}
      transition={{ duration: 5, repeat: Infinity, ease: "easeInOut" }}
      aria-label="NewsVerify AI robot scanning news articles"
    >
      <div className="nv-robot-aura" />
      <div className="nv-custom-robot-glow" />

      <svg
        className="nv-robot-svg"
        viewBox="0 0 420 440"
        role="img"
        aria-labelledby="newsverify-robot-title"
      >
        <title id="newsverify-robot-title">NewsVerify Agent scanning news</title>
        <defs>
          <linearGradient id="robot-shell" x1="0" y1="0" x2="1" y2="1">
            <stop offset="0" stopColor="#ffffff" />
            <stop offset=".52" stopColor="#f2e8d8" />
            <stop offset="1" stopColor="#cbd5e1" />
          </linearGradient>
          <linearGradient id="robot-shell-side" x1="0" y1="0" x2="1" y2="0">
            <stop offset="0" stopColor="#aeb9c9" />
            <stop offset=".48" stopColor="#fffaf2" />
            <stop offset="1" stopColor="#c7d0dc" />
          </linearGradient>
          <linearGradient id="robot-face" x1="0" y1="0" x2="0" y2="1">
            <stop offset="0" stopColor="#1d3155" />
            <stop offset="1" stopColor="#07152d" />
          </linearGradient>
          <linearGradient id="robot-gold" x1="0" y1="0" x2="1" y2="1">
            <stop offset="0" stopColor="#ffe0a0" />
            <stop offset=".5" stopColor="#ffb547" />
            <stop offset="1" stopColor="#d88920" />
          </linearGradient>
          <linearGradient id="lens-glass" x1="0" y1="0" x2="1" y2="1">
            <stop offset="0" stopColor="#fff4d8" stopOpacity=".32" />
            <stop offset=".55" stopColor="#ffb547" stopOpacity=".08" />
            <stop offset="1" stopColor="#72c7ff" stopOpacity=".24" />
          </linearGradient>
          <filter id="robot-shadow" x="-40%" y="-40%" width="180%" height="180%">
            <feGaussianBlur stdDeviation="9" />
          </filter>
          <filter id="robot-glow" x="-100%" y="-100%" width="300%" height="300%">
            <feGaussianBlur stdDeviation="4" result="blur" />
            <feMerge><feMergeNode in="blur" /><feMergeNode in="SourceGraphic" /></feMerge>
          </filter>
          <clipPath id="lens-clip">
            <circle cx="0" cy="0" r="34" />
          </clipPath>
        </defs>

        {/* soft floor shadow */}
        <ellipse cx="208" cy="414" rx="112" ry="14" fill="#020b1b" opacity=".3" filter="url(#robot-shadow)" />

        {/* antenna */}
        <path d="M208 58 V31" stroke="#d9e0e9" strokeWidth="8" strokeLinecap="round" />
        <circle cx="208" cy="24" r="10" fill="url(#robot-gold)" filter="url(#robot-glow)" />
        <circle cx="208" cy="24" r="3" fill="#fff6df" />

        {/* body and legs */}
        <g>
          <path d="M155 337 L149 388 Q147 404 164 406 H190 Q202 404 201 391 L205 348Z" fill="url(#robot-shell-side)" stroke="#fff" strokeWidth="3" />
          <path d="M215 348 L219 391 Q218 405 235 406 H260 Q276 404 270 388 L257 337Z" fill="url(#robot-shell-side)" stroke="#fff" strokeWidth="3" />
          <path d="M145 397 Q160 390 191 397 Q202 405 194 414 H155 Q143 412 145 397Z" fill="#dce3ec" />
          <path d="M220 397 Q245 390 269 397 Q280 405 270 414 H230 Q217 412 220 397Z" fill="#dce3ec" />
        </g>

        {/* torso */}
        <path d="M117 224 Q117 190 153 184 H264 Q300 190 300 224 L310 331 Q311 354 286 358 H132 Q108 354 109 331Z"
          fill="url(#robot-shell)" stroke="#fff" strokeWidth="4" />
        <path d="M132 219 Q140 204 159 203 H258 Q278 205 285 222 L290 321 Q290 337 273 339 H145 Q128 337 128 321Z"
          fill="#e8edf2" opacity=".55" />

        {/* chest badge */}
        <rect x="151" y="238" width="116" height="72" rx="17" fill="url(#robot-face)" stroke="#ffcf7b" strokeWidth="2" />
        <path d="M169 253 H249" stroke="#ffb547" strokeOpacity=".4" />
        <text x="209" y="271" textAnchor="middle" fill="#ffca70" fontSize="11" fontWeight="900" letterSpacing="1.1">NEWSVERIFY</text>
        <text x="209" y="289" textAnchor="middle" fill="#fff8ed" fontSize="12" fontWeight="800" letterSpacing="2.5">AGENT</text>
        <path d="M197 299 H221" stroke="#ffb547" strokeWidth="3" strokeLinecap="round" />

        {/* shoulder joints */}
        <circle cx="119" cy="220" r="23" fill="url(#robot-shell-side)" stroke="#fff" strokeWidth="3" />
        <circle cx="299" cy="220" r="23" fill="url(#robot-shell-side)" stroke="#fff" strokeWidth="3" />

        {/* left arm */}
        <g>
          <path d="M111 231 Q95 248 89 285 L82 321" fill="none" stroke="#b7c2d0" strokeWidth="28" strokeLinecap="round" />
          <path d="M111 231 Q95 248 89 285 L82 321" fill="none" stroke="url(#robot-shell)" strokeWidth="21" strokeLinecap="round" />
          <circle cx="82" cy="326" r="15" fill="url(#robot-gold)" stroke="#fff" strokeWidth="3" />
        </g>

        {/* right arm: bent toward magnifier handle */}
        <g>
          <path d="M300 229 Q326 250 319 277 Q313 295 294 300" fill="none" stroke="#aeb9c9" strokeWidth="29" strokeLinecap="round" />
          <path d="M300 229 Q326 250 319 277 Q313 295 294 300" fill="none" stroke="url(#robot-shell)" strokeWidth="22" strokeLinecap="round" />
          <circle cx="290" cy="301" r="16" fill="url(#robot-gold)" stroke="#fff" strokeWidth="3" />
          <path d="M282 302 Q274 309 268 319" fill="none" stroke="#f2e8d8" strokeWidth="10" strokeLinecap="round" />
        </g>

        {/* head, with subtle scan-direction turn */}
        <g>
          <path d="M123 103 Q123 55 169 51 H247 Q293 55 293 103 V164 Q293 201 258 207 H158 Q123 201 123 164Z"
            fill="url(#robot-shell)" stroke="#fff" strokeWidth="4" />
          <path d="M132 111 Q132 80 164 78 H252 Q283 80 283 111 V159 Q283 187 253 191 H162 Q132 187 132 159Z"
            fill="url(#robot-face)" stroke="#8e9bac" strokeWidth="3" />
          <path d="M145 91 Q160 82 179 85" fill="none" stroke="#fff" strokeOpacity=".25" strokeWidth="5" strokeLinecap="round" />
          <circle cx="113" cy="139" r="15" fill="url(#robot-gold)" stroke="#fff" strokeWidth="3" />
          <circle cx="303" cy="139" r="15" fill="url(#robot-gold)" stroke="#fff" strokeWidth="3" />

          {/* animated eyes */}
          <g filter="url(#robot-glow)">
            <rect x="165" y="119" width="17" height="30" rx="8" fill="#ffbf55" />
            <rect x="234" y="119" width="17" height="30" rx="8" fill="#ffbf55" />
            <path d="M169 126 H178 M169 133 H178 M169 140 H178 M238 126 H247 M238 133 H247 M238 140 H247"
              stroke="#fff3d8" strokeWidth="2" strokeLinecap="round" />
          </g>
          <path d="M190 165 Q208 179 226 165" fill="none" stroke="#ffb547" strokeWidth="3" strokeLinecap="round" />
          <path d="M145 91 Q208 65 271 91" fill="none" stroke="#fff" strokeOpacity=".32" strokeWidth="5" strokeLinecap="round" />
        </g>

        {/* lens + handle: held steadily by the robot's right hand */}
        <g transform="translate(238 206) rotate(-18)">
          <path d="M0 25 L-13 91" stroke="#9ba9ba" strokeWidth="15" strokeLinecap="round" />
          <path d="M0 25 L-13 91" stroke="url(#robot-shell)" strokeWidth="10" strokeLinecap="round" />
          <path d="M-13 91 Q-15 101 -5 103" stroke="#ffb547" strokeWidth="11" strokeLinecap="round" />
          <circle cx="0" cy="0" r="43" fill="#ffb547" opacity=".14" filter="url(#robot-glow)" />
          <circle cx="0" cy="0" r="39" fill="#172b4f" stroke="url(#robot-gold)" strokeWidth="7" />
          <circle cx="0" cy="0" r="31" fill="url(#lens-glass)" stroke="#ffe0a0" strokeOpacity=".7" strokeWidth="1.5" />
          <g clipPath="url(#lens-clip)">
            <path d="M-38 -13 H38" stroke="#ffb547" strokeWidth="2.5" opacity=".85">
              <animate attributeName="y1" values="-30;30;-30" dur="2s" repeatCount="indefinite" />
              <animate attributeName="y2" values="-30;30;-30" dur="2s" repeatCount="indefinite" />
            </path>
            <path d="M-25 -25 L25 25" stroke="#fff" strokeOpacity=".28" strokeWidth="5" />
          </g>
          <circle cx="-12" cy="-14" r="5" fill="#fff" opacity=".5" />
        </g>

        {/* tiny status lights */}
        <circle cx="136" cy="229" r="4" fill="#ffb547" />
        <circle cx="282" cy="229" r="4" fill="#ffb547" />
      </svg>

      <span className="nv-robot-spark one">✦</span>
      <span className="nv-robot-spark two">✧</span>
    </motion.div>
  );
}

function ArticleCard({
  className,
  category,
  title,
  source,
  status,
}: {
  className: string;
  category: string;
  title: string;
  source: string;
  status: string;
}) {
  return (
    <motion.div
      className={`nv-article-card ${className}`}
      animate={{ y: [0, -10, 0] }}
      transition={{
        duration: 5,
        repeat: Infinity,
        ease: "easeInOut",
      }}
    >
      <div className="nv-article-top">
        <span className="nv-article-category">{category}</span>
        <Newspaper size={17} />
      </div>

      <h4>{title}</h4>

      <div className="nv-article-bottom">
        <span>{source}</span>
        <span className="nv-article-status">
          <i />
          {status}
        </span>
      </div>

      <div className="nv-article-progress">
        <span />
      </div>
    </motion.div>
  );
}

function Navbar() {
  const [darkMode, setDarkMode] = useState(false);
  const [menuOpen, setMenuOpen] = useState(false);

  useEffect(() => {
    const saved = localStorage.getItem("newsverify-theme");
    const dark = saved === "dark";

    setDarkMode(dark);
    document.documentElement.classList.toggle("dark", dark);
  }, []);

  useEffect(() => {
    document.documentElement.classList.toggle("dark", darkMode);
    localStorage.setItem(
      "newsverify-theme",
      darkMode ? "dark" : "light"
    );
  }, [darkMode]);

  return (
    <header className="nv-navbar">
      <div className="nv-navbar-inner">
        <a href="/" className="nv-brand">
          <span className="nv-brand-icon">
            <ShieldCheck size={23} />
          </span>
          <span>
            NewsVerify <em>AI</em>
          </span>
        </a>

        <div className="nv-nav-right">
          <nav className={menuOpen ? "nv-nav-links open" : "nv-nav-links"}>
            <a href="/" onClick={() => setMenuOpen(false)}>Home</a>
            <a href="/verify#history" onClick={() => setMenuOpen(false)}>History</a>
          </nav>

          <div className="nv-nav-actions">
          <button
            className="nv-theme-button"
            onClick={() => setDarkMode(!darkMode)}
            aria-label="Toggle theme"
          >
            {darkMode ? <Sun size={19} /> : <Moon size={19} />}
          </button>

          <a href="/verify" className="nv-nav-cta">
            Verify Now <ArrowRight size={16} />
          </a>

          <button
            className="nv-menu-button"
            onClick={() => setMenuOpen(!menuOpen)}
            aria-label="Toggle menu"
          >
            {menuOpen ? <X /> : <Menu />}
          </button>
          </div>
        </div>
      </div>
    </header>
  );
}

export default function Home() {
  const pageRef = useRef<HTMLDivElement>(null);
  useEffect(() => {
    const context = gsap.context(() => {
      gsap.from(".nv-hero-copy > *", {
        opacity: 0,
        y: 25,
        stagger: 0.12,
        duration: 0.8,
        ease: "power3.out",
      });

      gsap.from(".nv-hero-visual", {
        opacity: 0,
        scale: 0.92,
        duration: 1,
        delay: 0.2,
        ease: "power3.out",
      });

    }, pageRef);

    return () => context.revert();
  }, []);

  return (
    <div ref={pageRef}>
      <Navbar />

      <main>
        <section className="nv-hero" id="home">
          <div className="nv-hero-container">

            <div className="nv-hero-copy">
              <span className="nv-eyebrow">
                <span className="nv-live-dot" />
                AI NEWS INTELLIGENCE PLATFORM
              </span>

              <h1>
                Don't Just Read.
                <br />
                <span>Verify The Truth.</span>
              </h1>

              <p>
                Discover what's real and what's misleading.
                Analyze news articles and headlines using
                intelligent AI-powered verification.
              </p>

              <div className="nv-hero-actions">
                <a href="/verify" className="nv-primary-button">
                  Verify Your News <ArrowRight size={18} />
                </a>

              </div>

              <div className="nv-hero-points">
                <span><ShieldCheck size={16} /> AI Powered</span>
                <span><Globe size={16} /> English & Hindi</span>
                <span><Activity size={16} /> NLP Analysis</span>
              </div>
            </div>

            <div className="nv-hero-visual">

              <div className="nv-visual-grid" />

              <div className="nv-orbit orbit-one" />
              <div className="nv-orbit orbit-two" />

              <ArticleCard
                className="article-one"
                category="BREAKING NEWS"
                title="Major announcement creates nationwide discussion"
                source="NEWS SOURCE"
                status="Scanning"
              />

              <ArticleCard
                className="article-two"
                category="POLITICS"
                title="New policy update raises public questions"
                source="DAILY REPORT"
                status="Analyzing"
              />

              <ArticleCard
                className="article-three"
                category="TRENDING"
                title="Viral story spreads rapidly across platforms"
                source="NEWS DESK"
                status="Checking"
              />

              <div className="nv-scanning-label">
                <span className="nv-live-dot" />
                AI SCANNING ACTIVE
              </div>

              <Robot />

              <div className="nv-visual-caption">
                <ShieldCheck size={17} />
                Your Intelligent News Verification Agent
              </div>
            </div>

          </div>
        </section>

      </main>

      <footer className="nv-footer">
        <div className="nv-footer-inner">
          <a href="#home" className="nv-brand">
            <span className="nv-brand-icon"><ShieldCheck size={21} /></span>
            <span>NewsVerify <em>AI</em></span>
          </a>

          <p>Intelligence for a more informed world.</p>

          <span>© 2026 NewsVerify AI</span>
        </div>
      </footer>
    </div>
  );
}