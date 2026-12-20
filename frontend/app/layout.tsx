import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "FairBuddy",
  description: "Split expenses fairly.",
};

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="en">
      <body className="antialiased">{children}</body>
    </html>
  );
}
