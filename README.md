# NEXUS INTELLIGENCE
AI-Powered News & Market Research

Explore company and industry coverage, filter articles by publisher and publication date, compare search volumes and export cited equity briefs. Executive Overview and News Analytics aggregate session data. Saved Research includes a selectable history of reports.

## Local setup
Open this folder in VS Code. Run in Windows PowerShell with Python 3.10 or later.

```powershell
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python -m streamlit run app.py
```

If activation is blocked, use .venv\Scripts\python.exe -m pip install -r requirements.txt and .venv\Scripts\python.exe -m streamlit run app.py.

## Connect providers
1. Sign in or register at [Groq Console](https://console.groq.com/keys). Open API Keys, create a key and copy it into **GROQ_API_KEY**.
2. Register or sign in at [NewsAPI](https://newsapi.org/). Copy your dashboard key into **NEWS_API_KEY**.
3. Use the masked fields in API Configuration, click **Load available models**, select or type a chat model available to your project, test each connection and save. Tests consume quota. Session settings expire when the session ends.

For persistent local access create or edit .env alongside app.py. **Replace only the values on the first two lines** and restart the app.

```dotenv
GROQ_API_KEY=PASTE_YOUR_GROQ_KEY_HERE
NEWS_API_KEY=PASTE_YOUR_NEWSAPI_KEY_HERE
GROQ_MODEL=openai/gpt-oss-20b
```

Never share this file. Streamlit secrets override environment variables, which override .env. Keep credentials out of queries.

## Research workflow
Run AI News Research or Market & Company Intelligence. Use short keywords, a supported language and optional dates. NewsAPI Everything returns up to ten items per page via HTTPS requests. Duplicate titles and URLs on each page are removed. Results are cached for five minutes per session. LangChain sends your query and article metadata to ChatGroq. Compare bracketed citations with the numbered original links. Use News Explorer to filter retrieved coverage. Download text reports before closing the tab. Saved items and history are session-only. Deleting a saved copy leaves the search in history.

## Deployment
Push app.py (Streamlit and Plotly), langchain_config.py (providers and model chain), requirements.txt and .gitignore to GitHub. Exclude .env and .streamlit/secrets.toml. In Streamlit Community Cloud select the repository, branch and app.py. Under advanced settings add the same three names as top-level secrets with quoted TOML string values. Deploy privately to trusted users only. Shared credentials share quota. Check both providers' licensing before deployment.

## Troubleshooting
- Unauthorized access means checking keys, permissions and active configuration precedence. Check [Groq models](https://console.groq.com/docs/models) and account limits if generation fails. A successful test cannot guarantee enough tokens for a larger report.
- For rate limits wait for reset. For plan errors reduce dates or page number. Review [NewsAPI parameters](https://newsapi.org/docs/endpoints/everything). Delays and historical coverage depend on your plan.
- Empty results can reflect narrow filters, unavailable links or missing dates. Broaden the search. If a timeout or malformed model response occurs, retry. Use original sources when evidence is insufficient.
- Descriptions can be missing or truncated. Models can misinterpret evidence even with valid citation numbers. No full articles are fetched. This tool does not provide investment advice.

## Dashboard and connections
All nine pages open without credentials. Executive Overview counts unique article URLs, named publishers and completed searches, including cached searches. Today uses the original retrieval date in UTC. Latest article date uses publication time. Status reflects the last request or test for each saved provider and selected model. A saved key starts untested. No background checks consume quota. Use API Configuration to test again.
