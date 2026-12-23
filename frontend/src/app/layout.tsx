import type { Metadata } from "next";
import "./globals.css";
import SiteNavbar from "@/components/SiteNavbar";

export const metadata: Metadata = {
  title: "NewsVerify AI | Fake News & Clickbait Detection",
  description:
    "Analyze headlines, detect misinformation and identify clickbait with AI-powered NLP technology.",
  keywords: [
    "Fake News Detection",
    "Clickbait Detection",
    "AI",
    "NLP",
    "Headline Analysis",
  ],
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="en" suppressHydrationWarning data-scroll-behavior="smooth">
      <body><SiteNavbar />{children}</body>
    </html>
  );
}