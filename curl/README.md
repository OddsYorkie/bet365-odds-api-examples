# curl

Copy-paste calls to the OddsYorkie API. Every call works on a free OddsYorkie key. The RapidAPI section needs a RapidAPI key instead, and the last section shows the `403` a free key gets for paid topics.

Load your key first:

```bash
cp .env.example .env   # then put your key in .env
set -a; source .env; set +a
```

`jq` is optional, but makes the answers easier to read. Times are UTC.

## Is the feed healthy?

```bash
curl -s "https://oddsyorkie.com/api/v2/status" \
  -H "Authorization: Bearer $ODDSYORKIE_API_KEY" | jq
```

## Live matches

```bash
curl -s "https://oddsyorkie.com/api/v2/matches?status=live&has_odds=1&limit=10" \
  -H "Authorization: Bearer $ODDSYORKIE_API_KEY" | jq '.data[] | {id, home: .home.name, away: .away.name}'
```

Keep a match id for the calls below. This takes a live match, or the next priced one when nothing is live:

```bash
MATCH_ID=$(curl -s "https://oddsyorkie.com/api/v2/matches?status=live&has_odds=1&limit=1" \
  -H "Authorization: Bearer $ODDSYORKIE_API_KEY" | jq -r '.data[0].id // empty')
if [ -z "$MATCH_ID" ]; then
  MATCH_ID=$(curl -s "https://oddsyorkie.com/api/v2/matches?status=scheduled&has_odds=1&limit=1" \
    -H "Authorization: Bearer $ODDSYORKIE_API_KEY" | jq -r '.data[0].id // empty')
fi
echo "${MATCH_ID:-No priced matches right now}"
```

This one needs `jq`. Before kick-off there are usually no stats held yet, so the stats call below answers with `data` set to `null`.

## One day's fixtures in your time zone

```bash
curl -s "https://oddsyorkie.com/api/v2/matches?status=scheduled&date=2026-12-05&tz=Europe/London" \
  -H "Authorization: Bearer $ODDSYORKIE_API_KEY" | jq '.data[] | [.kickoff_at, .home.name, .away.name] | @tsv' -r
```

Lists come back 100 at a time. When `meta.has_more` is true, send `meta.next_cursor` back as `cursor` with the same filters.

## Odds for one match

```bash
curl -s "https://oddsyorkie.com/api/v2/matches/$MATCH_ID/odds?markets=match.result,goals.match" \
  -H "Authorization: Bearer $ODDSYORKIE_API_KEY" | jq '.data.markets'
```

`meta.revision` rises each time the prices change, and `meta.sources[0].captured_at` says when bet365 showed them.

## Odds for up to 50 matches in one request

```bash
curl -s "https://oddsyorkie.com/api/v2/odds?matches=$MATCH_ID&markets=match.result&fields=markets" \
  -H "Authorization: Bearer $ODDSYORKIE_API_KEY" | jq '.data[] | {match, result: .data.markets["match.result"]}'
```

Separate the ids with commas.

## Live stats, weather and bet slip selections

```bash
curl -s "https://oddsyorkie.com/api/v2/matches/$MATCH_ID/stats" \
  -H "Authorization: Bearer $ODDSYORKIE_API_KEY" | jq '.data.stats.corners'

curl -s "https://oddsyorkie.com/api/v2/matches/$MATCH_ID/weather" \
  -H "Authorization: Bearer $ODDSYORKIE_API_KEY" | jq '.data, .meta.availability'

curl -s "https://oddsyorkie.com/api/v2/matches/$MATCH_ID/selections" \
  -H "Authorization: Bearer $ODDSYORKIE_API_KEY" | jq '.data.selections[:3]'
```

A topic with nothing held answers `200` with `data` set to `null` and the reason in `meta.availability`.

## What changed

```bash
curl -s "https://oddsyorkie.com/api/v2/changes?cursor=" \
  -H "Authorization: Bearer $ODDSYORKIE_API_KEY" | jq '.meta.cursor'

curl -s "https://oddsyorkie.com/api/v2/changes?cursor=0&topic=odds&limit=5" \
  -H "Authorization: Bearer $ODDSYORKIE_API_KEY" | jq '.data'
```

An empty `cursor` starts from now and gives you a cursor to resume from. `0` starts from the oldest change kept, 6 hours back.

## Competitions, teams and markets

```bash
curl -s "https://oddsyorkie.com/api/v2/competitions?q=premier&cc=gb" \
  -H "Authorization: Bearer $ODDSYORKIE_API_KEY" | jq '.data[] | {id, name, tier}'

curl -s "https://oddsyorkie.com/api/v2/teams?q=arsenal&limit=5" \
  -H "Authorization: Bearer $ODDSYORKIE_API_KEY" | jq '.data[] | {id, name, age_group}'

curl -s "https://oddsyorkie.com/api/v2/markets" \
  -H "Authorization: Bearer $ODDSYORKIE_API_KEY" | jq '.data[] | {key, shape}'
```

## Find a match by its bet365 fixture id

```bash
curl -s "https://oddsyorkie.com/api/v2/refs?source=bet365&type=fixture&id=205556180" \
  -H "Authorization: Bearer $ODDSYORKIE_API_KEY" | jq '.data'
```

## Through RapidAPI

Put your RapidAPI key in `RAPIDAPI_KEY` in `.env`. It is a different key from the one oddsyorkie.com gives you.

```bash
curl -s "https://oddsyorkie.p.rapidapi.com/api/v2/matches?status=live&limit=5" \
  -H "X-RapidAPI-Key: $RAPIDAPI_KEY" \
  -H "X-RapidAPI-Host: oddsyorkie.p.rapidapi.com" | jq '.data[] | .home.name + " v " + .away.name'
```

## Errors

Every error has the same shape. Branch on `code`.

```bash
curl -s "https://oddsyorkie.com/api/v2/matches?limit=0" \
  -H "Authorization: Bearer $ODDSYORKIE_API_KEY" | jq
```

```json
{
  "error": {
    "status": 400,
    "code": "bad_request",
    "message": "The request was invalid.",
    "fields": { "limit": ["The limit field must be at least 1."] }
  }
}
```

## Paid plans

These answer `403` with the code `not_entitled` on the Free plan, and the message names the plan that includes them. See [the plans](https://oddsyorkie.com/#pricing).

```bash
curl -s "https://oddsyorkie.com/api/v2/matches/$MATCH_ID/tracker" \
  -H "Authorization: Bearer $ODDSYORKIE_API_KEY" | jq '.error.message'
# "Your plan does not include the live tracker. The Full depth plan or higher does."

curl -s "https://oddsyorkie.com/api/v2/matches/$MATCH_ID/odds?markets=corners.race" \
  -H "Authorization: Bearer $ODDSYORKIE_API_KEY" | jq '.error.message'
# "Your plan does not include corners.race. The Full depth plan or higher does."
```
