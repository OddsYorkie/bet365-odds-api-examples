# Telegram odds alerts

Watches a set of matches and sends you a Telegram message when a bet365 price moves by more than a percentage you choose.

It reads every match in one request per poll through the batch odds endpoint, so watching 10 matches costs the same as watching one. Each price is compared with the last price it alerted on, so a steady drift alerts once each time it crosses the threshold.

## Set up a bot

1. In Telegram, message [@BotFather](https://t.me/BotFather), send `/newbot` and copy the token it gives you.
2. Send your new bot any message, then open `https://api.telegram.org/bot<TOKEN>/getUpdates` and copy `message.chat.id`.

## Run it

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env   # add your OddsYorkie key, bot token and chat id
python alerts.py --dry-run --polls 3     # print alerts instead of sending them
python alerts.py                          # watch up to 10 live matches
python alerts.py MATCH_ID MATCH_ID        # watch the matches you choose
```

`requirements.txt` installs the [oddsyorkie](https://github.com/oddsyorkie/oddsyorkie-python) SDK from GitHub, as it is not on PyPI yet, so you need `git` installed. See [the Python SDK](../README.md#the-python-sdk) to use a local checkout instead.

Each poll sends at most one message per match, with every price that moved:

```
Chelsea v Liverpool
match.result draw: 3.75 -> 4.50 (+20.0%)
goals.match line 2.5 over: 1.53 -> 1.80 (+17.6%)
```

Rows of a list market are told apart by their line, or by their target in markets such as `corners.race`. A suspended price is `null` and is skipped until it comes back.

If a request to OddsYorkie or Telegram fails, it prints a short reason and tries again on the next poll; only a rejected OddsYorkie key stops it. When Telegram asks it to slow down, it waits as long as Telegram says. Telegram errors show the status and Telegram's description, never the bot token.

## Settings

| Setting | Default | Meaning |
| --- | --- | --- |
| `MATCH_IDS` or arguments | up to 10 live matches | Match ids from `GET /matches` |
| `THRESHOLD_PERCENT`, `--threshold` | 10 | Smallest move that alerts |
| `INTERVAL_SECONDS`, `--interval` | 30 | Seconds between polls |
| `MARKETS`, `--markets` | `match.result,match.btts,goals.match` | Market keys to watch |

Prices over REST refresh every 15 seconds, so an interval below that only spends requests. The Free plan allows 1,000 requests a day, which is about 8 hours at one poll every 30 seconds. On Free, prices are also a minute behind. For moves as they happen, the WebSocket add-on pushes each change in about a second.

Not betting advice.
