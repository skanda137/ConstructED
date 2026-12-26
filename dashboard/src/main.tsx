import React from "react";
import { createRoot } from "react-dom/client";
import "@fontsource-variable/figtree";
import { App } from "./App";
import "./styles.css";
import "./effects.css";
createRoot(document.getElementById("root")!).render(
  <React.StrictMode>
    <App />
  </React.StrictMode>,
);
