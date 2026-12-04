"""Watch some matches and send a Telegram message when a bet365 price moves by more than a set percentage."""

import argparse
import os
import time

import httpx
from dotenv import load_dotenv
from oddsyorkie import OddsYorkie, RateLimitError

TELEGRAM_API = "https://api.telegram.org"


def prices(markets):
    """Flatten an odds `markets` object into {(market, line, outcome): decimal price}."""
    flat = {}
    for market, value in markets.items():
        for entry in value if isinstance(value, list) else [value]:
            line = entry.get("line")
            for outcome, price in entry.items():
                if isinstance(price, dict) and "decimal" in price:
                    flat[(market, line, outcome)] = price["decimal"]
    return flat


def describe(key):
    market, line, outcome = key
    return f"{market} {outcome}" if line is None else f"{market} {line} {outcome}"


def moves(baseline, latest, threshold):
    """The prices that moved at least `threshold` percent away from the baseline."""
    found = []
    for key, price in latest.items():
        before = baseline.get(key)
        if before:
            change = (price - before) / before * 100
            if abs(change) >= threshold:
                found.append((key, before, price, change))
    return found


def send_telegram(token, chat_id, text):
    response = httpx.post(f"{TELEGRAM_API}/bot{token}/sendMessage", json={"chat_id": chat_id, "text": text}, timeout=10)
    response.raise_for_status()


def pick_live_matches(client, count):
    page = client.matches.list(status="live", has_odds=True, limit=count)
    return {match["id"]: f"{match['home']['name']} v {match['away']['name']}" for match in page.data}


def main():
    load_dotenv()
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("match_ids", nargs="*", help="match ids; defaults to MATCH_IDS, else 10 live matches")
    parser.add_argument("--threshold", type=float, default=float(os.environ.get("THRESHOLD_PERCENT", "10")))
    parser.add_argument("--interval", type=float, default=float(os.environ.get("INTERVAL_SECONDS", "30")))
    parser.add_argument("--markets", default=os.environ.get("MARKETS", "match.result,match.btts,goals.match"))
    parser.add_argument("--polls", type=int, default=None, help="stop after this many polls")
    parser.add_argument("--dry-run", action="store_true", help="print alerts instead of sending them")
    args = parser.parse_args()

    token = os.environ.get("TELEGRAM_BOT_TOKEN")
    chat_id = os.environ.get("TELEGRAM_CHAT_ID")
    if not args.dry_run and not (token and chat_id):
        parser.error("set TELEGRAM_BOT_TOKEN and TELEGRAM_CHAT_ID, or pass --dry-run")

    client = OddsYorkie()
    match_ids = args.match_ids or [m for m in os.environ.get("MATCH_IDS", "").split(",") if m]
    names = {match_id: match_id for match_id in match_ids} if match_ids else pick_live_matches(client, 10)
    if not names:
        print("No live matches with prices right now.")
        return
    for match_id in match_ids:
        match = client.matches.get(match_id).data
        names[match_id] = f"{match['home']['name']} v {match['away']['name']}"

    plural = "match" if len(names) == 1 else "matches"
    print(f"Watching {len(names)} {plural} for moves of {args.threshold}% or more. Ctrl+C to stop.")
    baselines = {}
    polls = 0
    while args.polls is None or polls < args.polls:
        polls += 1
        try:
            odds = client.odds.batch(list(names), markets=args.markets, fields="markets")
        except RateLimitError as error:
            time.sleep(error.retry_after or args.interval)
            continue

        for entry in odds.data:
            if entry["data"] is None:
                continue
            latest = prices(entry["data"]["markets"])
            baseline = baselines.setdefault(entry["match"], dict(latest))
            for key, before, price, change in moves(baseline, latest, args.threshold):
                text = f"{names[entry['match']]}\n{describe(key)}: {before:.2f} -> {price:.2f} ({change:+.1f}%)"
                if args.dry_run:
                    print(text)
                else:
                    send_telegram(token, chat_id, text)
                baseline[key] = price
            for key, price in latest.items():
                baseline.setdefault(key, price)

        if args.polls is None or polls < args.polls:
            time.sleep(args.interval)


if __name__ == "__main__":
    main()
