import react from "@vitejs/plugin-react";
import { defineConfig, type Connect, type Plugin, type ProxyOptions } from "vite";

const apiPath = "^/api(?:/|\\?|$)";
const apiRequest = new RegExp(apiPath);

// Do not turn stray API requests into either backend traffic or a successful
// HTML SPA response. This is a local development response, not a mock API.
export const rejectStandaloneApi: Connect.NextHandleFunction = (request, response, next) => {
  if (!apiRequest.test(request.url ?? "")) {
    next();
    return;
  }
  response.statusCode = 404;
  response.setHeader("Content-Type", "application/json; charset=utf-8");
  response.setHeader("Cache-Control", "no-store");
  response.end(
    request.method === "HEAD"
      ? undefined
      : JSON.stringify({
          error: "api_proxy_disabled",
          message: "Backend API forwarding is disabled for this frontend prototype.",
        }),
  );
};

export function standaloneApiGuard() {
  const attach = ({ middlewares }: { middlewares: Pick<Connect.Server, "use"> }) => {
    middlewares.use(rejectStandaloneApi);
  };
  return {
    name: "hipercare-standalone-api",
    configureServer: attach,
    configurePreviewServer: attach,
  } satisfies Plugin;
}

export default defineConfig(() => {
  // Shell-only opt-in, deliberately not VITE_* or loaded from an env file.
  // This enables transport only; it does not start or authorize a backend.
  const apiProxyEnabled = process.env.HIPERCARE_DEV_API_PROXY === "1";
  const proxy: Record<string, ProxyOptions> = apiProxyEnabled
    ? { [apiPath]: { target: "http://localhost:8000", changeOrigin: false } }
    : {};

  return {
    plugins: [react(), ...(apiProxyEnabled ? [] : [standaloneApiGuard()])],
    server: {
      host: "0.0.0.0",
      port: 3000,
      strictPort: true,
      proxy,
    },
    // Preview must not accidentally restore forwarding through Vite defaults.
    preview: { proxy },
  };
});
