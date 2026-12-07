import type { Metadata, Viewport } from "next";
import { Barlow, Barlow_Semi_Condensed } from "next/font/google";

import { SiteHeader } from "@/components/site-header";
import { SITE_NAME } from "@/lib/site";
import "./globals.css";

const barlow = Barlow({
  variable: "--font-barlow",
  subsets: ["latin", "latin-ext", "vietnamese"],
  weight: ["400", "500", "600"],
});

const barlowSemi = Barlow_Semi_Condensed({
  variable: "--font-barlow-semi",
  subsets: ["latin", "latin-ext", "vietnamese"],
  weight: ["500", "600", "700"],
});

// Tên miền chưa có (ROADMAP giai đoạn 0): đặt NEXT_PUBLIC_SITE_URL khi deploy.
const siteUrl = process.env.NEXT_PUBLIC_SITE_URL || "http://localhost:4173";

export const metadata: Metadata = {
  metadataBase: new URL(siteUrl),
  openGraph: { type: "website", locale: "vi_VN", siteName: SITE_NAME },
  title: { default: "Giá xe ô tô, lăn bánh và so sánh", template: `%s | ${SITE_NAME}` },
  description: "Giá niêm yết theo phiên bản, khuyến mãi, so sánh xe cùng tầm giá. Cập nhật 2 lần mỗi ngày, ghi rõ nguồn.",
};

export const viewport: Viewport = {
  themeColor: "#0b4ea2",
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="vi" className={`${barlow.variable} ${barlowSemi.variable} antialiased`}>
      <body className="flex min-h-dvh flex-col">
        <a
          href="#noi-dung"
          className="sr-only z-50 rounded-md bg-white px-4 py-3 font-semibold text-sign focus:not-sr-only focus:fixed focus:top-2 focus:left-2"
        >
          Bỏ qua, tới nội dung chính
        </a>
        <SiteHeader />
        {children}
      </body>
    </html>
  );
}
