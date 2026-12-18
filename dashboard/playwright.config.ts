import { defineConfig } from "@playwright/test";
export default defineConfig({
  testDir: "./tests",
  timeout: 30000,
  use: {
    baseURL: "http://localhost:8501",
    browserName: "chromium",
    channel: "msedge",
    viewport: { width: 1440, height: 1000 },
  },
  workers: 1,
  reporter: "list",
});
