import type { Metadata } from "next";
import Link from "next/link";

import "./globals.css";
import { Disclaimer } from "@/components/Disclaimer";

export const metadata: Metadata = {
  title: "Legal Research Engine",
  description:
    "Source-grounded legal research: statutes, regulations, and case law with pinpoint citations.",
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en">
      <body className="flex min-h-screen flex-col">
        <header className="border-b border-slate-200 bg-white">
          <div className="mx-auto flex max-w-5xl items-center justify-between px-4 py-3">
            <Link href="/" className="font-serif text-xl font-bold text-ink">
              Legal Research Engine
            </Link>
            <nav className="flex gap-4 text-sm text-slate-600">
              <Link href="/" className="hover:text-ink">Search</Link>
              <Link href="/compare" className="hover:text-ink">Compare versions</Link>
              <a
                href={`${process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000"}/docs`}
                className="hover:text-ink"
                target="_blank"
                rel="noreferrer"
              >
                API
              </a>
            </nav>
          </div>
        </header>

        <main className="mx-auto w-full max-w-5xl flex-1 px-4 py-8">{children}</main>

        <Disclaimer />
      </body>
    </html>
  );
}
