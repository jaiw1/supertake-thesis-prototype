# Thesis-to-basket prototype (public market data)

Type a plain-language thesis (or pick one of five samples) and get a ticker basket with weights, per-name rationale, "what would break it", and every step of the logic: thesis → themes → exposed names → weights.

Live page: https://jaiw1.github.io/supertake-thesis-prototype/

- `universe.json`: 47 US-listed names with theme tags and exposure scores (1–3), written from public business descriptions
- `fetch_market.py`: snapshot of public market data — prices and 1-year weekly history from Yahoo Finance's public chart endpoint, shares outstanding from SEC XBRL (diluted weighted-average shares where a company reports share classes separately)
- `market.json`: the snapshot used by the page (prices as of the 1 Dec 2026 close)
- `template.html` + data → `index.html`

Weighting: score² × market cap^¼, top 10, $5bn floor, 15% cap (1.5 ÷ n for smaller baskets).

Illustrative baskets. Not investment advice.
