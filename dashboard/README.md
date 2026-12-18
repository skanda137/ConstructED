# Misconception Radar dashboard

React interface with a Remotion Player radar illustration and a FastAPI backend.

- `npm ci` installs the locked dependencies.
- `npm run build` typechecks and produces `dist/` for the Python server.
- `npm run dev` serves Vite on localhost:5173 and proxies `/api` to localhost:8501.
- `npm run studio` previews the editable `ConceptRadar` composition on localhost:3000.
- `npm test` runs browser interaction checks using Microsoft Edge, with model responses mocked.
- `npm run lint` checks React and Remotion source.

Start the backend from the repository root with `run-local.ps1`. See the root README for setup. Do not put provider keys in frontend variables or files. The radar is an authored procedural illustration, not a real-time analysis visualization. Local font and dependency notices are in `public/licenses/`.
