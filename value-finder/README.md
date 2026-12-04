# Value finder

Compares two bet365 markets that describe the same outcomes, the full-time result and double chance, and flags a double chance price that pays more than the result market says it should.

It is a short, honest example of working with prices: implied probability, taking out the margin, and comparing markets. It is not a model that beats the bookmaker.

## How it works

1. A decimal price of 2.50 implies a probability of 1 / 2.50 = 40%.
2. The implied probabilities of a market add up to more than 100%. The excess is the margin. Dividing each one by the total takes the margin out of the result market.
3. Home or draw in double chance is the same bet as home plus draw in the result market. Adding two fair result probabilities gives a fair probability for each double chance selection.
4. Edge is that fair probability times the double chance price, minus 1. A positive edge means the double chance price pays more than the result market implies, even with its own margin still in it. Those are flagged.

It only goes from the result market to double chance. Going the other way means subtracting double chance probabilities from 1, which magnifies any error in the margin estimate: with a heavy favourite, such as 1.20, 7.00 and 13.0 against double chance at 1.03, 4.50 and 1.07, the away price would show a made-up edge of 13.6%. Compared this way, all three double chance prices come out between -4.5% and -7.5%.

Dividing by the total is the simplest way to take a margin out, and an estimate. Bookmakers tend to put more of their margin on long prices, so the fair chance of an outsider is probably a little lower than this says. Treat small edges as noise.

A match is skipped unless both markets have all three prices. A suspended or unoffered selection comes back as `null`.

## Run it

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env   # then put your key in .env
python find_value.py                         # today's matches, UK time
python find_value.py --date 2026-12-05 --min-edge 0.02
```

`requirements.txt` installs the [oddsyorkie](https://github.com/oddsyorkie/oddsyorkie-python) SDK from GitHub, as it is not on PyPI yet, so you need `git` installed. See [the Python SDK](../README.md#the-python-sdk) to use a local checkout instead.

```
Chelsea v Liverpool: match.double_chance away_or_draw at 1.33, fair 1.40 from match.result, edge -5.1% (margins 5.8% and 6.7%)

2026-12-05: 1 checked, 1 flagged above an edge of -6.0%.
```

That run used `--min-edge -0.06` to show what a line looks like. With the default of 0, nothing in that match is flagged.

It makes two requests: the day's matches that price both markets, then their odds in one batch. Both markets are on the Free plan.

## Disclaimer

This is not betting advice. A flag is a reason to look, not a reason to bet. Prices on the Free plan are a minute behind. Bet only what you can afford to lose. If gambling stops being fun, visit [BeGambleAware](https://www.begambleaware.org).
