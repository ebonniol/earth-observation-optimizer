import { defineConfig } from "vite";
import { viteStaticCopy } from "vite-plugin-static-copy";

export default defineConfig({
  define: { CESIUM_BASE_URL: JSON.stringify("/cesium/") },
  plugins: [
    viteStaticCopy({
      targets: ["Workers", "ThirdParty", "Assets", "Widgets"].map((name) => ({
        src: "node_modules/cesium/Build/Cesium/" + name,
        dest: "cesium",
        rename: { stripBase: 4 },
      })),
    }),
  ],
  server: {
    host: "127.0.0.1",
    strictPort: true,
    port: 5173,
    proxy: { "/api": "http://127.0.0.1:8000" },
  },
  preview: { host: "127.0.0.1", strictPort: true, port: 4173, proxy: {} },
});
