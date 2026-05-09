# Grant Number Extractor

Extracts research grant numbers from scientific journal articles via PMC full-text retrieval and LLM-based extraction.

## Architecture

- **`config.py`** — Shared LLM client (OpenAI SDK → Ollama) and constants. All modules import from here.
- **`db.py`** — SQLite article database (stdlib `sqlite3` only). Schema: `pmid`, `pmcid`, `pmc_available`, `full_text`, `title`, `fetched_at`.
- **`fetcher.py`** — Fetches articles from NCBI. Uses the PMC ID converter to check availability, then fetches JATS XML via efetch and extracts plain text.
- **`extractor.py`** — Calls the LLM to extract grant numbers. Reads the prompt from `prompt_template.txt`.
- **`main.py`** — argparse CLI entry point.
- **`prompt_template.txt`** — Editable prompt template. Uses `{article_text}` as the placeholder. Edit this file directly to tune extraction behavior.

## Running

```bash
.venv/bin/python main.py fetch-and-extract <pmid>
.venv/bin/python main.py fetch <pmid> [--overwrite]
.venv/bin/python main.py extract <pmid>
.venv/bin/python main.py list
```

## Environment Variables

| Variable | Default | Purpose |
|---|---|---|
| `OLLAMA_BASE_URL` | `https://ollama.starkaman.com/v1` | Ollama server |
| `OLLAMA_MODEL` | `gemma4:e4b` | Model for grant extraction |
| `DB_PATH` | `articles.db` | SQLite database path |
| `NCBI_API_KEY` | _(none)_ | Raises NCBI rate limit from 3 to 10 req/sec |

## NCBI Rate Limits

Without `NCBI_API_KEY`: 3 requests/sec (a 0.4s sleep is inserted between the two NCBI calls in `fetcher.py`). With the key, the sleep is skipped.

## Prompt Editing

`prompt_template.txt` is plain text with a single `{article_text}` placeholder. Python's `str.format()` is used, so literal braces in the prompt must be escaped as `{{` and `}}`.
