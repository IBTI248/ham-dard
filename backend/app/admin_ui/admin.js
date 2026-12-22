// Ham-Dard admin panel. Reads the counts-only admin API with an admin token.
// No libraries: charts are drawn as SVG. Text is always set with textContent (never innerHTML).
'use strict';

const TOKEN_KEY = 'hamdard-admin-token';
const API = (path) => new URL('/api/v1' + path, location.origin).toString();

const EMOTIONS = {
  happy: { label: 'Happy', color: '#8CC7A6' },
  okay: { label: 'Okay', color: '#91C5F5' },
  sad: { label: 'Sad', color: '#668DB8' },
  anxious: { label: 'Anxious', color: '#C9C27A' },
  angry: { label: 'Angry', color: '#D98F86' },
  stressed: { label: 'Stressed', color: '#D9B37E' },
  lonely: { label: 'Lonely', color: '#A699D1' },
  hopeless: { label: 'Hopeless', color: '#7D8796' },
};
const TRIGGERS = {
  keyword: 'Danger phrase',
  classifier: 'AI model',
  'keyword+classifier': 'Phrase + AI model',
};
const SOURCES = { journal: 'Mood journal', chat: 'After a chat', game: 'Calming games' };

const $ = (id) => document.getElementById(id);
let days = 30;

// ---------- small DOM helpers ----------
function el(tag, props = {}, children = []) {
  const node = document.createElement(tag);
  for (const [k, v] of Object.entries(props)) {
    if (k === 'class') node.className = v;
    else if (k === 'text') node.textContent = v;
    else if (k === 'style') node.style.cssText = v;
    else node.setAttribute(k, v);
  }
  for (const c of children) node.append(c);
  return node;
}
function svg(tag, attrs = {}) {
  const node = document.createElementNS('http://www.w3.org/2000/svg', tag);
  for (const [k, v] of Object.entries(attrs)) node.setAttribute(k, v);
  return node;
}
const fmt = (n) => (n ?? 0).toLocaleString('en-US');
const shortDate = (iso) => new Date(iso + 'T00:00:00').toLocaleDateString('en-GB', { day: 'numeric', month: 'short' });

// ---------- auth ----------
const getToken = () => sessionStorage.getItem(TOKEN_KEY);

async function api(path, { method = 'GET', body } = {}) {
  const res = await fetch(API(path), {
    method,
    headers: {
      Authorization: 'Bearer ' + getToken(),
      'ngrok-skip-browser-warning': '1',
      ...(body ? { 'Content-Type': 'application/json' } : {}),
    },
    body: body ? JSON.stringify(body) : undefined,
    cache: 'no-store',
  });
  if (res.status === 401 || res.status === 403) {
    const body = await res.json().catch(() => ({}));
    const err = new Error(res.status === 403 ? 'This token is not an admin token.' : (body.detail === 'Token expired' ? 'Your token has expired. Create a new one.' : 'This token is not valid.'));
    err.auth = true;
    throw err;
  }
  if (!res.ok) throw new Error('The server returned an error (' + res.status + ').');
  return res.status === 204 ? null : res.json();
}

function showLogin(message) {
  sessionStorage.removeItem(TOKEN_KEY);
  $('app').hidden = true;
  $('login').hidden = false;
  $('login-error').hidden = !message;
  $('login-error').textContent = message || '';
  $('token').focus();
}

$('login-form').addEventListener('submit', async (e) => {
  e.preventDefault();
  const token = $('token').value.trim().replace(/^Bearer\s+/i, '');
  if (!token) return;
  sessionStorage.setItem(TOKEN_KEY, token);
  $('token').value = '';
  await load();
});

$('logout').addEventListener('click', () => showLogin());
$('refresh').addEventListener('click', () => load());
document.querySelectorAll('.segmented button[data-days]').forEach((b) =>
  b.addEventListener('click', () => {
    days = Number(b.dataset.days);
    document.querySelectorAll('.segmented button[data-days]').forEach((x) => x.classList.toggle('active', x === b));
    load();
  }),
);

// ---------- rendering ----------
function stat(label, value, note, kind = '') {
  return el('div', { class: 'card stat ' + kind }, [
    el('div', { class: 'label', text: label }),
    el('div', { class: 'value', text: value }),
    ...(note ? [el('div', { class: 'note', text: note })] : []),
  ]);
}

function bars(container, rows) {
  container.replaceChildren();
  const total = rows.reduce((s, r) => s + r.value, 0);
  if (!total) {
    container.append(el('p', { class: 'empty', text: 'Nothing recorded in this period yet.' }));
    return;
  }
  const max = Math.max(...rows.map((r) => r.value));
  for (const r of rows) {
    const pct = Math.round((r.value / total) * 100);
    container.append(
      el('div', { class: 'bar-row', title: `${r.label}: ${fmt(r.value)} (${pct}%)` }, [
        el('span', { text: r.label }),
        el('div', { class: 'bar-track' }, [
          el('div', { class: 'bar-fill', style: `width:${(r.value / max) * 100}%;--c:${r.color || 'var(--primary)'}` }),
        ]),
        el('span', { class: 'bar-num', text: fmt(r.value) }),
      ]),
    );
  }
}

// Grouped (side by side) or stacked daily bar chart.
function dailyChart(container, daily, series, { stacked = false } = {}) {
  container.replaceChildren();
  const W = Math.max(container.clientWidth, 280);
  const H = container.clientHeight || 200;
  const pad = { l: 30, r: 6, t: 8, b: 22 };
  const iw = W - pad.l - pad.r;
  const ih = H - pad.t - pad.b;
  const n = daily.length;
  const values = daily.map((d) => series.map((s) => s.get(d)));
  const max = Math.max(1, ...values.map((v) => (stacked ? v.reduce((a, b) => a + b, 0) : Math.max(...v))));
  // Whole-number gridlines: at most 4 steps, each a whole number.
  const step = Math.max(1, Math.ceil(max / 4));
  const niceMax = Math.ceil(max / step) * step;
  const root = svg('svg', { viewBox: `0 0 ${W} ${H}`, role: 'img' });

  for (let v = 0; v <= niceMax; v += step) {
    const y = pad.t + ih - (v / niceMax) * ih;
    root.append(svg('line', { x1: pad.l, x2: W - pad.r, y1: y, y2: y, class: 'grid-line' }));
    const t = svg('text', { x: pad.l - 6, y: y + 4, 'text-anchor': 'end', class: 'axis' });
    t.textContent = v;
    root.append(t);
  }

  const slot = iw / n;
  const groupW = Math.min(slot * 0.72, 28);
  const barW = stacked ? groupW : groupW / series.length;
  const labelEvery = Math.ceil(n / Math.max(2, Math.floor(iw / 56)));

  daily.forEach((d, i) => {
    const x0 = pad.l + i * slot + (slot - groupW) / 2;
    let yAcc = pad.t + ih;
    series.forEach((s, j) => {
      const v = values[i][j];
      if (!v) return;
      const h = (v / niceMax) * ih;
      const x = stacked ? x0 : x0 + j * barW;
      const y = stacked ? yAcc - h : pad.t + ih - h;
      if (stacked) yAcc -= h;
      const rect = svg('rect', { x, y, width: Math.max(barW - 1, 1.5), height: h, rx: Math.min(3, barW / 3), fill: s.color });
      const tip = svg('title');
      tip.textContent = `${shortDate(d.date)} · ${s.label}: ${v}`;
      rect.append(tip);
      root.append(rect);
    });
    if ((n - 1 - i) % labelEvery === 0) { // count back from today so the last label is today
      const t = svg('text', { x: pad.l + i * slot + slot / 2, y: H - 6, 'text-anchor': 'middle', class: 'axis' });
      t.textContent = shortDate(d.date);
      root.append(t);
    }
  });
  container.append(root);
}

function duration(sec) {
  const d = Math.floor(sec / 86400), h = Math.floor((sec % 86400) / 3600), m = Math.floor((sec % 3600) / 60);
  return d ? `${d} d ${h} h` : h ? `${h} h ${m} min` : `${m} min`;
}

function readyText(ready, name) {
  const span = el('span');
  span.append(el('span', { class: 'dot ' + (ready ? 'ok' : 'bad') }), document.createTextNode(name));
  return span;
}

let last = null;

function render(stats, system) {
  last = { stats, system };
  const period = `last ${stats.period_days} days`;

  $('overview').replaceChildren(
    stat('Total users', fmt(stats.total_users), 'all time', 'accent'),
    stat('Active today', fmt(stats.active_users_24h), 'last 24 hours'),
    stat('Active this week', fmt(stats.active_users_7d), 'last 7 days'),
    stat('Chat sessions', fmt(stats.chat_sessions), period),
    stat('Messages answered', fmt(stats.ai.replies), period),
    stat('Mood check-ins', fmt(stats.mood_entries), period),
  );

  $('crisis-stats').replaceChildren(
    stat('Crisis alerts', fmt(stats.crisis_events), period, 'danger'),
    stat('Helplines shown', fmt(stats.helplines_shown), period),
    stat('Gentle check-ins', fmt(stats.check_ins), 'worrying, not a crisis'),
  );
  dailyChart($('crisis-chart'), stats.daily, [
    { label: 'Crisis alerts', color: '#E8A3A3', get: (d) => d.crisis },
    { label: 'Gentle check-ins', color: '#668DB8', get: (d) => d.check_ins },
  ]);
  bars($('trigger-bars'), Object.keys(TRIGGERS).map((k) => ({
    label: TRIGGERS[k], value: stats.crisis_events_by_trigger[k] || 0, color: '#E8A3A3',
  })));

  const emotionKeys = Object.keys(EMOTIONS);
  bars($('mood-bars'), emotionKeys
    .map((k) => ({ label: EMOTIONS[k].label, value: stats.mood_distribution[k] || 0, color: EMOTIONS[k].color }))
    .sort((a, b) => b.value - a.value));
  bars($('source-bars'), Object.keys(SOURCES).map((k) => ({
    label: SOURCES[k], value: stats.mood_by_source[k] || 0, color: '#91C5F5',
  })));
  $('mood-legend').replaceChildren(...emotionKeys.map((k) =>
    el('span', {}, [el('i', { class: 'sw', style: `--c:${EMOTIONS[k].color}` }), document.createTextNode(EMOTIONS[k].label)])));
  dailyChart($('mood-chart'), stats.daily,
    emotionKeys.map((k) => ({ label: EMOTIONS[k].label, color: EMOTIONS[k].color, get: (d) => d.moods[k] || 0 })),
    { stacked: true });

  const ai = stats.ai;
  $('ai-stats').replaceChildren(
    stat('Average reply time', ai.avg_reply_seconds == null ? '–' : ai.avg_reply_seconds + ' s', period, 'accent'),
    stat('Slow replies', fmt(ai.slow), `over ${ai.slow_after_seconds} s`),
    stat('Offline replies', fmt(ai.offline), 'AI unavailable, fixed reply sent', ai.offline ? 'danger' : ''),
  );
  bars($('ai-bars'), [
    { label: 'Main AI', value: ai.main, color: '#8CC7A6' },
    { label: 'Backup AI', value: ai.backup, color: '#D9B37E' },
    { label: 'Offline reply', value: ai.offline, color: '#E8A3A3' },
  ]);

  const rows = [
    ['Database', system.db_backend === 'mongo' ? 'MongoDB Atlas' : system.db_backend],
    ['Emotion model', system.emotion_classifier],
    ['Help-note search', system.rag_backend],
    ['Main AI', readyText(system.llm_ready, system.llm_provider + (system.llm_model ? ' · ' + system.llm_model : ''))],
    ['Backup AI', readyText(system.llm_fallback_ready, system.llm_fallback_ready ? system.llm_fallback_provider : 'not set up')],
    ['Crisis phrases loaded', fmt(system.crisis_keywords)],
    ['Server running for', duration(system.uptime_seconds)],
  ];
  $('system').replaceChildren(...rows.flatMap(([k, v]) => [el('dt', { text: k }), el('dd', {}, [v])]));

  $('updated').textContent = 'Updated ' + new Date().toLocaleTimeString('en-GB', { hour: '2-digit', minute: '2-digit' });
}

// ---------- feedback inbox ----------
const KINDS = { bug: 'Problem', suggestion: 'Suggestion', other: 'Other' };
const PAGE = 20;
let feedback = [];
let feedbackFilter = 'open';
let feedbackShown = PAGE;

const FILTERS = {
  open: (f) => f.status !== 'done',
  urgent: (f) => f.urgent,
  bug: (f) => f.kind === 'bug',
  suggestion: (f) => f.kind === 'suggestion',
  done: (f) => f.status === 'done',
  all: () => true,
};

function when(iso) {
  return new Date(iso).toLocaleString('en-GB', { day: 'numeric', month: 'short', hour: '2-digit', minute: '2-digit' });
}

async function setFeedbackStatus(item, status) {
  try {
    await api(`/admin/feedback/${encodeURIComponent(item.id)}`, { method: 'PATCH', body: { status } });
    item.status = status;
    renderFeedback();
    refreshBadge();
  } catch (err) {
    if (err.auth) return showLogin(err.message);
    alert('Could not update: ' + err.message);
  }
}

async function deleteFeedback(item) {
  if (!confirm('Delete this feedback for good? This cannot be undone.')) return;
  try {
    await api(`/admin/feedback/${encodeURIComponent(item.id)}`, { method: 'DELETE' });
    feedback = feedback.filter((f) => f !== item);
    renderFeedback();
    refreshBadge();
  } catch (err) {
    if (err.auth) return showLogin(err.message);
    alert('Could not delete: ' + err.message);
  }
}

function feedbackCard(f) {
  const tags = [el('span', { class: 'tag ' + f.kind, text: KINDS[f.kind] || f.kind })];
  if (f.urgent) tags.unshift(el('span', { class: 'tag urgent', text: 'Urgent' }));
  if (f.status === 'new') tags.push(el('span', { class: 'tag new', text: 'New' }));
  if (f.rating) tags.push(el('span', { class: 'stars', title: f.rating + ' of 5', text: '★'.repeat(f.rating) + '☆'.repeat(5 - f.rating) }));
  const meta = [when(f.created_at), f.platform, f.app_version && 'v' + f.app_version].filter(Boolean).join(' · ');

  const button = (text, cls, onClick) => {
    const b = el('button', { type: 'button', class: 'btn ' + cls, text });
    b.addEventListener('click', onClick);
    return b;
  };
  const actions = [];
  if (f.status === 'new') actions.push(button('Mark as read', 'ghost', () => setFeedbackStatus(f, 'read')));
  actions.push(f.status === 'done'
    ? button('Reopen', 'ghost', () => setFeedbackStatus(f, 'read'))
    : button('Mark as done', 'ghost', () => setFeedbackStatus(f, 'done')));
  actions.push(button('Delete', 'danger', () => deleteFeedback(f)));

  return el('article', { class: `card fb ${f.urgent ? 'urgent' : ''} ${f.status}` }, [
    el('div', { class: 'fb-top' }, [...tags, el('span', { text: meta })]),
    el('p', { class: 'fb-msg', text: f.message }),
    ...(f.urgent ? [el('p', { class: 'fb-help', text: 'This read like someone in danger. The app showed them the helplines when they sent it.' })] : []),
    el('div', { class: 'fb-actions' }, actions),
  ]);
}

function renderFeedback() {
  const list = $('feedback-list');
  // Unhandled urgent messages always come first; the rest stay newest first.
  const pinned = (f) => (f.urgent && f.status !== 'done' ? 0 : 1);
  const rows = feedback.filter(FILTERS[feedbackFilter]).sort((a, b) => pinned(a) - pinned(b));
  list.replaceChildren();
  if (!rows.length) {
    list.append(el('p', { class: 'card empty', text: feedbackFilter === 'open' ? 'No feedback waiting. 🎉' : 'No feedback here.' }));
    return;
  }
  rows.slice(0, feedbackShown).forEach((f) => list.append(feedbackCard(f)));
  if (rows.length > feedbackShown) {
    const more = el('button', { type: 'button', class: 'btn ghost more', text: `Show more (${rows.length - feedbackShown})` });
    more.addEventListener('click', () => { feedbackShown += PAGE; renderFeedback(); });
    list.append(more);
  }
}

function refreshBadge() {
  const fresh = feedback.filter((f) => f.status === 'new');
  const urgent = fresh.filter((f) => f.urgent).length;
  const badge = $('feedback-badge');
  badge.hidden = !fresh.length;
  badge.className = 'badge' + (urgent ? ' urgent' : '');
  badge.textContent = urgent ? `${fresh.length} new · ${urgent} urgent` : `${fresh.length} new`;
}

document.querySelectorAll('#feedback-filter button').forEach((b) =>
  b.addEventListener('click', () => {
    feedbackFilter = b.dataset.filter;
    feedbackShown = PAGE;
    document.querySelectorAll('#feedback-filter button').forEach((x) => x.classList.toggle('active', x === b));
    renderFeedback();
  }),
);

async function checkHealth() {
  try {
    const res = await fetch('/health', { cache: 'no-store', headers: { 'ngrok-skip-browser-warning': '1' } });
    const ok = res.ok;
    $('status-dot').className = 'dot ' + (ok ? 'ok' : 'bad');
    $('status-text').textContent = ok ? 'Server is running' : 'Server problem';
  } catch {
    $('status-dot').className = 'dot bad';
    $('status-text').textContent = 'Server unreachable';
  }
}

async function load() {
  if (!getToken()) return showLogin();
  $('load-error').hidden = true;
  try {
    const [stats, system, inbox] = await Promise.all([
      api(`/admin/stats?days=${days}`), api('/admin/system'), api('/admin/feedback'),
    ]);
    $('login').hidden = true;
    $('app').hidden = false;
    render(stats, system);
    feedback = inbox.items;
    $('keep-days').textContent = inbox.keep_days;
    renderFeedback();
    refreshBadge();
  } catch (err) {
    if (err.auth) return showLogin(err.message);
    if (!$('app').hidden) {
      $('load-error').textContent = 'Could not load the numbers: ' + (err.message || 'network error');
      $('load-error').hidden = false;
    } else {
      showLogin('Could not reach the server.');
    }
  }
  checkHealth();
}

let resizeTimer;
window.addEventListener('resize', () => {
  clearTimeout(resizeTimer);
  resizeTimer = setTimeout(() => last && render(last.stats, last.system), 150);
});
setInterval(() => { if (!$('app').hidden) load(); }, 60_000);

load();
