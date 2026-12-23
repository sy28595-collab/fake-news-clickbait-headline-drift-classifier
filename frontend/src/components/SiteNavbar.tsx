"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { ArrowRight, Menu, Moon, ShieldCheck, Sun, X } from "lucide-react";

export default function SiteNavbar() {
  const [darkMode, setDarkMode] = useState(true);
  const [menuOpen, setMenuOpen] = useState(false);

  useEffect(() => {
    const saved = localStorage.getItem("newsverify-theme");
    const isDark = saved ? saved === "dark" : true;
    setDarkMode(isDark);
    document.documentElement.classList.toggle("dark", isDark);
  }, []);

  const toggleTheme = () => {
    const next = !darkMode;
    setDarkMode(next);
    document.documentElement.classList.toggle("dark", next);
    localStorage.setItem("newsverify-theme", next ? "dark" : "light");
  };

  return (
    <header className="nv-navbar">
      <div className="nv-navbar-inner">
        <Link href="/" className="nv-brand" onClick={() => setMenuOpen(false)}>
          <span className="nv-brand-icon"><ShieldCheck size={23} /></span>
          <span>NewsVerify <em>AI</em></span>
        </Link>

        <div className="nv-nav-right">
          <nav className={menuOpen ? "nv-nav-links open" : "nv-nav-links"}>
            <Link href="/" onClick={() => setMenuOpen(false)}>Home</Link>
            <Link href="/verify#history" onClick={() => setMenuOpen(false)}>History</Link>
          </nav>
          <div className="nv-nav-actions">
            <button className="nv-theme-button" onClick={toggleTheme} aria-label="Toggle theme">
              {darkMode ? <Sun size={19} /> : <Moon size={19} />}
            </button>
            <Link href="/verify" className="nv-nav-cta" onClick={() => setMenuOpen(false)}>
              Verify Now <ArrowRight size={16} />
            </Link>
            <button className="nv-menu-button" onClick={() => setMenuOpen(!menuOpen)} aria-label="Toggle menu" aria-expanded={menuOpen}>
              {menuOpen ? <X /> : <Menu />}
            </button>
          </div>
        </div>
      </div>
    </header>
  );
}
