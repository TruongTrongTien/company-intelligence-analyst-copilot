import { describe, expect, test } from "vitest";

import { resolveApiBaseUrl } from "./api";

describe("resolveApiBaseUrl", () => {
  test("prefers the internal API URL when one is provided", () => {
    expect(
      resolveApiBaseUrl({
        INTERNAL_API_URL: "http://backend:8000",
        NEXT_PUBLIC_API_URL: "http://localhost:8000",
      }),
    ).toBe("http://backend:8000");
  });

  test("falls back to the public API URL and then localhost", () => {
    expect(
      resolveApiBaseUrl({
        NEXT_PUBLIC_API_URL: "http://localhost:8000",
      }),
    ).toBe("http://localhost:8000");

    expect(resolveApiBaseUrl({})).toBe("http://localhost:8000");
  });

  test("ignores blank overrides from layered env files", () => {
    expect(
      resolveApiBaseUrl({
        INTERNAL_API_URL: "",
        NEXT_PUBLIC_API_URL: "http://localhost:8000",
      }),
    ).toBe("http://localhost:8000");

    expect(
      resolveApiBaseUrl({
        INTERNAL_API_URL: "   ",
        NEXT_PUBLIC_API_URL: "",
      }),
    ).toBe("http://localhost:8000");
  });
});
