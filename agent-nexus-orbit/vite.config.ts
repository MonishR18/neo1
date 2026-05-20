// @lovable.dev/vite-tanstack-config already includes the following — do NOT add them manually
// or the app will break with duplicate plugins:
//   - tanstackStart, viteReact, tailwindcss, tsConfigPaths, cloudflare (build-only),
//     componentTagger (dev-only), VITE_* env injection, @ path alias, React/TanStack dedupe,
//     error logger plugins, and sandbox detection (port/host/strictPort).
// You can pass additional config via defineConfig({ vite: { ... } }) if needed.
import { defineConfig } from "@lovable.dev/vite-tanstack-config";

// Redirect TanStack Start's bundled server entry to src/server.ts (our SSR error wrapper).
// @cloudflare/vite-plugin builds from this — wrangler.jsonc main alone is insufficient.
export default defineConfig({
  tanstackStart: {
    server: { entry: "server" },
  },
  vite: {
    server: {
      // NEXUS UI runs on :8080; API gateway is on :8090 (avoid proxy loop)
      proxy: {
        "/api": { target: "http://127.0.0.1:8090", changeOrigin: true },
        "/health": { target: "http://127.0.0.1:8090", changeOrigin: true },
        "/graphql": { target: "http://127.0.0.1:8090", changeOrigin: true },
        "/auth": { target: "http://127.0.0.1:8088", changeOrigin: true },
      },
    },
  },
});
