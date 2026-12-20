import type { NextConfig } from "next";

// pages-deploy.yml sets PAGES_BASE_URL to the Pages site URL (actions/configure-pages);
// its path becomes basePath: "/FairBuddy" for the project site, empty on a custom domain.
const pagesUrl = process.env.PAGES_BASE_URL;

/** Where the export is served, which `next build` bakes into every asset URL. Unset (CI, local builds): /FairBuddy. */
export const EXPORT_BASE_PATH =
  pagesUrl === undefined
    ? "/FairBuddy"
    : new URL(pagesUrl).pathname.replace(/\/$/, "");

const isProduction = process.env.NODE_ENV === "production";

const nextConfig: NextConfig = {
  output: "export",
  // `next dev` serves from the root; the base path applies only to the built export.
  basePath: isProduction ? EXPORT_BASE_PATH : "",
  env: {
    NEXT_PUBLIC_BASE_PATH: isProduction ? EXPORT_BASE_PATH : "",
  },
  images: {
    unoptimized: true,
  },
};

export default nextConfig;
