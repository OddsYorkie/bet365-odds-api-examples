# bet365 odds API examples

Runnable starter projects for [OddsYorkie](https://oddsyorkie.com), a football odds API with bet365 prices, live match stats and fixtures.

OddsYorkie reads bet365's football markets and serves them as JSON over REST, with a WebSocket for live changes. There is no scraping: it is a maintained API, so nothing breaks when bet365 changes its site.

## The free plan

A free key gets the seven main markets: full-time and half-time result, double chance, both teams to score, goals, goal lines and Asian handicaps. Prices are a minute behind, with 60 requests a minute and 1,000 a day. It also covers fixtures, live match stats, weather, teams and competitions. Every example here works on it.

Paid plans add every match and team market (corners, cards, shots and more), player markets, the Bet Builder, the live tracker, stats on teams and competitions, price history and the WebSocket. See [the plans](https://oddsyorkie.com/#pricing).

Get a key at [oddsyorkie.com](https://oddsyorkie.com), or use the [RapidAPI listing](https://rapidapi.com/mail-JkJFrFGZA/api/oddsyorkie).

## Examples

| Folder | Language | What it does |
| --- | --- | --- |
| [python-quickstart](python-quickstart) | Python | Lists live matches with their score and full-time result prices |
| [notebooks](notebooks) | Python, Jupyter | Live matches, odds and stats in pandas, with a chart of corners |
| [telegram-odds-alerts](telegram-odds-alerts) | Python | Sends a Telegram message when a price moves more than a set percentage |
| [value-finder](value-finder) | Python | Compares two bet365 markets with the margin removed and flags prices that disagree |
| [google-sheets](google-sheets) | Apps Script | A menu and a custom function that pull live prices into a Google Sheet |
| [node-quickstart](node-quickstart) | JavaScript | The quickstart with plain `fetch` in Node 18 or later |
| [curl](curl) | Shell | Copy-paste calls for every free endpoint |

Each folder has its own README, its dependencies and a `.env.example`. Copy it to `.env` and add your key.

## The Python SDK

The Python examples use [oddsyorkie](https://github.com/oddsyorkie/oddsyorkie-python), the Python client:

```bash
pip install oddsyorkie
```

To use a local checkout of the SDK instead, clone it next to this repository and install it in editable mode before the example's requirements:

```bash
pip install -e ../oddsyorkie-python
pip install -r requirements.txt
```

## Links

- [OddsYorkie](https://oddsyorkie.com)
- [API documentation](https://oddsyorkie.com/docs)
- [Plans](https://oddsyorkie.com/#pricing)
- [RapidAPI listing](https://rapidapi.com/mail-JkJFrFGZA/api/oddsyorkie)
- [Python SDK](https://github.com/oddsyorkie/oddsyorkie-python)

The examples are for learning and building. None of them is betting advice.

## GitHub topics

To set on the repository: `bet365`, `bet365-api`, `odds-api`, `football-odds`, `sports-betting`, `python`.

## Licence

MIT
