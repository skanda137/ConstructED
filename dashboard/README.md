# Misconception Radar dashboard

React interface served by the FastAPI backend.

- `npm ci` installs the locked dependencies.
- `npm run build` typechecks and writes `dist/` for the Python server.
- `npm run dev` serves Vite on localhost:5173 and proxies `/api` to localhost:8501.
- `npm test` runs the browser checks in Microsoft Edge with model replies mocked. Start the server first, with any value in `NVIDIA_API_KEY`.
- `npm run lint` checks the source.

The four visual effects are in `src/effects.tsx` and `src/effects.css`. They use no animation library. Never put provider keys in frontend files.
