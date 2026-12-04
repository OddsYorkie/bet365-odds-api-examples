# Python quickstart

Lists the matches that are live now and prints each one's score, minute and full-time result prices from bet365.

It makes two requests: one for the live matches and one for their odds, using the batch endpoint.

## Run it

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env   # then put your key in .env
python main.py
```

`requirements.txt` installs the [oddsyorkie](https://github.com/oddsyorkie/oddsyorkie-python) SDK from GitHub, as it is not on PyPI yet, so you need `git` installed. See [the Python SDK](../README.md#the-python-sdk) to use a local checkout instead.

```
Match                                            Score  Min   Home   Draw   Away
Estudiantes de Querétaro FC v Metaleros de Zimap   2-1   79   1.08   8.00  29.00
```

A free key works. On the Free plan prices are a minute behind.

## What to change

- `markets="match.result"`: add `match.btts`, `goals.match` or any key from `client.markets()` your plan covers.
- `status="live"`: use `scheduled` with `date="2026-12-05"` and `tz="Europe/London"` for one day's fixtures.
