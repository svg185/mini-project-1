# Searchly (Python + Flask)

## Run locally

1. Install dependencies:
   pip install -r requirements.txt
2. Set Gemini key (PowerShell):
   $env:GEMINI_API_KEY="your_api_key_here"
3. Start server:
   python app.py
4. Open:
   http://127.0.0.1:5000

## Behavior

- `Search` first calls Gemini API and shows AI answer in-app.
- Search results use MediaWiki Action API modules for Wikipedia search, article details, extracts, and thumbnails.
- Search forms open results in a new browser tab.
- `I'm Feeling Lucky` redirects to first likely matching page.

## API endpoint

- `GET /api/gemini-search?q=your query`
