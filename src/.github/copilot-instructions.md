**Repository Overview**
- **Purpose:** A web-scraping pipeline focused on collecting municipal PDF documents and tables (Development Charges / rates) and saving extracted tables to Excel.
- **Major pieces:** `web_scrapping/` (scrapers & handlers), `tools/` (utilities for IO, logging, strings, urls), `prepocessing/` (PDF classification helpers), and `global_var.py` (central configuration & globals).

**How This Code Fits Together**
- `web_scrapping/link_search.py`: orchestrates scraping flows. Key async entrypoints: `scrape_all()`, `scrape_mun_pages(MUN_NAME)`, `scrape_pages(urls)` which call the internal `_scrape_page(url)`.
- `_scrape_page` delegates to `web_scrapping/pdf_handler.py` (`handle_pdfs` / `handle_potential_pdf_link`) and `web_scrapping/table_handler.py` (`handle_tables`). Those handlers decide relevance and persist data.
- `global_var.py` defines runtime flags (`FAST_MODE`), data locations (`DATA_DIR`, `MUN_DIR`) and shared state (`working_mun_data`, `dc_links_dict`, `dc_reverse_dict`). Many modules import and mutate `working_mun_data` — treat it as a process-scoped mutable context.

**Configuration & Quick Start**
- Edit `global_var.py` before running: set `VERSION` (used inside `DATA_DIR`) and `FAST_MODE` as needed. NOTE: defaults point to Linux paths (`/home/tangj/...`); update `DATA_DIR`/`MUN_DIR` to valid paths on your machine (Windows users must change to e.g. `C:\\...`).
- Required Python packages (inferred from imports): `playwright`, `pandas`, `aiohttp`, `aiofiles`, `pikepdf`, `rapidfuzz`, `openpyxl`, `html5lib`, and their transitive deps. Install and initialize Playwright browsers:
```
pip install playwright pandas aiohttp aiofiles pikepdf rapidfuzz openpyxl html5lib
python -m playwright install
```

**Running the scrapers (examples)**
- From a Python REPL or small runner script (the functions are async):
```
import asyncio
from web_scrapping.link_search import scrape_all
asyncio.run(scrape_all())
```
- To scrape a single municipality (name must exist in `dc_links.json`):
```
from web_scrapping.link_search import scrape_mun_pages
asyncio.run(scrape_mun_pages('MUNICIPALITY_NAME'))
```

**Project-specific patterns & conventions**
- Global mutable context: `working_mun_data` is set by `change_working_data(MUN_NAME)` and relied on by handlers to write files — do not call lower-level handlers without first calling `change_working_data`.
- Logging: `tools/logger.py` writes logs to `DATA_DIR/logs` (paths configured in `global_var.py`). Check `debug.log` and `warnings.log` for troubleshooting.
- File IO: use `tools/file_io_tools.py` utilities (`df_to_excel` appends/replaces sheets, `get_all_pdfs`, `hash_pdf_file`). PDF content is hashed (via `pikepdf`) for deduplication checks.
- Relevance detection:
  - PDFs: `web_scrapping/pdf_handler.py` uses keyword matching on link text and filename (patterns in `KEYWORDS_DC`, `KEYWORDS_RATES`) to decide `relevant` vs `other` folders.
  - Tables: `web_scrapping/table_handler.py` uses `pandas.read_html`, then `check_table()` checks numeric-cell ratio (>0.3) and keyword presence (service/type keywords) to mark a table relevant.
- Fast vs full mode: `FAST_MODE=True` removes non-essential DOM nodes and restricts visible link selection. Useful for faster runs but may skip some content.

**Important integration points & gotchas**
- `dc_links.json` is required by `global_var.py` (`get_dc_links_json()`) and drives scraping targets. If missing or path is incorrect, scrapers will fail at startup.
- Many paths default to Unix locations inside `DATA_DIR`. Update `global_var.py` for cross-platform development.
- Playwright is used for dynamic pages; ensure browsers are installed (`python -m playwright install`) and that network access is available.
- `handle_potential_pdf_link` downloads PDFs and writes to `working_mun_data['dir']/pdfs/{relevant|other}` — ensure these directories are writable.

**Where to look for changes & examples**
- Orchestration: `web_scrapping/link_search.py`
- PDF logic: `web_scrapping/pdf_handler.py`
- Table logic & Excel output: `web_scrapping/table_handler.py` and `tools/file_io_tools.py`
- Logging configuration: `tools/logger.py` and `global_var.py`

If anything here is unclear or you'd like the instructions expanded (e.g., a recommended `requirements.txt`, an example runner script, or Windows-specific path guidance), tell me which parts to expand and I'll iterate.
