"""
Interactive charts built with Apache ECharts and embedded into Streamlit as small HTML components.

Why not plain Streamlit widgets? Two features the site needs are not possible with them:
  * a slider that updates the chart *while* it is dragged (st.slider only reruns on release), and
  * hovering one chart and seeing the values for the same year in all neighbouring charts.
Both run entirely in the visitor's browser here, so they are instant and need no server round trip.

Each function returns an HTML string; app.py renders it with st.components.v1.html(...).
"""
import json

import pandas as pd

ECHARTS_CDN = "https://cdn.jsdelivr.net/npm/echarts@5.5.1/dist/echarts.min.js"

BLUE = "#2850A0"
ORANGE = "#C85A3C"
GREEN = "#2E8B57"
PURPLE = "#6A4FB3"
TEXT = "#1F2633"
MUTED = "#6B7280"

# US states as a tile grid (one square per state, roughly in their real position). Column, row.
TILES = {
    "AK": (0, 0), "ME": (11, 0),
    "VT": (10, 1), "NH": (11, 1),
    "WA": (1, 2), "ID": (2, 2), "MT": (3, 2), "ND": (4, 2), "MN": (5, 2), "IL": (6, 2), "WI": (7, 2),
    "MI": (8, 2), "NY": (9, 2), "RI": (10, 2), "MA": (11, 2),
    "OR": (1, 3), "NV": (2, 3), "WY": (3, 3), "SD": (4, 3), "IA": (5, 3), "IN": (6, 3), "OH": (7, 3),
    "PA": (8, 3), "NJ": (9, 3), "CT": (10, 3),
    "CA": (1, 4), "UT": (2, 4), "CO": (3, 4), "NE": (4, 4), "MO": (5, 4), "KY": (6, 4), "WV": (7, 4),
    "VA": (8, 4), "MD": (9, 4), "DE": (10, 4),
    "AZ": (2, 5), "NM": (3, 5), "KS": (4, 5), "AR": (5, 5), "TN": (6, 5), "NC": (7, 5), "SC": (8, 5),
    "DC": (9, 5),
    "OK": (4, 6), "LA": (5, 6), "MS": (6, 6), "AL": (7, 6), "GA": (8, 6),
    "HI": (1, 7), "TX": (4, 7), "FL": (9, 7),
}

STATE_NAMES = {
    "AL": "Alabama", "AK": "Alaska", "AZ": "Arizona", "AR": "Arkansas", "CA": "California", "CO": "Colorado",
    "CT": "Connecticut", "DE": "Delaware", "DC": "District of Columbia", "FL": "Florida", "GA": "Georgia",
    "HI": "Hawaii", "ID": "Idaho", "IL": "Illinois", "IN": "Indiana", "IA": "Iowa", "KS": "Kansas",
    "KY": "Kentucky", "LA": "Louisiana", "ME": "Maine", "MD": "Maryland", "MA": "Massachusetts",
    "MI": "Michigan", "MN": "Minnesota", "MS": "Mississippi", "MO": "Missouri", "MT": "Montana",
    "NE": "Nebraska", "NV": "Nevada", "NH": "New Hampshire", "NJ": "New Jersey", "NM": "New Mexico",
    "NY": "New York", "NC": "North Carolina", "ND": "North Dakota", "OH": "Ohio", "OK": "Oklahoma",
    "OR": "Oregon", "PA": "Pennsylvania", "RI": "Rhode Island", "SC": "South Carolina", "SD": "South Dakota",
    "TN": "Tennessee", "TX": "Texas", "UT": "Utah", "VT": "Vermont", "VA": "Virginia", "WA": "Washington",
    "WV": "West Virginia", "WI": "Wisconsin", "WY": "Wyoming",
}

_BASE_CSS = f"""
  * {{ box-sizing: border-box; }}
  body {{ margin: 0; font-family: "Source Sans 3", "Source Sans Pro", -apple-system, "Segoe UI", Roboto,
         Helvetica, Arial, sans-serif; color: {TEXT}; background: transparent; }}
  .controls {{ display: flex; flex-wrap: wrap; align-items: center; gap: 10px 16px; margin: 2px 0 6px; }}
  .year {{ font-size: 30px; font-weight: 700; color: {BLUE}; min-width: 70px; font-variant-numeric: tabular-nums; }}
  input[type=range] {{ flex: 1 1 220px; accent-color: {BLUE}; height: 28px; cursor: pointer; }}
  button {{ font: inherit; font-size: 14px; border: 1px solid {BLUE}; color: {BLUE}; background: #fff;
           border-radius: 8px; padding: 5px 12px; cursor: pointer; }}
  button.on, button.primary {{ background: {BLUE}; color: #fff; }}
  .seg {{ display: inline-flex; background: #F3F5F9; border-radius: 10px; padding: 3px; gap: 3px; }}
  .seg button {{ border: none; background: transparent; color: {TEXT}; }}
  .seg button.on {{ background: #fff; color: {TEXT}; font-weight: 600; box-shadow: 0 1px 3px rgba(0,0,0,.12); }}
  .hint {{ font-size: 13px; color: {MUTED}; }}
  .chart {{ width: 100%; }}
  .kpis {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(170px, 1fr)); gap: 10px; margin-top: 8px; }}
  .kpi {{ border-radius: 10px; padding: 8px 12px; border: 1px solid; }}
  .kpi .l {{ font-size: 13px; }}
  .kpi .v {{ font-family: ui-monospace, Consolas, monospace; font-size: 22px; font-weight: 700; }}
  .kpi.b {{ background: #EEF2FA; border-color: #C9D5EE; color: {BLUE}; }}
  .kpi.g {{ background: #ECF7F1; border-color: #BFE3CF; color: {GREEN}; }}
  .kpi.o {{ background: #FBEFEA; border-color: #F0CDBF; color: {ORANGE}; }}
  .sentence {{ font-size: 16px; margin: 10px 2px 0; line-height: 1.45; }}
"""


def _page(body: str, script: str) -> str:
    return f"""<!doctype html><html><head><meta charset="utf-8">
<script src="{ECHARTS_CDN}"></script><style>{_BASE_CSS}</style></head>
<body>{body}
<script>
if (typeof echarts === 'undefined') {{
  document.body.innerHTML = '<p class="hint">The interactive chart could not load (no internet connection to the chart library).</p>';
}} else {{
{script}
}}
</script></body></html>"""


# ---------------------------------------------------------------------------------------------------
def deregulation_map(dereg: pd.DataFrame) -> str:
    """Tile map of the US: restrictions lifted per state, with a live year slider and a timeline."""
    years = sorted(int(y) for y in dereg["year"].unique())
    by_state = {s: {int(y): float(v) for y, v in zip(g["year"], g["dereg_index"])}
                for s, g in dereg.dropna(subset=["state"]).groupby("state")}
    avg = dereg.groupby("year")["dereg_index"].mean().round(2).tolist()
    n_open = dereg.assign(o=dereg["dereg_index"] > 0).groupby("year")["o"].sum().astype(int).tolist()
    data = dict(years=years, states=by_state, tiles=TILES, names=STATE_NAMES, avg=avg, nOpen=n_open)

    body = """
<div class="controls">
  <span class="year" id="yl"></span>
  <input type="range" id="yr" aria-label="Year">
  <button id="play" class="primary">&#9654; Play</button>
</div>
<div class="hint" id="hint">Drag the slider, or hover over (tap) a state to compare it with the US average.</div>
<div id="c" class="chart" style="height:430px"></div>"""

    script = f"""
const D = {json.dumps(data)};
const COLORS = ['#E4E9F2', '#B9C8E6', '#7F9BD0', '#4A6EB5', '#1E3F8A'];
const el = document.getElementById('c');
const chart = echarts.init(el, null, {{renderer: 'svg'}});
const slider = document.getElementById('yr');
slider.min = D.years[0]; slider.max = D.years[D.years.length - 1]; slider.step = 1; slider.value = D.years[0];
let year = D.years[0], pinned = null, timer = null;

function val(s, y) {{ const v = (D.states[s] || {{}})[y]; return v === undefined ? null : v; }}
function heat(y) {{
  return Object.entries(D.tiles).map(([s, cr]) => {{
    const v = val(s, y);
    return {{name: s, value: [cr[0], cr[1], v === null ? -1 : v],
             label: {{color: v !== null && v >= 3 ? '#fff' : '#1F2633'}}}};
  }});
}}
function layout() {{
  const W = el.clientWidth, H = el.clientHeight, narrow = W < 640;
  const mapW = narrow ? W - 8 : W * 0.56, mapH = narrow ? H * 0.55 : H - 60;
  const cell = Math.floor(Math.min(mapW / 12, mapH / 8));
  const g0 = {{left: narrow ? (W - cell * 12) / 2 : 4, top: narrow ? 4 : 40, width: cell * 12, height: cell * 8}};
  const g1 = narrow ? {{left: 44, right: 14, top: cell * 8 + 60, bottom: 30}}
                    : {{left: W * 0.62 + 30, right: 14, top: 40, bottom: 40}};
  return {{g0, g1, narrow, cell}};
}}
function heatLabel() {{
  const cell = layout().cell;
  return {{show: true, fontSize: Math.max(9, Math.min(13, cell / 3)),
    formatter: p => p.name}};
}}
function stateSeries(s) {{
  if (!s) return {{id: 'state', name: 'state', data: []}};
  return {{id: 'state', name: D.names[s] || s, data: D.years.map(y => val(s, y))}};
}}
function title(s) {{
  return s ? (D.names[s] || s) + ' vs. US average' : 'Average restrictions lifted, all states';
}}
function build() {{
  const L = layout();
  return {{
    animationDurationUpdate: 120,
    textStyle: {{fontFamily: 'inherit'}},
    title: [{{text: title(pinned), left: L.g1.left, top: L.narrow ? L.g1.top - 34 : 6,
             textStyle: {{fontSize: 14, fontWeight: 600, color: '{TEXT}'}}}}],
    tooltip: {{trigger: 'item', confine: true}},
    grid: [L.g0, L.g1],
    xAxis: [
      {{type: 'category', gridIndex: 0, data: [...Array(12).keys()], show: false}},
      {{type: 'category', gridIndex: 1, data: D.years.map(String), boundaryGap: false,
        axisLabel: {{color: '{MUTED}', interval: L.narrow ? 2 : 1}}, axisLine: {{lineStyle: {{color: '#C8CDD6'}}}}}}
    ],
    yAxis: [
      {{type: 'category', gridIndex: 0, data: [...Array(8).keys()], inverse: true, show: false}},
      {{type: 'value', gridIndex: 1, min: 0, max: 4, interval: 1, axisLabel: {{color: '{MUTED}'}},
        splitLine: {{lineStyle: {{color: '#EEF0F4'}}}}}}
    ],
    visualMap: {{type: 'piecewise', seriesIndex: 0, show: false,
      pieces: [{{value: -1, color: '#F6F7F9'}}].concat([0, 1, 2, 3, 4].map(v => ({{value: v, color: COLORS[v]}})))}},
    series: [
      {{type: 'heatmap', xAxisIndex: 0, yAxisIndex: 0, data: heat(year),
        itemStyle: {{borderColor: '#fff', borderWidth: Math.max(2, L.cell / 12), borderRadius: 4}},
        label: heatLabel(),
        emphasis: {{itemStyle: {{borderColor: '#C85A3C', borderWidth: 3}}}},
        tooltip: {{formatter: p => {{
          const v = p.value[2];
          return '<b>' + (D.names[p.name] || p.name) + '</b>, ' + year + '<br>' +
                 (v < 0 ? 'no data' : v + ' of 4 restrictions lifted');
        }}}}}},
      {{type: 'line', name: 'US average', xAxisIndex: 1, yAxisIndex: 1, data: D.avg, smooth: false,
        symbol: 'circle', symbolSize: 5, lineStyle: {{color: '{BLUE}', width: 2.5}}, itemStyle: {{color: '{BLUE}'}},
        areaStyle: {{color: 'rgba(40,80,160,0.08)'}},
        tooltip: {{formatter: p => p.name + ': on average ' + p.value + ' restrictions lifted<br>' +
                   D.nOpen[p.dataIndex] + ' states had lifted at least one'}},
        markLine: {{symbol: 'none', silent: true, label: {{show: false}},
                    lineStyle: {{color: '{ORANGE}', type: 'dashed', width: 1.5}},
                    data: [{{xAxis: String(year)}}]}}}},
      Object.assign({{type: 'line', step: 'end', xAxisIndex: 1, yAxisIndex: 1, symbol: 'none',
        lineStyle: {{color: '{ORANGE}', width: 2.5}}, itemStyle: {{color: '{ORANGE}'}},
        tooltip: {{formatter: p => p.seriesName + ', ' + p.name + ': ' + p.value + ' lifted'}}}}, stateSeries(pinned))
    ]
  }};
}}
function setYear(y) {{
  year = +y; slider.value = y; document.getElementById('yl').textContent = y;
  chart.setOption({{series: [{{data: heat(year), label: heatLabel()}},
    {{markLine: {{data: [{{xAxis: String(year)}}]}}}}]}});
}}
function showState(s) {{
  chart.setOption({{title: [{{text: title(s)}}], series: [{{}}, {{}}, stateSeries(s)]}});
}}
slider.addEventListener('input', e => setYear(e.target.value));   // fires continuously while dragging
document.getElementById('play').addEventListener('click', () => {{
  if (timer) {{ clearInterval(timer); timer = null; document.getElementById('play').innerHTML = '&#9654; Play'; return; }}
  if (year >= D.years[D.years.length - 1]) setYear(D.years[0]);
  document.getElementById('play').innerHTML = '&#10073;&#10073; Pause';
  timer = setInterval(() => {{
    if (year >= D.years[D.years.length - 1]) {{ clearInterval(timer); timer = null;
      document.getElementById('play').innerHTML = '&#9654; Play'; return; }}
    setYear(year + 1);
  }}, 700);
}});
chart.on('mouseover', {{seriesIndex: 0}}, p => showState(p.name));
chart.on('mouseout', {{seriesIndex: 0}}, () => showState(pinned));
chart.on('click', {{seriesIndex: 0}}, p => {{ pinned = (pinned === p.name ? null : p.name); showState(pinned); }});
chart.setOption(build());
setYear(year);
window.addEventListener('resize', () => {{ chart.resize(); chart.setOption(build(), true); setYear(year); }});
"""
    return _page(body, script)


# ---------------------------------------------------------------------------------------------------
def impulse_responses(irf: pd.DataFrame) -> str:
    """Three small panels (one per credit measure) with synchronised hover, or one combined chart."""
    order = ["Number of loans", "Loan volume", "Loan to income ratio"]
    series = [s for s in order if s in set(irf["series"])] + \
             [s for s in irf["series"].unique() if s not in order]
    z = 1.64  # 90% bands, as in the paper's Figure 3
    payload = []
    for s in series:
        e = irf[irf["series"] == s].sort_values("horizon")
        payload.append(dict(
            name=s, h=e["horizon"].astype(int).tolist(), coef=e["coef"].round(4).tolist(),
            lo=(e["coef"] - z * e["se"]).round(4).tolist(), hi=(e["coef"] + z * e["se"]).round(4).tolist(),
            F=e["first_stage_F"].round(1).tolist(), n=e["nobs"].astype(int).tolist(),
        ))
    ymin = min(min(p["lo"]) for p in payload)
    ymax = max(max(p["hi"]) for p in payload)

    body = """
<div class="controls">
  <div class="seg"><button id="m-side" class="on">Side by side</button><button id="m-comb">Combined</button></div>
  <span class="hint" id="hint">Hover over a year in one panel: all panels show that year.</span>
</div>
<div id="c" class="chart" style="height:400px"></div>"""

    script = f"""
const P = {json.dumps(payload)};
const COLORS = ['{BLUE}', '{ORANGE}', '{GREEN}'];
const BANDS = ['rgba(40,80,160,0.16)', 'rgba(200,90,60,0.16)', 'rgba(46,139,87,0.16)'];
const YMIN = Math.floor({ymin} * 10) / 10, YMAX = Math.ceil({ymax} * 10) / 10;
const el = document.getElementById('c');
const chart = echarts.init(el, null, {{renderer: 'svg'}});
let mode = 'side', focus = null;
const fmt = v => Math.abs(v) < 0.005 ? '0.00' : (v > 0 ? '+' : '') + v.toFixed(2);
const peak = p => p.coef.indexOf(Math.max(...p.coef));
function sub(p, i) {{
  return '{{b|Year ' + p.h[i] + ': ' + fmt(p.coef[i]) + '}}\\n{{m|plausible ' + fmt(p.lo[i]) + ' to ' + fmt(p.hi[i]) + '}}';
}}
function grids(narrow) {{
  const k = P.length;
  if (narrow) return P.map((_, i) => ({{left: 46, right: 12, top: 64 + i * 200, height: 120}}));
  return P.map((_, i) => ({{left: (i * 100 / k + 4.5) + '%', width: (100 / k - 7) + '%', top: 76, bottom: 44}}));
}}
function sideOption() {{
  const narrow = el.clientWidth < 640;
  el.style.height = narrow ? '640px' : '400px';
  const G = grids(narrow);
  const opt = {{
    animation: false, textStyle: {{fontFamily: 'inherit'}},
    axisPointer: {{link: [{{xAxisIndex: 'all'}}], label: {{show: false}}}},
    tooltip: {{show: true, trigger: 'axis', showContent: false}},
    grid: G, title: [], xAxis: [], yAxis: [], series: []
  }};
  P.forEach((p, i) => {{
    const pk = focus === null ? peak(p) : focus;
    opt.title.push({{text: p.name + (focus === null ? '  · peak' : ''), subtext: sub(p, pk),
      left: narrow ? 46 : G[i].left, top: narrow ? G[i].top - 58 : 0, itemGap: 4,
      textStyle: {{fontSize: 14, fontWeight: 600, color: COLORS[i]}},
      subtextStyle: {{rich: {{b: {{fontSize: 14, fontWeight: 600, color: '{TEXT}', lineHeight: 18}},
                             m: {{fontSize: 12, color: '{MUTED}', lineHeight: 16}}}}}}}});
    opt.xAxis.push({{type: 'category', gridIndex: i, data: p.h.map(String), boundaryGap: false,
      name: i === (narrow ? P.length - 1 : 1) ? 'Years after the credit boost' : '', nameLocation: 'middle',
      nameGap: 26, nameTextStyle: {{color: '{MUTED}'}}, axisLabel: {{color: '{MUTED}'}},
      axisLine: {{lineStyle: {{color: '#C8CDD6'}}}},
      axisPointer: {{show: true, type: 'line', lineStyle: {{color: '#8A93A3', type: 'dashed'}}}}}});
    opt.yAxis.push({{type: 'value', gridIndex: i, min: YMIN, max: YMAX, splitNumber: narrow ? 3 : 5, axisLabel: {{color: '{MUTED}',
      show: narrow || i === 0}}, splitLine: {{lineStyle: {{color: '#EEF0F4'}}}}}});
    opt.series.push(
      {{type: 'line', xAxisIndex: i, yAxisIndex: i, data: p.lo, stack: 'b' + i, stackStrategy: 'all', symbol: 'none',
        lineStyle: {{opacity: 0}}, silent: true}},
      {{type: 'line', xAxisIndex: i, yAxisIndex: i, data: p.hi.map((v, j) => +(v - p.lo[j]).toFixed(4)),
        stack: 'b' + i, stackStrategy: 'all', symbol: 'none', lineStyle: {{opacity: 0}}, areaStyle: {{color: BANDS[i]}}, silent: true}},
      {{type: 'line', name: p.name, xAxisIndex: i, yAxisIndex: i, data: p.coef, symbol: 'circle', symbolSize: 6,
        lineStyle: {{color: COLORS[i], width: 2.5}}, itemStyle: {{color: COLORS[i]}},
        markLine: {{symbol: 'none', silent: true, label: {{show: false}},
                    lineStyle: {{color: '#9AA3B2', width: 1}}, data: [{{yAxis: 0}}]}},
        markPoint: {{symbol: 'circle', symbolSize: 13, silent: true,
                     itemStyle: {{color: '#fff', borderColor: COLORS[i], borderWidth: 3}},
                     data: [{{coord: [String(p.h[pk]), p.coef[pk]]}}]}}}}
    );
  }});
  return opt;
}}
function combOption() {{
  el.style.height = '400px';
  return {{
    animation: false, textStyle: {{fontFamily: 'inherit'}},
    legend: {{top: 0, itemGap: 24, data: P.map(p => p.name)}},
    tooltip: {{trigger: 'axis', confine: true, formatter: ps => {{
      const i = ps[0].dataIndex;
      return '<b>Year ' + P[0].h[i] + '</b><br>' + P.map((p, k) =>
        '<span style="color:' + COLORS[k] + '">&#9679;</span> ' + p.name + ': ' + fmt(p.coef[i]) +
        ' <span style="color:#6B7280">(' + fmt(p.lo[i]) + ' to ' + fmt(p.hi[i]) + ')</span>').join('<br>');
    }}}},
    grid: {{left: 48, right: 16, top: 40, bottom: 44}},
    xAxis: {{type: 'category', data: P[0].h.map(String), boundaryGap: false, name: 'Years after the credit boost',
      nameLocation: 'middle', nameGap: 26, nameTextStyle: {{color: '{MUTED}'}}, axisLabel: {{color: '{MUTED}'}}}},
    yAxis: {{type: 'value', min: YMIN, max: YMAX, axisLabel: {{color: '{MUTED}'}},
      splitLine: {{lineStyle: {{color: '#EEF0F4'}}}}}},
    series: P.map((p, k) => ({{type: 'line', name: p.name, data: p.coef, symbol: 'circle', symbolSize: 6,
      lineStyle: {{color: COLORS[k], width: 2.5}}, itemStyle: {{color: COLORS[k]}},
      markLine: k ? undefined : {{symbol: 'none', silent: true, label: {{show: false}},
        lineStyle: {{color: '#9AA3B2', width: 1}}, data: [{{yAxis: 0}}]}}}}))
  }};
}}
function render() {{
  chart.setOption(mode === 'side' ? sideOption() : combOption(), true);
  chart.resize();
  document.getElementById('hint').textContent = mode === 'side'
    ? 'Hover over a year in one panel: all panels show that year.'
    : 'Lines only; switch to "Side by side" to see the range of plausible values.';
}}
chart.on('updateAxisPointer', ev => {{
  if (mode !== 'side') return;
  const ax = (ev.axesInfo || []).find(a => a.axisDim === 'x');
  const i = ax ? +ax.value : null;
  if (i === focus || i === null || isNaN(i)) return;
  focus = i;
  chart.setOption({{title: P.map(p => ({{text: p.name, subtext: sub(p, i)}})),
    series: P.flatMap((p, k) => [{{}}, {{}}, {{markPoint: {{data: [{{coord: [String(p.h[i]), p.coef[i]]}}]}}}}])}});
}});
el.addEventListener('mouseleave', () => {{ if (mode === 'side') {{ focus = null; render(); }} }});
document.getElementById('m-side').addEventListener('click', e => {{
  mode = 'side'; focus = null; e.target.classList.add('on'); document.getElementById('m-comb').classList.remove('on'); render(); }});
document.getElementById('m-comb').addEventListener('click', e => {{
  mode = 'comb'; e.target.classList.add('on'); document.getElementById('m-side').classList.remove('on'); render(); }});
render();
window.addEventListener('resize', render);
"""
    return _page(body, script)


# ---------------------------------------------------------------------------------------------------
def mechanism(beta_iv: float) -> str:
    """Causal diagram (plain SVG): policy -> lending -> prices, plus a possible direct path, live slider."""
    body = f"""
<svg id="dag" viewBox="0 0 600 236" style="width:100%;max-width:720px;display:block;margin:0 auto">
  <defs>
    <marker id="ab" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto">
      <path d="M0,0 L10,5 L0,10 z" fill="{BLUE}"/></marker>
    <marker id="ag" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto">
      <path d="M0,0 L10,5 L0,10 z" fill="{GREEN}"/></marker>
    <marker id="ao" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="14" markerHeight="14" orient="auto"
            markerUnits="userSpaceOnUse">
      <path d="M0,0 L10,5 L0,10 z" fill="{ORANGE}"/></marker>
  </defs>
  <line x1="120" y1="148" x2="232" y2="70" stroke="{BLUE}" stroke-width="3" marker-end="url(#ab)"/>
  <line x1="368" y1="70" x2="480" y2="148" stroke="{GREEN}" stroke-width="3" marker-end="url(#ag)"/>
  <line id="direct" x1="172" y1="182" x2="424" y2="182" stroke="{ORANGE}" stroke-dasharray="8 6"
        stroke-width="1.5" marker-end="url(#ao)"/>
  <text x="150" y="96" text-anchor="end" font-size="14" fill="{BLUE}">more loans</text>
  <text x="150" y="113" text-anchor="end" font-size="12" fill="{MUTED}">(Steps 1–2)</text>
  <text x="450" y="96" font-size="14" fill="{GREEN}">the effect we</text>
  <text x="450" y="113" font-size="14" fill="{GREEN}">want to measure</text>
  <text id="dlab" x="298" y="212" text-anchor="middle" font-size="14" fill="{ORANGE}"></text>
  <g font-size="15" font-weight="600" text-anchor="middle" fill="{TEXT}">
    <rect x="12" y="152" width="160" height="58" rx="12" fill="#fff" stroke="{BLUE}" stroke-width="2"/>
    <text x="92" y="177">Banks may lend</text><text x="92" y="196">across states</text>
    <rect x="220" y="10" width="160" height="58" rx="12" fill="#fff" stroke="{BLUE}" stroke-width="2"/>
    <text x="300" y="35">More mortgage</text><text x="300" y="54">lending</text>
    <rect x="428" y="152" width="160" height="58" rx="12" fill="#fff" stroke="{GREEN}" stroke-width="2"/>
    <text x="508" y="177">Higher house</text><text x="508" y="196">prices</text>
  </g>
</svg>
<div class="controls" style="margin-top:10px">
  <span style="font-size:15px">Share of the price effect that <b>bypasses lending</b>:</span>
  <span class="year" id="sv" style="font-size:24px;min-width:56px"></span>
  <input type="range" id="sh" min="0" max="60" step="1" value="0" aria-label="Share bypassing lending">
</div>
<div class="kpis">
  <div class="kpi b"><div class="l">Estimate if all goes through lending</div><div class="v">{beta_iv:.3f}</div></div>
  <div class="kpi g"><div class="l">Effect of credit after correction</div><div class="v" id="k2"></div></div>
  <div class="kpi o"><div class="l">How much the estimate overstates it</div><div class="v" id="k3"></div></div>
</div>
<p class="sentence" id="txt"></p>"""

    script = f"""
const B = {beta_iv};
function update(s) {{
  s = +s;
  document.getElementById('sv').textContent = s + '%';
  const line = document.getElementById('direct');
  line.setAttribute('stroke-width', 1.5 + s * 0.2);
  line.setAttribute('opacity', s === 0 ? 0.4 : 1);
  document.getElementById('dlab').textContent = s === 0 ? 'direct path? The paper assumes: none'
                                                         : 'direct path: ' + s + '% of the price effect';
  const corr = B * (1 - s / 100);
  document.getElementById('k2').textContent = corr.toFixed(3);
  document.getElementById('k3').textContent = s === 0 ? '0%' : '+' + Math.round((B / corr - 1) * 100) + '%';
  document.getElementById('txt').innerHTML = s === 0
    ? 'The paper assumes the rule change raised house prices <b>only</b> through more lending. ' +
      'Drag the slider to see what happens if part of it worked another way, for example because local firms ' +
      'also got cheaper loans and paid higher wages.'
    : 'If <b>' + s + '%</b> of the price increase came from a direct path, lending only explains the rest. ' +
      'The true effect of credit would then be <b>' + corr.toFixed(3) + '</b> instead of ' + B.toFixed(3) +
      ', so the paper would overstate it by ' + Math.round((B / corr - 1) * 100) + '%.';
}}
document.getElementById('sh').addEventListener('input', e => update(e.target.value));
update(0);
"""
    return _page(body, script)


