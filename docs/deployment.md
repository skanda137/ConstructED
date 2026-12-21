# Deployment handoff

The default frontend is a built React app, served with its API by `app.dashboard_api:app`. The [public demo](https://constructed.onrender.com) runs on Render.

## React dashboard

1. Install Python dependencies from requirements.txt.
2. Build assets with `cd dashboard`, `npm ci`, `npm run build`. Keep the resulting `dashboard/dist/` in the deployment filesystem; it is ignored by Git, so build it during deployment.
3. Configure private backend environment variables:

```text
LLM_PROFILE=nvidia
LLM_PROVIDER=openai
LLM_BASE_URL=https://integrate.api.nvidia.com/v1
LLM_MODEL=nvidia/nemotron-3.5-lightning-30b-a3b
LLM_SERVICE=NVIDIA
LLM_API_KEY=YOUR_PRIVATE_NVIDIA_KEY
PYTHONUTF8=1
```

4. Start `uvicorn app.dashboard_api:app --host 0.0.0.0 --port PORT` with the host's assigned port. The local launcher deliberately binds only to localhost. A public deployment needs the host's HTTPS and access controls appropriate to who can spend the owner's model quota.
5. Verify `/api/health`, student diagnosis, custom input, follow-up, and teacher filtering/export on the deployed URL.

The cached teacher view uses `data/classroom_results.json`, produced by Groq on 25 simulated answers. It does not call an AI on page load. Keep model keys in backend secrets, never in Vite variables or source. The backend does not load Streamlit secrets.toml.

This source contains no login or production account system. API diagnosis context is memory-only, bounded to 256 sessions and one hour. A multi-worker deployment would need shared session storage or sticky routing for follow-ups. Use one worker for this prototype.

## Legacy Streamlit option

The old `app/streamlit_app.py` can still be deployed to Streamlit Community Cloud with its top-level LLM settings in private secret settings. That publishes the older interface, not the React redesign. See [Streamlit's documentation](https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app).

Groq remains available by changing backend endpoint/model/key together. Historical Groq benchmark numbers do not describe NVIDIA performance. Do not combine outputs from different models as a single benchmark run.

The default configuration and request parameters are defined in `config/model_profiles.json`. Set `LLM_PROFILE=nvidia` for shipping and keep endpoint/model variables identical to that profile. See docs/day1-model-and-evaluation.md. The dashboard and evaluator read the same profile; no automatic Groq fallback occurs.
# Render deployment

The repository includes a multi-stage Dockerfile that builds the React frontend and serves it through the FastAPI backend. The Render blueprint specifies a free web service, NVIDIA profile, health endpoint and a private NVIDIA_API_KEY prompt. Use one worker because diagnosis sessions live in memory. Render may suspend an inactive free service; a recorded walkthrough is useful during cold starts.

1. In Render, choose New Blueprint and connect the ConstructED GitHub repository. Select the deployment branch or merged main.
2. Supply NVIDIA_API_KEY in Render's private environment settings. Never paste a key into GitHub, the blueprint, or frontend variables.
3. Deploy the blueprint. Confirm the build succeeds and open the assigned HTTPS URL.
4. Test /api/health, bootstrap, diagnosis, follow-up, transfer, teacher actions, filtering and export.

References: https://render.com/docs/blueprint-spec and https://render.com/docs/free.
