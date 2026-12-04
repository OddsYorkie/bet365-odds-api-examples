# Value finder

Compares two bet365 markets that describe the same outcomes, the full-time result and double chance, and flags a price that pays more than the other market says it should.

It is a short, honest example of working with prices: implied probability, taking out the margin, and comparing markets. It is not a model that beats the bookmaker.

## How it works

1. A decimal price of 2.50 implies a probability of 1 / 2.50 = 40%.
2. The implied probabilities of a market add up to more than 100%. The excess is the margin. Dividing each one by the total takes the margin out.
3. Home or draw in double chance is the same bet as home plus draw in the result market. So each market gives a fair probability for every selection in the other.
4. Edge is fair probability times price, minus 1. A positive edge means this price pays more than the other market implies. Those are flagged.

Most days nothing is flagged, because two markets from one bookmaker agree once the margin is out. When something is flagged, the gap is usually small and often gone a minute later.

## Run it

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env   # then put your key in .env
python find_value.py                         # today's matches, UK time
python find_value.py --date 2026-12-05 --min-edge 0.02
```

```
Chelsea v Liverpool: match.result home at 3.30, fair 3.39 from the other market, edge -2.6% (margins 5.8% and 6.7%)

2026-12-05: 1 checked, 1 flagged above an edge of -3.0%.
```

That run used `--min-edge -0.03` to show what a line looks like. With the default of 0, nothing in that match is flagged.

It makes two requests: the day's matches that price both markets, then their odds in one batch. Both markets are on the Free plan.

## Disclaimer

This is not betting advice. A flag is a reason to look, not a reason to bet. Prices on the Free plan are a minute behind. Bet only what you can afford to lose. If gambling stops being fun, visit [BeGambleAware](https://www.begambleaware.org).
