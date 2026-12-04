# Notebooks

## live-corners.ipynb

Loads the live matches, their bet365 prices and their match stats into pandas, charts the corners in each match and puts them beside the goals line.

It uses `.to_frame()` from the SDK: odds come back as one row per price, stats as one row per stat with home and away values.

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env   # then put your key in .env
jupyter lab live-corners.ipynb
```

`requirements.txt` installs the [oddsyorkie](https://github.com/oddsyorkie/oddsyorkie-python) SDK from GitHub, as it is not on PyPI yet, so you need `git` installed. See [the Python SDK](../README.md#the-python-sdk) to use a local checkout instead.

A free key works. A run makes one request for the matches, one for all their odds and one per match for stats, so about 12 requests for 10 matches. Run it while games are being played. With no live matches it stops at the first table and says so.
