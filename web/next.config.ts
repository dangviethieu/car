import type { NextConfig } from "next";

// Static export (CLAUDE.md mục 2). Cache Components / Partial Prefetching
// chưa hỗ trợ output: "export" (node_modules/next/dist/docs/app/guides/static-exports.md).
// NEXT_PUBLIC_BASE_PATH: "/car" khi deploy GitHub Pages chưa có tên miền riêng.
const basePath = process.env.NEXT_PUBLIC_BASE_PATH || undefined;

const nextConfig: NextConfig = {
  output: "export",
  trailingSlash: true,
  basePath,
  images: { unoptimized: true },
  turbopack: {
    rules: {
      "*.css": {
        loaders: ["@tailwindcss/turbopack"],
        as: "*.css",
      },
    },
  },
};

export default nextConfig;
