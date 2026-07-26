# AIxploria AI Companies Scraper (CSV, JSON & Excel)

A production-grade Python web scraping pipeline that extracts AI tools and companies listed on [AIxploria Ultimate List](https://www.aixploria.com/en/ultimate-list-ai/) directly into **CSV**, **JSON**, and **Excel (.xlsx)** formats.

---

## 📁 Repository Structure

```
WebScrapping/
├── data/                       # Scraped dataset outputs
│   ├── ai_companies.csv        # Production CSV export
│   ├── ai_companies.json       # Structured JSON dataset
│   └── ai_companies.xlsx       # Multi-sheet Excel workbook
├── src/                        # Python package modules
│   ├── config.py               # Configuration & paths
│   ├── models/                 # Pydantic data schemas
│   │   ├── __init__.py
│   │   └── company.py          # Company & Category models
│   ├── scraper/                # Scraping & crawling engine
│   │   ├── __init__.py
│   │   ├── parser.py           # BeautifulSoup HTML extraction
│   │   └── crawler.py          # HTTP Client, retries, deep crawler
│   ├── storage/                # Data export handlers
│   │   ├── __init__.py
│   │   └── exporter.py         # CSV, JSON, and Excel export logic
│   └── utils/                  # Utility helpers
│       ├── __init__.py
│       └── logger.py           # Rich CLI logger
├── tests/                      # Automated unit test suite
│   ├── test_parser.py
│   └── test_storage.py
├── cli.py                      # CLI runner
├── requirements.txt            # Python dependencies
└── README.md                   # Documentation
```

---

## ⚡ Setup & Quick Start

### 1. Create & Activate Virtual Environment (`.venv`)

**On Windows (PowerShell):**
```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

**On Windows (Command Prompt):**
```cmd
python -m venv .venv
.\.venv\Scripts\activate.bat
```

**On macOS / Linux:**
```bash
python3 -m venv .venv
source .venv/bin/activate
```

---

### 2. Install Dependencies
```bash
pip install -r requirements.txt
```

---

### 3. Scrape AI Companies
Scrape tools directly from AIxploria:
```bash
python cli.py scrape
```

This will automatically create 3 output files in `data/`:
- `data/ai_companies.csv`
- `data/ai_companies.json`
- `data/ai_companies.xlsx`

For deep category crawling across subpages:
```bash
python cli.py scrape --deep --max-categories 10
```

---

### 4. Filter & List Companies via CLI
```bash
# Filter by category
python cli.py list --category "Video Generators" --limit 10

# Filter by pricing model (Free, Freemium, Paid, Free Trial)
python cli.py list --pricing Free --limit 10

# Search by keyword
python cli.py list --search "GPT" --limit 10
```

---

## 📊 Output Dataset Files

1. **`data/ai_companies.csv`**:
   Standard CSV file compatible with Excel, Pandas, and any spreadsheet application.
2. **`data/ai_companies.xlsx`**:
   Formatted Excel workbook featuring 2 tabs:
   - `AI Companies`: Contains all tool records.
   - `Categories`: Contains category breakdown and counts.
3. **`data/ai_companies.json`**:
   Complete structured JSON dataset with metadata, categories, and company array.

---

## 🧪 Unit Tests

Run automated pytest suite:
```bash
python -m pytest tests/
```
