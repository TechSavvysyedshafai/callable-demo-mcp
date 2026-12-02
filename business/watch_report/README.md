# Watch Hammer Report (sample, Dec 2026)

A sample monthly report for watch dealers and buyers: what popular models fetched at auction against the auction house's estimate.

- Data: Christie's sold-lot archive via the Firecrawl data library (christies-com, search_lots), 4 searches x 5 credits = 20 credits, pulled 2 Dec 2026. Raw result in data/raw_2026-12-02.json.
- eBay UK asking prices were tried; eBay blocked automated access (no charge). Sotheby's not tried yet.
- analyse.py -> data/summary.json (price vs mid-estimate; no exchange rates needed).
- template.html + data/lots_slim.json -> report.html (published as an artifact).
- Not investment advice. Judgment lines are labelled.
