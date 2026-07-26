import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";

// Proxy /api to Django so the demo needs no CORS configuration.
export default defineConfig({
  plugins: [react()],
  server: {
    port: 5173,
    proxy: {
      "/api": {
        target: "http://127.0.0.1:8000",
        changeOrigin: true,
      },
    },
  },
});
