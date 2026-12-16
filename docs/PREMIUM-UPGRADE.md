# Premium UI & Advanced Intelligence upgrade

Apply to the existing working project, not a fresh database. Stop frontend and backend, back up or commit the current source, and copy only the files in the patch archive over the matching project paths. No migration is required. Keep your existing .env, storage, database and Git history.

## Changes
- Emerald hero, responsive panels, accessible focus indicators, persistent light/dark theme and scrollable mobile navigation.
- Lazy-loaded routes; shared chart dependencies may still produce a large chunk.
- Analytics completeness, missing-column chart, descriptive statistics, category charts and correlation matrix.
- Forecast historical/forecast legend, compact dates, holdout MAE and forecast total. Existing linear trend algorithm retained.
- Model registry metric cards and existing prediction workflow; compare only like-for-like tasks and datasets.
- AI prompt suggestions, session transcript, safe limited Markdown formatting, provider/model metadata, opt-in preserved. Each question is independent; no conversational memory sent to LLM.
- JSON and text report exports, raw technical details collapsed by default.
- Missing-by-column aggregate added to analytics and a regression test.

## Windows verification
From project root, run `cd backend`, activate `.venv`, and run `python -m pytest -q`. For integration tests use the existing isolated `datamind_ai_test` configuration and both integration flags, never the live database. Expected count: 97 collected if the supplied snapshot is unchanged. Restore environment variables afterwards.
From frontend run `npm run lint`, `npm run build`, `npm run dev`. Start backend in its configured Gemini environment using the existing Uvicorn command. Test analytics, forecasting, training, registry prediction, cleaning, batch upload, theme persistence, AI consent on/off, exports and mobile navigation. Confirm no secrets in Git before committing.

## Verification in packaging environment
TypeScript application check passed with available TypeScript 5.8.3 and uploaded declaration files. Six analytics tests passed. Full backend suite could not collect because psycopg is not installed here. Native Windows TypeScript 7 and Vite binaries cannot run in this Linux environment; production build and browser testing remain required locally. No live database or Gemini requests were made.
