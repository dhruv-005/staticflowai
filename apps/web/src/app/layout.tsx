import "./globals.css";
import { Metadata } from "next";

export const metadata = {
  title: "StaticFlowAI",
  description: "AI-powered API engineering platform",
  keywords: ["api", "generation", "engineering", "AI"],
  authors: [{ name: "StaticFlowAI" }],
  viewport: "width=device-width, initial-scale=1",
};

import React from "react";

export default function RootLayout({
  children,
}: React.ReactNode) {
  return (
    <html lang="en" className="h-full">
      <body className="h-full bg-background font-sans antialiased">
        {children}
      </body>
    </html>
  );
}
