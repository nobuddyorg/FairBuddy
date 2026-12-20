import type { NextConfig } from "next";

const pagesUrl = process.env.PAGES_BASE_URL;
const basePath = pagesUrl ? new URL(pagesUrl).pathname.replace(/\/$/, "") : "";

const nextConfig: NextConfig = {
  output: "export",
  basePath,
  env: {
    NEXT_PUBLIC_BASE_PATH: basePath,
  },
  images: {
    unoptimized: true,
  },
};

export default nextConfig;
