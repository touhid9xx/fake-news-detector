import type { Metadata } from "next";
import { Geist, Geist_Mono } from "next/font/google";
import Link from "next/link";

import { Providers } from "@/app/providers";
import { ThemeProvider } from "@/components/theme-provider";
import { ThemeToggle } from "@/components/theme-toggle";


import "./globals.css";
import { Toaster } from "sonner";

const geistSans = Geist({
  variable: "--font-geist-sans",
  subsets: ["latin"],
});

const geistMono = Geist_Mono({
  variable: "--font-geist-mono",
  subsets: ["latin"],
});

export const metadata: Metadata = {
  title: "Fake News Detector",
  description: "Binary text classification: real or fake.",
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="en" suppressHydrationWarning>
      <body
        className={`${geistSans.variable} ${geistMono.variable} antialiased min-h-screen`}
      >
        <ThemeProvider>
          <Providers>
            <header className="sticky top-0 z-50 glass border-b">
              <div className="mx-auto flex h-14 max-w-5xl items-center justify-between px-4">
                <Link
                  href="/"
                  className="text-sm font-semibold tracking-tight text-gradient"
                >
                  Fake News Detector
                </Link>
                <ThemeToggle />
              </div>
            </header>
            <main className="mx-auto max-w-5xl px-4 py-10">{children}</main>
            <Toaster richColors position="top-right" />
          </Providers>
        </ThemeProvider>
      </body>
    </html>
  );
}
