import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "Finzo — Customer Intelligence Console",
  description: "AI-Powered Banking Cross-Selling & Personalized Marketing Platform",
};

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="en">
      <body>{children}</body>
    </html>
  );
}
