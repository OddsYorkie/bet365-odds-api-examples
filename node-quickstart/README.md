# Node quickstart

The Node version of the [Python quickstart](../python-quickstart): lists the live matches and prints each one's score, minute and full-time result prices. It uses the `fetch` built into Node 18 and later, with no packages to install.

## Run it

```bash
export ODDSYORKIE_API_KEY="your-key"
npm start
```

On Node 20.6 or later you can keep the key in a file instead:

```bash
cp .env.example .env   # then put your key in .env
node --env-file=.env index.mjs
```

```
Match                                            Score  Min   Home   Draw   Away
Estudiantes de Querétaro FC v Metaleros de Zimap   2-1   79   1.08   8.00  29.00
```

## How it reads the API

- Every request sends the key as `Authorization: Bearer <key>`.
- Lists answer with `data`, `meta` and `links`. `meta.next_cursor` pages on.
- Errors answer with an `error` object holding `status`, `code` and `message`. A `429` comes with a `Retry-After` header.
- One `GET /odds` request reads up to 50 matches.

To go through RapidAPI instead, set the base URL to `https://oddsyorkie.p.rapidapi.com/api/v2` and send `X-RapidAPI-Key` and `X-RapidAPI-Host: oddsyorkie.p.rapidapi.com` in place of `Authorization`.
