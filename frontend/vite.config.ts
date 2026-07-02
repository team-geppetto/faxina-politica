import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";

// Relative base so the static build can be served from any path (nginx root,
// CDN subfolder, or `python -m http.server`). Data is served from ./data.
export default defineConfig({
  base: "./",
  plugins: [react()],
  server: {
    host: true,
    port: 5173,
  },
  build: {
    outDir: "dist",
    chunkSizeWarningLimit: 1200,
  },
});
