import { IncomingMessage, ServerResponse } from "node:http";
import { Socket } from "node:net";
import type { Connect, Plugin } from "vite";
import { afterEach, describe, expect, it, vi } from "vitest";
import viteConfig, { rejectStandaloneApi, standaloneApiGuard } from "../vite.config";

afterEach(() => {
  vi.unstubAllEnvs();
  vi.restoreAllMocks();
});

function getConfig() {
  return viteConfig({ command: "serve", mode: "development" });
}

function hasStandaloneGuard(config: ReturnType<typeof getConfig>) {
  return config.plugins
    ?.flat()
    .some((plugin) => plugin && "name" in plugin && plugin.name === "hipercare-standalone-api");
}

describe("frontend-only Vite configuration", () => {
  it.each([undefined, "", "0", "false", "true", "yes", "01", " 1 "])(
    "does not proxy for HIPERCARE_DEV_API_PROXY=%s",
    (value) => {
      vi.stubEnv("HIPERCARE_DEV_API_PROXY", value);
      const config = getConfig();
      expect(config.server?.proxy).toEqual({});
      expect(config.preview?.proxy).toEqual({});
      expect(hasStandaloneGuard(config)).toBe(true);
      expect(config.server).toMatchObject({ host: "0.0.0.0", port: 3000, strictPort: true });
    },
  );

  it("enables only the same-origin localhost API proxy for an explicit 1", () => {
    vi.stubEnv("HIPERCARE_DEV_API_PROXY", "1");
    const config = getConfig();
    const proxy = config.server?.proxy ?? {};
    const entries = Object.entries(proxy);
    expect(entries).toHaveLength(1);
    const [path, options] = entries[0]!;
    expect(options).toEqual({ target: "http://localhost:8000", changeOrigin: false });
    expect(new RegExp(path).test("/api/v1/synthetic-pipeline-runs/demo/")).toBe(true);
    expect(new RegExp(path).test("/api?query=demo")).toBe(true);
    expect(new RegExp(path).test("/apiary")).toBe(false);
    expect(config.preview?.proxy).toEqual(proxy);
    expect(hasStandaloneGuard(config)).toBe(false);
    // The opt-in is server-side configuration, never a client-side define.
    expect(config.define).toBeUndefined();
  });

  it("registers the standalone response before dev and preview SPA fallbacks", () => {
    const use = vi.fn<(...args: unknown[]) => Connect.Server>();
    const plugin = standaloneApiGuard() satisfies Plugin;
    expect(plugin.configureServer({ middlewares: { use } })).toBeUndefined();
    expect(plugin.configurePreviewServer({ middlewares: { use } })).toBeUndefined();
    expect(use.mock.calls).toEqual([[rejectStandaloneApi], [rejectStandaloneApi]]);
  });
});

// Exercise real Node request/response objects without binding or connecting a
// socket. This is middleware coverage, not live server/browser verification.
function invoke(url: string | undefined, method = "GET") {
  const socket = new Socket();
  const request = new IncomingMessage(socket);
  if (url !== undefined) request.url = url;
  request.method = method;
  const response = new ServerResponse(request);
  const end = vi.spyOn(response, "end").mockImplementation(() => response);
  const next = vi.fn();
  try {
    rejectStandaloneApi(request, response, next);
  } finally {
    socket.destroy();
  }
  return { response, end, next };
}

describe("standalone API requests", () => {
  it.each([
    "/api",
    "/api?demo=1",
    "/api/config",
    "/api/status",
    "/api/trpc",
    "/api/auth/get-session",
    "/api/trpc/settings.ai?batch=1&input=%7B%7D",
    "/api/v1/synthetic-pipeline-runs/demo/",
  ])("returns a local uncached error for %s, not HTML or mock success", (url) => {
    const { response, end, next } = invoke(url);
    expect(response.statusCode).toBe(404);
    expect(response.getHeader("Content-Type")).toBe("application/json; charset=utf-8");
    expect(response.getHeader("Cache-Control")).toBe("no-store");
    expect(end).toHaveBeenCalledOnce();
    expect(JSON.parse(end.mock.calls[0]?.[0] as string)).toEqual({
      error: "api_proxy_disabled",
      message: "Backend API forwarding is disabled for this frontend prototype.",
    });
    expect(next).not.toHaveBeenCalled();
  });

  it("rejects POST locally and returns no body for HEAD", () => {
    expect(invoke("/api/v1/synthetic-pipeline-runs/demo/review/", "POST").response.statusCode).toBe(
      404,
    );
    const { response, end, next } = invoke("/api/status", "HEAD");
    expect(response.statusCode).toBe(404);
    expect(end).toHaveBeenCalledWith(undefined);
    expect(next).not.toHaveBeenCalled();
  });

  it.each([
    "/",
    "/patients/demo-a",
    "/synthetic-runs/demo/review",
    "/src/main.tsx",
    "/@vite/client",
    "/assets/index.js",
    "/apiary",
    undefined,
  ])("leaves normal page, asset and HMR handling alone: %s", (url) => {
    const { response, end, next } = invoke(url);
    expect(response.statusCode).toBe(200);
    expect(response.getHeaders()).toEqual({});
    expect(end).not.toHaveBeenCalled();
    expect(next).toHaveBeenCalledOnce();
  });
});
