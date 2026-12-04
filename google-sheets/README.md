# Google Sheets

Pulls live bet365 prices into a Google Sheet with an Apps Script. It adds an **OddsYorkie** menu that fills a **Live odds** sheet, and a custom function for one price in any cell.

## Set up

1. Open a Google Sheet and choose **Extensions > Apps Script**.
2. Replace the contents of `Code.gs` with [Code.gs](Code.gs) from this folder and save.
3. Reload the sheet. An **OddsYorkie** menu appears.
4. Choose **OddsYorkie > Set API key** and paste your key. Google asks you to authorise the script the first time.
5. Choose **OddsYorkie > Refresh live odds**.

The key is kept in the script's properties, not in a cell, so it does not show in the sheet. Anyone who can edit the script can still read it. `.env.example` is only a reminder of the setting's name: Apps Script does not read it.

## What you get

**Refresh live odds** writes one row per live match, up to 50: competition, teams, score, minute, full-time result and both teams to score. It costs one request for the matches and one for every 25 matches' odds, so two or three requests. The odds are asked for 25 at a time to keep each URL well inside Apps Script's limit.

**Refresh every 5 minutes** adds a time trigger, and **Stop refreshing** removes it. Every 5 minutes is 288 refreshes a day, so 576 requests, or up to 864 when more than 25 matches are live: inside the Free plan's 1,000, with little room to spare.

If the API answers with an error, the script stops with the status and the API's message, such as `OddsYorkie 401 unauthenticated: ...`.

**ODDSYORKIE_PRICE** reads one price into a cell:

```
=ODDSYORKIE_PRICE(A2, "match.result", "home")
=ODDSYORKIE_PRICE(A2, "goals.match", "over", 2.5)
=ODDSYORKIE_PRICE(A2, "match.btts", "yes")
```

The first argument is a match id, such as one from column A of the Live odds sheet. Each match and market is cached for 15 seconds, the rate prices refresh at, so a sheet of formulas does not use a request per cell. Google recalculates custom functions when their arguments change, not on a timer.

## Change it

- `MARKETS` at the top of the script sets which markets the Live odds sheet asks for. Add the columns to `header` and `rows` to match.
- Market keys and their shapes are listed at `GET /markets` and on [oddsyorkie.com/docs](https://oddsyorkie.com/docs).
