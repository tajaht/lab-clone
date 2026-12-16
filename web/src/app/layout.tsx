import type { Metadata } from "next";

import "./globals.css";

export const metadata: Metadata = {
  title: "LabClone",
  description:
    "Executable virtual scientific laboratories from hardware to scientific data.",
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