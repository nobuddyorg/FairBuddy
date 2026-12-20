import { afterEach, expect, it, vi } from "vitest";

import { withBasePath } from "./basePath";

afterEach(() => {
  vi.unstubAllEnvs();
});

it("keeps the path without a base path", () => {
  vi.stubEnv("NEXT_PUBLIC_BASE_PATH", undefined);

  expect(withBasePath("/logo.webp")).toBe("/logo.webp");
});

it("prefixes the path with the base path", () => {
  vi.stubEnv("NEXT_PUBLIC_BASE_PATH", "/FairBuddy");

  expect(withBasePath("/logo.webp")).toBe("/FairBuddy/logo.webp");
});
