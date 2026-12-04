const API_BASE = process.env.ODDSYORKIE_BASE_URL ?? 'https://oddsyorkie.com/api/v2';
const API_KEY = process.env.ODDSYORKIE_API_KEY;

if (!API_KEY) {
  console.error('Set ODDSYORKIE_API_KEY. Get a free key at https://oddsyorkie.com');
  process.exit(1);
}

async function oddsYorkie(path, params = {}) {
  const url = new URL(API_BASE + path);
  Object.entries(params).forEach(([name, value]) => url.searchParams.set(name, value));

  const response = await fetch(url, { headers: { Authorization: `Bearer ${API_KEY}`, Accept: 'application/json' } });
  const body = await response.json();

  if (!response.ok) {
    const { code, message } = body.error ?? {};
    const retry = response.headers.get('Retry-After');
    throw new Error(`${response.status} ${code}: ${message}${retry ? ` Retry in ${retry}s.` : ''}`);
  }
  return body;
}

const decimal = (selection) => (selection ? selection.decimal.toFixed(2) : '-');

const live = await oddsYorkie('/matches', { status: 'live', has_odds: 1, limit: 20 });
if (live.data.length === 0) {
  console.log('No live matches with prices right now. Try again later.');
  process.exit(0);
}

const names = Object.fromEntries(live.data.map((match) => [match.id, `${match.home.name} v ${match.away.name}`]));
const odds = await oddsYorkie('/odds', {
  matches: Object.keys(names).join(','),
  markets: 'match.result',
  fields: 'state,markets',
});

console.log(`${'Match'.padEnd(48)} ${'Score'.padStart(5)} ${'Min'.padStart(4)} ${'Home'.padStart(6)} ${'Draw'.padStart(6)} ${'Away'.padStart(6)}`);
for (const entry of odds.data) {
  if (!entry.data) {
    continue;
  }
  const state = entry.data.state ?? {};
  const score = state.score ? `${state.score.home}-${state.score.away}` : '-';
  const prices = entry.data.markets['match.result'] ?? {};
  console.log(
    names[entry.match].slice(0, 48).padEnd(48),
    score.padStart(5),
    String(state.minute ?? '-').padStart(4),
    decimal(prices.home).padStart(6),
    decimal(prices.draw).padStart(6),
    decimal(prices.away).padStart(6),
  );
}
