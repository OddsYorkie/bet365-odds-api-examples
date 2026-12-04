const API_BASE = 'https://oddsyorkie.com/api/v2';
const KEY_PROPERTY = 'ODDSYORKIE_API_KEY';
const SHEET_NAME = 'Live odds';
const MARKETS = ['match.result', 'match.btts'];
const PRICE_CACHE_SECONDS = 15;
const IDS_PER_REQUEST = 25;

function onOpen() {
  SpreadsheetApp.getUi()
    .createMenu('OddsYorkie')
    .addItem('Refresh live odds', 'refreshLiveOdds')
    .addItem('Refresh every 5 minutes', 'startAutoRefresh')
    .addItem('Stop refreshing', 'stopAutoRefresh')
    .addSeparator()
    .addItem('Set API key', 'setApiKey')
    .addToUi();
}

function setApiKey() {
  const ui = SpreadsheetApp.getUi();
  const answer = ui.prompt('OddsYorkie API key', 'Paste your key from oddsyorkie.com', ui.ButtonSet.OK_CANCEL);
  if (answer.getSelectedButton() === ui.Button.OK && answer.getResponseText().trim() !== '') {
    PropertiesService.getScriptProperties().setProperty(KEY_PROPERTY, answer.getResponseText().trim());
    ui.alert('Key saved.');
  }
}

function oddsYorkie(path, params) {
  const key = PropertiesService.getScriptProperties().getProperty(KEY_PROPERTY);
  if (!key) {
    throw new Error('No API key. Use OddsYorkie > Set API key.');
  }

  const query = Object.keys(params || {})
    .filter((name) => params[name] !== undefined && params[name] !== null)
    .map((name) => `${encodeURIComponent(name)}=${encodeURIComponent(params[name])}`)
    .join('&');
  const response = UrlFetchApp.fetch(`${API_BASE}${path}${query ? `?${query}` : ''}`, {
    headers: { Authorization: `Bearer ${key}`, Accept: 'application/json' },
    muteHttpExceptions: true,
  });
  const status = response.getResponseCode();
  const text = response.getContentText();
  let body = null;
  try {
    body = JSON.parse(text);
  } catch (error) {
    body = null;
  }

  if (status >= 400) {
    const error = (body && body.error) || {};
    const message = error.message || (body && body.message) || text.slice(0, 200) || 'request failed';
    throw new Error(`OddsYorkie ${status} ${error.code || ''}: ${message}`);
  }
  if (body === null) {
    throw new Error(`OddsYorkie ${status}: the answer was not JSON: ${text.slice(0, 200)}`);
  }
  return body;
}

function chunks(items, size) {
  const groups = [];
  for (let start = 0; start < items.length; start += size) {
    groups.push(items.slice(start, start + size));
  }
  return groups;
}

function decimalPrice(selection) {
  return selection ? selection.decimal : '';
}

function refreshLiveOdds() {
  const live = oddsYorkie('/matches', { status: 'live', has_odds: 1, limit: 50 });
  const rows = [];

  if (live.data.length > 0) {
    const oddsByMatch = {};
    chunks(live.data.map((match) => match.id), IDS_PER_REQUEST).forEach((ids) => {
      const odds = oddsYorkie('/odds', {
        matches: ids.join(','),
        markets: MARKETS.join(','),
        fields: 'state,markets',
      });
      odds.data.forEach((entry) => {
        oddsByMatch[entry.match] = entry.data;
      });
    });

    live.data.forEach((match) => {
      const data = oddsByMatch[match.id];
      if (!data) {
        return;
      }
      const state = data.state || {};
      const score = state.score || {};
      const markets = data.markets || {};
      const result = markets['match.result'] || {};
      const btts = markets['match.btts'] || {};
      rows.push([
        match.id,
        match.competition.name,
        match.home.name,
        match.away.name,
        score.home === undefined ? '' : `${score.home}-${score.away}`,
        state.minute || '',
        decimalPrice(result.home),
        decimalPrice(result.draw),
        decimalPrice(result.away),
        decimalPrice(btts.yes),
        decimalPrice(btts.no),
      ]);
    });
  }

  const spreadsheet = SpreadsheetApp.getActiveSpreadsheet();
  const sheet = spreadsheet.getSheetByName(SHEET_NAME) || spreadsheet.insertSheet(SHEET_NAME);
  const header = ['Match id', 'Competition', 'Home', 'Away', 'Score', 'Minute', 'Home win', 'Draw', 'Away win', 'BTTS yes', 'BTTS no'];

  sheet.clearContents();
  sheet.getRange(1, 1, 1, header.length).setValues([header]).setFontWeight('bold');
  if (rows.length > 0) {
    sheet.getRange(2, 1, rows.length, header.length).setValues(rows);
  }
  sheet.getRange(rows.length + 3, 1).setValue(`Updated ${new Date().toISOString()}. Prices from bet365 via OddsYorkie.`);
  sheet.setFrozenRows(1);
}

function startAutoRefresh() {
  stopAutoRefresh();
  ScriptApp.newTrigger('refreshLiveOdds').timeBased().everyMinutes(5).create();
}

function stopAutoRefresh() {
  ScriptApp.getProjectTriggers()
    .filter((trigger) => trigger.getHandlerFunction() === 'refreshLiveOdds')
    .forEach((trigger) => ScriptApp.deleteTrigger(trigger));
}

/**
 * The current bet365 decimal price of one selection.
 *
 * @param {string} matchId Match id from the Live odds sheet or GET /matches.
 * @param {string} market Market key, such as "match.result" or "goals.match".
 * @param {string} outcome Outcome, such as "home", "draw", "away", "yes", "over" or "under".
 * @param {number} line Optional line for markets with lines, such as 2.5.
 * @return The decimal price, or an empty cell when it is not offered.
 * @customfunction
 */
function ODDSYORKIE_PRICE(matchId, market, outcome, line) {
  const cache = CacheService.getScriptCache();
  const cacheKey = `odds:${matchId}:${market}`;
  let markets = JSON.parse(cache.get(cacheKey) || 'null');

  if (!markets) {
    const data = oddsYorkie(`/matches/${encodeURIComponent(matchId)}/odds`, { markets: market, fields: 'markets' }).data;
    markets = (data && data.markets) || {};
    cache.put(cacheKey, JSON.stringify(markets), PRICE_CACHE_SECONDS);
  }

  const value = markets[market];
  if (!value) {
    return '';
  }
  const entries = Array.isArray(value) ? value : [value];
  const entry = entries.find((candidate) => line === undefined || line === '' || Number(candidate.line) === Number(line));
  return entry ? decimalPrice(entry[outcome]) : '';
}
