import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "DevGraph AI",
  description: "Minimal frontend for indexing and querying code",
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="en">
      <body>{children}</body>
    </html>
  );
}
