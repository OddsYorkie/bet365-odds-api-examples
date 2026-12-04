"""Watch some matches and send a Telegram message when a bet365 price moves by more than a set percentage."""

import argparse
import os
import sys
import time

import httpx
from dotenv import load_dotenv
from oddsyorkie import AuthenticationError, OddsYorkie, OddsYorkieError, RateLimitError

TELEGRAM_API = "https://api.telegram.org"
TELEGRAM_ATTEMPTS = 3


class TelegramError(Exception):
    """Telegram refused or could not be reached. The message never holds the bot token."""


def prices(markets):
    """Flatten an odds `markets` object into {(market, row, outcome): decimal price}.

    A row is named by its plain values, such as `line 2.5` or `target 7`, so the
    rows of a list market stay apart. Suspended selections are null and left out.
    """
    flat = {}

    def walk(value, market, row):
        if isinstance(value, list):
            for item in value:
                walk(item, market, row)
        elif isinstance(value, dict):
            if "decimal" in value:
                if value["decimal"]:
                    flat[(market, row[:-1], row[-1])] = value["decimal"]
                return
            labels = tuple(f"{name} {label(field)}" for name, field in value.items() if is_label(field))
            for name, field in value.items():
                if isinstance(field, (dict, list)) and not is_label(field):
                    walk(field, market, row + labels + (name,))

    for market, value in markets.items():
        walk(value, market, ())
    return flat


def is_label(field):
    if isinstance(field, bool):
        return False
    return isinstance(field, (str, int, float)) or (isinstance(field, list) and all(isinstance(item, str) for item in field))


def label(field):
    return ", ".join(field) if isinstance(field, list) else str(field)


def describe(key):
    market, row, outcome = key
    return " ".join((market, *row, outcome))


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
    """Send one message, waiting out Telegram's 429s. Errors name the status and Telegram's description only."""
    for _ in range(TELEGRAM_ATTEMPTS):
        try:
            response = httpx.post(f"{TELEGRAM_API}/bot{token}/sendMessage", json={"chat_id": chat_id, "text": text}, timeout=10)
        except httpx.HTTPError as error:
            raise TelegramError(f"could not reach Telegram ({type(error).__name__})") from None
        try:
            body = response.json()
        except ValueError:
            body = {}
        if response.status_code == 429:
            time.sleep((body.get("parameters") or {}).get("retry_after", 5))
            continue
        if response.is_error:
            raise TelegramError(f"{response.status_code} {body.get('description', 'no description')}")
        return
    raise TelegramError(f"429 still rate limited after {TELEGRAM_ATTEMPTS} attempts")


def send_or_report(token, chat_id, text):
    try:
        send_telegram(token, chat_id, text)
    except TelegramError as error:
        print(f"Telegram: {error}")
        return False
    return True


def pick_live_matches(client, count):
    page = client.matches.list(status="live", has_odds=True, limit=count)
    return {match["id"]: f"{match['home']['name']} v {match['away']['name']}" for match in page.data}


def watched_matches(client, match_ids):
    if not match_ids:
        return pick_live_matches(client, 10)
    names = {}
    for match_id in match_ids:
        match = client.matches.get(match_id).data
        names[match_id] = f"{match['home']['name']} v {match['away']['name']}"
    return names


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
    try:
        names = watched_matches(client, match_ids)
    except OddsYorkieError as error:
        sys.exit(f"OddsYorkie: {error}")
    if not names:
        print("No live matches with prices right now.")
        return

    plural = "match" if len(names) == 1 else "matches"
    print(f"Watching {len(names)} {plural} for moves of {args.threshold}% or more. Ctrl+C to stop.")
    baselines = {}
    polls = 0
    while args.polls is None or polls < args.polls:
        polls += 1
        wait = args.interval
        try:
            odds = client.odds.batch(list(names), markets=args.markets, fields="markets")
        except AuthenticationError as error:
            sys.exit(f"OddsYorkie: {error}")
        except RateLimitError as error:
            print(f"OddsYorkie: {error}")
            wait = error.retry_after or args.interval
            odds = None
        except OddsYorkieError as error:
            print(f"OddsYorkie: {error}")
            odds = None

        for entry in odds.data if odds else []:
            if entry["data"] is None:
                continue
            latest = prices(entry["data"].get("markets") or {})
            baseline = baselines.setdefault(entry["match"], dict(latest))
            moved = moves(baseline, latest, args.threshold)
            if moved:
                lines = [f"{describe(key)}: {before:.2f} -> {price:.2f} ({change:+.1f}%)" for key, before, price, change in moved]
                text = "\n".join([names[entry["match"]], *lines])
                if args.dry_run:
                    print(text)
                    sent = True
                else:
                    sent = send_or_report(token, chat_id, text)
                if sent:
                    for key, _, price, _ in moved:
                        baseline[key] = price
            for key, price in latest.items():
                baseline.setdefault(key, price)

        if args.polls is None or polls < args.polls:
            time.sleep(wait)


if __name__ == "__main__":
    main()
