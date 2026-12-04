"""List live matches and print their full-time result prices."""

from dotenv import load_dotenv
from oddsyorkie import OddsYorkie


def decimal(prices, outcome):
    selection = prices.get(outcome)
    return f"{selection['decimal']:.2f}" if selection else "-"


def main():
    load_dotenv()
    client = OddsYorkie()

    live = client.matches.list(status="live", has_odds=True, limit=20)
    if not live.data:
        print("No live matches with prices right now. Try again later.")
        return

    names = {match["id"]: f"{match['home']['name']} v {match['away']['name']}" for match in live.data}
    odds = client.odds.batch(list(names), markets="match.result", fields=["state", "markets"])

    print(f"{'Match':48} {'Score':>5} {'Min':>4} {'Home':>6} {'Draw':>6} {'Away':>6}")
    for entry in odds.data:
        if entry["data"] is None:
            continue
        state = entry["data"].get("state") or {}
        score = state.get("score") or {}
        prices = entry["data"]["markets"].get("match.result") or {}
        scoreline = f"{score.get('home', '-')}-{score.get('away', '-')}"
        print(
            f"{names[entry['match']][:48]:48}",
            f"{scoreline:>5}",
            f"{state.get('minute') or '-':>4}",
            f"{decimal(prices, 'home'):>6}",
            f"{decimal(prices, 'draw'):>6}",
            f"{decimal(prices, 'away'):>6}",
        )


if __name__ == "__main__":
    main()
