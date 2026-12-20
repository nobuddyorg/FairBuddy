import type { NextConfig } from "next";

const pagesUrl = process.env.PAGES_BASE_URL;
export const EXPORT_BASE_PATH =
  pagesUrl === undefined
    ? "/FairBuddy"
    : new URL(pagesUrl).pathname.replace(/\/$/, "");

const isProduction = process.env.NODE_ENV === "production";

const nextConfig: NextConfig = {
  output: "export",
  basePath: isProduction ? EXPORT_BASE_PATH : "",
  env: {
    NEXT_PUBLIC_BASE_PATH: isProduction ? EXPORT_BASE_PATH : "",
  },
  images: {
    unoptimized: true,
  },
};

export default nextConfig;
