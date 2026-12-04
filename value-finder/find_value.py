"""Flag bet365 prices that disagree with bet365's own prices in a related market.

The full-time result (home, draw, away) and double chance (home or draw, away
or draw, home or away) describe the same three outcomes. With the margin taken
out, each market implies a probability for every selection in the other. Where
a price pays more than the other market says it should, it is flagged.

This is a teaching example, not betting advice. Two markets from one
bookmaker usually agree once the margin is removed, small gaps are noise,
and prices move. A flag is a reason to look, not a reason to bet.
"""

import argparse
from datetime import datetime
from zoneinfo import ZoneInfo

from dotenv import load_dotenv
from oddsyorkie import OddsYorkie

RESULT = "match.result"
DOUBLE_CHANCE = "match.double_chance"


def fair_probabilities(prices, outcomes_per_selection=1):
    """Implied probabilities with the margin removed in proportion to each price.

    In double chance every outcome sits in two selections, so the fair book
    adds up to 2, not 1.
    """
    implied = {name: 1 / price for name, price in prices.items()}
    book = sum(implied.values()) / outcomes_per_selection
    return {name: value / book for name, value in implied.items()}, book - 1


def compare(result, double_chance):
    """Every selection's price against the probability the other market implies."""
    result_fair, result_margin = fair_probabilities(result)
    double_fair, double_margin = fair_probabilities(double_chance, outcomes_per_selection=2)

    from_result = {
        "home_or_draw": result_fair["home"] + result_fair["draw"],
        "away_or_draw": result_fair["away"] + result_fair["draw"],
        "home_or_away": result_fair["home"] + result_fair["away"],
    }
    from_double = {
        "home": 1 - double_fair["away_or_draw"],
        "draw": 1 - double_fair["home_or_away"],
        "away": 1 - double_fair["home_or_draw"],
    }

    rows = []
    for market, prices, other in ((RESULT, result, from_double), (DOUBLE_CHANCE, double_chance, from_result)):
        for selection, price in prices.items():
            probability = other[selection]
            rows.append(
                {
                    "market": market,
                    "selection": selection,
                    "price": price,
                    "fair_price": 1 / probability,
                    "edge": probability * price - 1,
                }
            )
    return rows, result_margin, double_margin


def decimals(market):
    return {name: price["decimal"] for name, price in market.items() if price}


def main():
    load_dotenv()
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--date", default=datetime.now(ZoneInfo("Europe/London")).date().isoformat())
    parser.add_argument("--tz", default="Europe/London")
    parser.add_argument("--min-edge", type=float, default=0.0, help="flag edges above this, e.g. 0.02 for 2%%")
    parser.add_argument("--limit", type=int, default=50, help="matches to check, at most 50")
    args = parser.parse_args()

    client = OddsYorkie()
    fixtures = client.matches.list(
        status="scheduled", date=args.date, tz=args.tz, market=[RESULT, DOUBLE_CHANCE], limit=min(args.limit, 50)
    )
    if not fixtures.data:
        print(f"No matches on {args.date} with both markets priced.")
        return

    names = {match["id"]: f"{match['home']['name']} v {match['away']['name']}" for match in fixtures.data}
    odds = client.odds.batch(list(names), markets=[RESULT, DOUBLE_CHANCE], fields="markets")

    checked = flagged = 0
    for entry in odds.data:
        markets = (entry["data"] or {}).get("markets") or {}
        if RESULT not in markets or DOUBLE_CHANCE not in markets:
            continue
        checked += 1
        rows, result_margin, double_margin = compare(decimals(markets[RESULT]), decimals(markets[DOUBLE_CHANCE]))
        for row in rows:
            if row["edge"] > args.min_edge:
                flagged += 1
                print(
                    f"{names[entry['match']]}: {row['market']} {row['selection']} at {row['price']:.2f},"
                    f" fair {row['fair_price']:.2f} from the other market, edge {row['edge']:+.1%}"
                    f" (margins {result_margin:.1%} and {double_margin:.1%})"
                )

    print(f"\n{args.date}: {checked} checked, {flagged} flagged above an edge of {args.min_edge:.1%}.")
    print("Not betting advice: a gap between two markets is usually noise or a price about to move.")


if __name__ == "__main__":
    main()
