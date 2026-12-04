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

A message looks like this:

```
Estudiantes de Querétaro FC v Metaleros de Zimapan
match.result draw: 8.00 -> 10.00 (+25.0%)
```

## Settings

| Setting | Default | Meaning |
| --- | --- | --- |
| `MATCH_IDS` or arguments | up to 10 live matches | Match ids from `GET /matches` |
| `THRESHOLD_PERCENT`, `--threshold` | 10 | Smallest move that alerts |
| `INTERVAL_SECONDS`, `--interval` | 30 | Seconds between polls |
| `MARKETS`, `--markets` | `match.result,match.btts,goals.match` | Market keys to watch |

Prices over REST refresh every 15 seconds, so an interval below that only spends requests. The Free plan allows 1,000 requests a day, which is about 8 hours at one poll every 30 seconds. On Free, prices are also a minute behind. For moves as they happen, the WebSocket add-on pushes each change in about a second.

Not betting advice.
