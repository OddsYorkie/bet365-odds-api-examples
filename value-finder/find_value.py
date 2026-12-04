"""Flag bet365 double chance prices that pay more than bet365's own full-time result prices imply.

The full-time result (home, draw, away) and double chance (home or draw, away
or draw, home or away) describe the same three outcomes. With the margin taken
out of the result market, adding two of its probabilities gives a fair
probability for each double chance selection. Where a double chance price pays
more than that, it is flagged.

This is a teaching example, not betting advice. Taking the margin out is an
estimate, two markets from one bookmaker usually agree, small gaps are noise,
and prices move. A flag is a reason to look, not a reason to bet.
"""

import argparse
from datetime import datetime
from zoneinfo import ZoneInfo

from dotenv import load_dotenv
from oddsyorkie import OddsYorkie

RESULT = "match.result"
DOUBLE_CHANCE = "match.double_chance"
RESULT_SELECTIONS = ("home", "draw", "away")
DOUBLE_CHANCE_SELECTIONS = {
    "home_or_draw": ("home", "draw"),
    "away_or_draw": ("away", "draw"),
    "home_or_away": ("home", "away"),
}


def fair_probabilities(prices):
    """Implied probabilities with the margin removed in proportion to each one."""
    implied = {name: 1 / price for name, price in prices.items()}
    book = sum(implied.values())
    return {name: value / book for name, value in implied.items()}, book - 1


def compare(result, double_chance):
    """Each double chance price against the fair probability from the result market."""
    result_fair, result_margin = fair_probabilities(result)
    double_margin = sum(1 / price for price in double_chance.values()) / 2 - 1

    rows = []
    for selection, outcomes in DOUBLE_CHANCE_SELECTIONS.items():
        probability = sum(result_fair[outcome] for outcome in outcomes)
        price = double_chance[selection]
        rows.append(
            {
                "selection": selection,
                "price": price,
                "fair_price": 1 / probability,
                "edge": probability * price - 1,
            }
        )
    return rows, result_margin, double_margin


def decimals(market, selections):
    """The decimal price of every selection, or None when any of them is missing or suspended."""
    if not market:
        return None
    prices = {name: (market.get(name) or {}).get("decimal") for name in selections}
    if not all(prices.values()):
        return None
    return prices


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
        result = decimals(markets.get(RESULT), RESULT_SELECTIONS)
        double_chance = decimals(markets.get(DOUBLE_CHANCE), DOUBLE_CHANCE_SELECTIONS)
        if result is None or double_chance is None:
            continue
        checked += 1
        rows, result_margin, double_margin = compare(result, double_chance)
        for row in rows:
            if row["edge"] > args.min_edge:
                flagged += 1
                print(
                    f"{names[entry['match']]}: {DOUBLE_CHANCE} {row['selection']} at {row['price']:.2f},"
                    f" fair {row['fair_price']:.2f} from {RESULT}, edge {row['edge']:+.1%}"
                    f" (margins {result_margin:.1%} and {double_margin:.1%})"
                )

    print(f"\n{args.date}: {checked} checked, {flagged} flagged above an edge of {args.min_edge:.1%}.")
    print("Not betting advice: a gap between two markets is usually noise or a price about to move.")


if __name__ == "__main__":
    main()
