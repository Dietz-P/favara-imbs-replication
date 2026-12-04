"""
Interactive charts built with Apache ECharts (and Plotly.js for the maps), embedded into Streamlit
as small HTML components.

Why not plain Streamlit widgets? Two features the site needs are not possible with them:
  * a slider that updates the chart *while* it is dragged (st.slider only reruns on release), and
  * hovering one chart and seeing the values for the same year in all neighbouring charts.
Both run entirely in the visitor's browser here, so they are instant and need no server round trip.

Each function returns an HTML string; the pages render it with st.iframe(...).
"""
import json

import pandas as pd

ECHARTS_CDN = "https://cdn.jsdelivr.net/npm/echarts@5.5.1/dist/echarts.min.js"
PLOTLY_CDN = "https://cdn.plot.ly/plotly-2.35.2.min.js"   # maps: draws US state borders

BLUE = "#2850A0"
ORANGE = "#C85A3C"
GREEN = "#2E8B57"
PURPLE = "#6A4FB3"
TEXT = "#1F2633"
MUTED = "#6B7280"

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


def _page(body: str, script: str, lib: str = "echarts") -> str:
    src, name = (PLOTLY_CDN, "Plotly") if lib == "plotly" else (ECHARTS_CDN, "echarts")
    return f"""<!doctype html><html><head><meta charset="utf-8">
<script src="{src}"></script><style>{_BASE_CSS}</style></head>
<body>{body}
<script>
if (typeof {name} === 'undefined') {{
  document.body.innerHTML = '<p class="hint">The interactive chart could not load (no internet connection to the chart library).</p>';
}} else {{
{script}
}}
</script></body></html>"""


# ---------------------------------------------------------------------------------------------------
def policy_map(dereg: pd.DataFrame, fhfa: pd.DataFrame | None) -> str:
    """Two real US maps (restrictions lifted | house price growth) with one live year slider, plus a timeline
    for the state under the mouse. Plotly.js draws the maps (state borders come with the library)."""
    years = sorted(int(y) for y in dereg["year"].unique())
    d = {s: {int(y): float(v) for y, v in zip(g["year"], g["dereg_index"])}
         for s, g in dereg.dropna(subset=["state"]).groupby("state")}
    us_d = dereg.groupby("year")["dereg_index"].mean().round(2).reindex(years).tolist()
    p, us_p = {}, [None] * len(years)
    if fhfa is not None:
        f = fhfa[fhfa["year"].between(years[0], years[-1])]
        p = {s: {int(y): float(v) for y, v in zip(g["year"], g["median_growth"])}
             for s, g in f[f["state"] != "US"].groupby("state")}
        us_p = (f[f["state"] == "US"].set_index("year")["median_growth"].reindex(years).tolist())
    data = dict(years=years, d=d, p=p, usD=us_d, usP=us_p, names=STATE_NAMES,
                states=sorted(set(d) | set(p)))

    body = """
<div class="controls">
  <span class="year" id="yl"></span>
  <input type="range" id="yr" aria-label="Year">
  <button id="play" class="primary">&#9654; Play</button>
</div>
<div class="hint">Drag the slider: both maps change while you drag. Hover over (or tap) a state to see its own
path below; click to keep it.</div>
<div id="c" style="width:100%"></div>"""

    script = f"""
const D = {json.dumps(data)};
const el = document.getElementById('c');
const slider = document.getElementById('yr');
slider.min = D.years[0]; slider.max = D.years[D.years.length - 1]; slider.step = 1; slider.value = D.years[0];
let year = D.years[0], pinned = null, shown = null, timer = null;
const S = D.states;
const val = (m, s, y) => (m[s] && m[s][y] !== undefined) ? m[s][y] : null;
const fmtP = v => v === null ? 'no data' : (v > 0 ? '+' : '') + v.toFixed(1) + '%';
function txt(y) {{
  return S.map(s => '<b>' + (D.names[s] || s) + '</b>, ' + y + '<br>Restrictions lifted: ' +
    (val(D.d, s, y) === null ? 'no data' : val(D.d, s, y) + ' of 4') + '<br>House prices: ' + fmtP(val(D.p, s, y)));
}}
function lines(s) {{ return S.map(x => x === s ? 3 : 0.6); }}
function lineCol(s) {{ return S.map(x => x === s ? '#C85A3C' : '#ffffff'); }}
function layoutFor(w) {{
  const narrow = w < 640;
  const mapH = narrow ? 210 : 270, tlH = 230;
  const H = narrow ? 2 * mapH + tlH + 70 : mapH + tlH + 60;
  const g1 = narrow ? {{x: [0, 1], y: [1 - mapH / H, 1]}} : {{x: [0, 0.49], y: [1 - (mapH + 20) / H, 1]}};
  const g2 = narrow ? {{x: [0, 1], y: [1 - (2 * mapH + 30) / H, 1 - (mapH + 30) / H]}}
                    : {{x: [0.51, 1], y: [1 - (mapH + 20) / H, 1]}};
  const geo = dom => ({{scope: 'usa', domain: dom, bgcolor: 'rgba(0,0,0,0)', showlakes: false,
                       projection: {{type: 'albers usa'}}}});
  return {{
    height: H, margin: {{l: 8, r: 8, t: 22, b: 36}}, paper_bgcolor: 'rgba(0,0,0,0)', plot_bgcolor: 'rgba(0,0,0,0)',
    font: {{family: '"Source Sans 3","Source Sans Pro","Segoe UI",sans-serif', color: '#1F2633'}},
    geo: geo(g1), geo2: geo(g2), showlegend: true, hovermode: 'closest',
    legend: {{orientation: 'h', x: 0, y: -0.16, font: {{size: 12}}}},
    annotations: [
      {{text: '<b>Restrictions lifted</b> (0–4)', x: g1.x[0], y: g1.y[1], xref: 'paper', yref: 'paper',
        xanchor: 'left', yanchor: 'bottom', showarrow: false, font: {{size: 13, color: '#2850A0'}}}},
      {{text: '<b>House price growth</b> (FHFA, median county)', x: g2.x[0], y: g2.y[1], xref: 'paper',
        yref: 'paper', xanchor: 'left', yanchor: 'bottom', showarrow: false, font: {{size: 13, color: '#C85A3C'}}}},
      {{text: '', x: 0, y: (tlH + 10) / H, xref: 'paper', yref: 'paper', xanchor: 'left', yanchor: 'bottom',
        showarrow: false, font: {{size: 14}}}}
    ],
    xaxis: {{domain: [0.06, 0.94], anchor: 'y', range: [D.years[0] - 0.6, D.years[D.years.length - 1] + 0.6],
             dtick: narrow ? 2 : 1, gridcolor: '#EEF0F4', fixedrange: true}},
    yaxis: {{domain: [0, (tlH - 30) / H], range: [0, 4.2], dtick: 1, title: {{text: 'Restrictions lifted',
             font: {{size: 12, color: '#2850A0'}}}}, gridcolor: '#EEF0F4', fixedrange: true}},
    yaxis2: {{overlaying: 'y', side: 'right', range: [-4, 16], title: {{text: 'Price growth, %',
              font: {{size: 12, color: '#C85A3C'}}}}, showgrid: false, zeroline: true, zerolinecolor: '#D5D9E0',
              fixedrange: true}},
    shapes: [{{type: 'line', xref: 'x', yref: 'paper', x0: year, x1: year, y0: 0, y1: (tlH - 30) / H,
               line: {{color: '#9AA3B2', dash: 'dot', width: 1.5}}}}]
  }};
}}
function seriesFor(s) {{
  const lab = s ? (D.names[s] || s) : 'US';
  return {{
    d: s ? D.years.map(y => val(D.d, s, y)) : D.usD,
    p: s ? D.years.map(y => val(D.p, s, y)) : D.usP,
    nd: s ? lab + ': restrictions lifted' : 'US average: restrictions lifted',
    np: s ? lab + ': house price growth' : 'US median county: house price growth',
    title: s ? '<b>' + lab + '</b> over time' : '<b>All states</b> over time (hover over a state to compare)'
  }};
}}
const ser0 = seriesFor(null);
const traces = [
  {{type: 'choropleth', geo: 'geo', locationmode: 'USA-states', locations: S, z: S.map(s => val(D.d, s, year)),
    zmin: 0, zmax: 4, colorscale: [[0, '#E4E9F2'], [0.25, '#B9C8E6'], [0.5, '#7F9BD0'], [0.75, '#4A6EB5'],
    [1, '#1E3F8A']], text: txt(year), hoverinfo: 'text', showscale: false, showlegend: false,
    marker: {{line: {{color: lineCol(null), width: lines(null)}}}}}},
  {{type: 'choropleth', geo: 'geo2', locationmode: 'USA-states', locations: S, z: S.map(s => val(D.p, s, year)),
    zmin: -2, zmax: 14, colorscale: [[0, '#F4F1EE'], [0.15, '#FBE3D6'], [0.4, '#F2A985'], [0.7, '#D9663F'],
    [1, '#8E2B14']], text: txt(year), hoverinfo: 'text', showscale: false, showlegend: false,
    marker: {{line: {{color: lineCol(null), width: lines(null)}}}}}},
  {{type: 'scatter', x: D.years, y: ser0.d, name: ser0.nd, line: {{shape: 'hv', color: '#2850A0', width: 3}},
    hovertemplate: '%{{x}}: %{{y}} lifted<extra></extra>'}},
  {{type: 'bar', x: D.years, y: ser0.p, name: ser0.np, yaxis: 'y2', marker: {{color: 'rgba(200,90,60,0.55)'}},
    hovertemplate: '%{{x}}: %{{y:.1f}}%<extra></extra>'}}
];
const L0 = layoutFor(el.clientWidth);
L0.annotations[2].text = ser0.title;
Plotly.newPlot(el, traces, L0, {{displayModeBar: false, responsive: true}});
function setYear(y) {{
  year = +y; slider.value = y; document.getElementById('yl').textContent = y;
  Plotly.restyle(el, {{z: [S.map(s => val(D.d, s, year)), S.map(s => val(D.p, s, year))],
                      text: [txt(year), txt(year)]}}, [0, 1]);
  Plotly.relayout(el, {{'shapes[0].x0': year, 'shapes[0].x1': year}});
}}
function showState(s) {{
  if (s === shown) return;
  shown = s;
  const r = seriesFor(s);
  Plotly.restyle(el, {{y: [r.d, r.p], name: [r.nd, r.np]}}, [2, 3]);
  Plotly.restyle(el, {{'marker.line.width': [lines(s), lines(s)], 'marker.line.color': [lineCol(s), lineCol(s)]}}, [0, 1]);
  Plotly.relayout(el, {{'annotations[2].text': r.title}});
}}
el.on('plotly_hover', ev => {{ const pt = ev.points[0]; if (pt.data.type === 'choropleth') showState(pt.location); }});
el.on('plotly_unhover', ev => {{ if (ev.points[0].data.type === 'choropleth') showState(pinned); }});
el.on('plotly_click', ev => {{ const pt = ev.points[0]; if (pt.data.type !== 'choropleth') return;
  pinned = (pinned === pt.location ? null : pt.location); shown = undefined; showState(pinned); }});
slider.addEventListener('input', e => setYear(e.target.value));   // fires continuously while dragging
document.getElementById('play').addEventListener('click', () => {{
  const btn = document.getElementById('play');
  if (timer) {{ clearInterval(timer); timer = null; btn.innerHTML = '&#9654; Play'; return; }}
  if (year >= D.years[D.years.length - 1]) setYear(D.years[0]);
  btn.innerHTML = '&#10073;&#10073; Pause';
  timer = setInterval(() => {{
    if (year >= D.years[D.years.length - 1]) {{ clearInterval(timer); timer = null; btn.innerHTML = '&#9654; Play'; return; }}
    setYear(year + 1);
  }}, 800);
}});
setYear(year);
let lastW = el.clientWidth;
window.addEventListener('resize', () => {{
  if (Math.abs(el.clientWidth - lastW) < 40) return;
  lastW = el.clientWidth;
  const L = layoutFor(lastW); L.annotations[2].text = seriesFor(shown).title;
  L.shapes[0].x0 = L.shapes[0].x1 = year;
  Plotly.relayout(el, L);
}});
"""
    return _page(body, script, lib="plotly")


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


# ---------------------------------------------------------------------------------------------------
def long_run(beta: float, rho: float) -> str:
    """How a credit push builds up over the years: p_t = beta * c_t + rho * p_(t-1)."""
    body = f"""
<div class="controls">
  <div class="seg"><button id="m-once" class="on">Credit grows faster for one year</button>
    <button id="m-perm">… every year from now on</button></div>
</div>
<div class="controls">
  <span style="font-size:15px">Extra credit growth:</span>
  <span class="year" id="cv" style="font-size:24px;min-width:70px"></span>
  <input type="range" id="cs" min="1" max="10" step="1" value="1" aria-label="Extra credit growth">
</div>
<div id="c" class="chart" style="height:320px"></div>
<div class="kpis">
  <div class="kpi b"><div class="l">Extra price growth in year 0</div><div class="v" id="k1"></div></div>
  <div class="kpi g"><div class="l" id="k2l"></div><div class="v" id="k2"></div></div>
  <div class="kpi o"><div class="l">Price level after 10 years (vs. no credit push)</div><div class="v" id="k3"></div></div>
</div>
<p class="sentence" id="txt"></p>"""

    script = f"""
const B = {beta}, R = {rho}, T = 11;
const el = document.getElementById('c');
const chart = echarts.init(el, null, {{renderer: 'svg'}});
let perm = false;
function path(c) {{
  const g = []; let prev = 0;
  for (let t = 0; t < T; t++) {{ const x = (perm || t === 0) ? c : 0; prev = B * x + R * prev; g.push(prev); }}
  let lvl = 0; const cum = g.map(v => (lvl += v));
  return {{g, cum}};
}}
const f2 = v => (v >= 0 ? '+' : '') + v.toFixed(2);
function update() {{
  const c = +document.getElementById('cs').value;
  document.getElementById('cv').textContent = '+' + c + ' pp';
  const P = path(c);
  chart.setOption({{
    animationDurationUpdate: 150, textStyle: {{fontFamily: 'inherit'}},
    legend: {{top: 0, itemGap: 22}},
    tooltip: {{trigger: 'axis', valueFormatter: v => f2(v) + ' pp'}},
    grid: {{left: 50, right: 16, top: 36, bottom: 40}},
    xAxis: {{type: 'category', data: [...Array(T).keys()].map(String), name: 'Years after the credit push',
      nameLocation: 'middle', nameGap: 26, nameTextStyle: {{color: '{MUTED}'}}, axisLabel: {{color: '{MUTED}'}}}},
    yAxis: {{type: 'value', axisLabel: {{color: '{MUTED}', formatter: v => v + ' pp'}},
      splitLine: {{lineStyle: {{color: '#EEF0F4'}}}}}},
    series: [
      {{name: 'Extra house price growth that year', type: 'bar', data: P.g.map(v => +v.toFixed(3)),
        itemStyle: {{color: '{BLUE}', borderRadius: [4, 4, 0, 0]}}, barMaxWidth: 34}},
      {{name: 'Price level, added up', type: 'line', data: P.cum.map(v => +v.toFixed(3)), symbol: 'circle',
        symbolSize: 6, lineStyle: {{color: '{ORANGE}', width: 2.5}}, itemStyle: {{color: '{ORANGE}'}}}}
    ]
  }});
  document.getElementById('k1').textContent = f2(P.g[0]) + ' pp';
  document.getElementById('k2l').textContent = perm ? 'Extra price growth per year in the long run' : 'Extra price growth in year 1';
  document.getElementById('k2').textContent = f2(perm ? B * c / (1 - R) : P.g[1]) + ' pp';
  document.getElementById('k3').textContent = f2(P.cum[T - 1]) + '%';
  document.getElementById('txt').innerHTML = perm
    ? 'If credit grows <b>' + c + (c == 1 ? ' percentage point' : ' percentage points') + '</b> faster <i>every</i> year, house price growth keeps rising ' +
      'until it settles at <b>' + f2(B * c / (1 - R)) + ' points</b> a year: ' + B.toFixed(3) + ' × ' + c +
      ' / (1 − ' + R.toFixed(3) + '). Half of each year\\'s extra growth carries over to the next.'
    : 'A one-off push of <b>' + c + (c == 1 ? ' percentage point' : ' percentage points') + '</b> raises price growth by ' + f2(P.g[0]) + ' points at once; ' +
      'the extra growth then halves every year, but prices stay about <b>' + f2(P.cum[T - 1]) + '%</b> higher.';
}}
document.getElementById('cs').addEventListener('input', update);
document.getElementById('m-once').addEventListener('click', e => {{ perm = false; e.target.classList.add('on');
  document.getElementById('m-perm').classList.remove('on'); update(); }});
document.getElementById('m-perm').addEventListener('click', e => {{ perm = true; e.target.classList.add('on');
  document.getElementById('m-once').classList.remove('on'); update(); }});
update();
window.addEventListener('resize', () => chart.resize());
"""
    return _page(body, script)


# ---------------------------------------------------------------------------------------------------
def supply_explorer(dereg_coef: float, inter_coef: float) -> str:
    """Effect of one more restriction lifted on house price growth, by how easily new houses can be built."""
    body = f"""
<div class="controls">
  <span style="font-size:15px">How easily can new houses be built? (supply elasticity)</span>
  <span class="year" id="ev" style="font-size:24px;min-width:56px"></span>
  <input type="range" id="es" min="0.5" max="5" step="0.1" value="1.0" aria-label="Supply elasticity">
</div>
<div class="hint">Low = little free land, strict zoning (e.g. coastal cities). High = flat land, easy to build.</div>
<div id="c" class="chart" style="height:300px"></div>
<p class="sentence" id="txt"></p>"""

    script = f"""
const A = {dereg_coef} * 100, G = {inter_coef} * 100;   // percentage points
const TIP = -A / G;
const el = document.getElementById('c');
const chart = echarts.init(el, null, {{renderer: 'svg'}});
const xs = []; for (let e = 0.5; e <= 5.001; e += 0.1) xs.push(+e.toFixed(1));
const eff = e => A + G * e;
const f2 = v => (v >= 0 ? '+' : '') + v.toFixed(2);
function update() {{
  const e = +document.getElementById('es').value;
  document.getElementById('ev').textContent = e.toFixed(1);
  chart.setOption({{
    animation: false, textStyle: {{fontFamily: 'inherit'}},
    grid: {{left: 56, right: 16, top: 20, bottom: 42}},
    tooltip: {{trigger: 'axis', valueFormatter: v => f2(v) + ' pp'}},
    xAxis: {{type: 'value', min: 0.5, max: 5, name: 'Supply elasticity', nameLocation: 'middle', nameGap: 26,
      nameTextStyle: {{color: '{MUTED}'}}, axisLabel: {{color: '{MUTED}'}}, splitLine: {{show: false}}}},
    yAxis: {{type: 'value', min: -2, max: 2.5, axisLabel: {{color: '{MUTED}', formatter: v => v + ' pp'}},
      splitLine: {{lineStyle: {{color: '#EEF0F4'}}}}}},
    series: [{{type: 'line', name: 'Extra price growth per restriction lifted', data: xs.map(x => [x, +eff(x).toFixed(3)]),
      symbol: 'none', lineStyle: {{color: '{BLUE}', width: 3}},
      markArea: {{silent: true, data: [
        [{{xAxis: 0.5, itemStyle: {{color: 'rgba(200,90,60,0.07)'}}, name: 'prices react',
          label: {{color: '{ORANGE}', position: 'insideTop'}}}}, {{xAxis: TIP}}],
        [{{xAxis: TIP, itemStyle: {{color: 'rgba(46,139,87,0.07)'}}, name: 'builders react instead',
          label: {{color: '{GREEN}', position: 'insideTop'}}}}, {{xAxis: 5}}]]}},
      markLine: {{symbol: 'none', silent: true, data: [
        {{yAxis: 0, lineStyle: {{color: '#9AA3B2', type: 'solid', width: 1}}, label: {{show: false}}}},
        {{xAxis: +TIP.toFixed(2), lineStyle: {{color: '{PURPLE}', type: 'dashed'}},
          label: {{formatter: 'turning point ' + TIP.toFixed(1), color: '{PURPLE}'}}}}]}},
      markPoint: {{symbol: 'circle', symbolSize: 14, silent: true,
        itemStyle: {{color: '{ORANGE}', borderColor: '#fff', borderWidth: 2}},
        data: [{{coord: [e, +eff(e).toFixed(3)]}}]}}}}]
  }});
  const v = eff(e);
  document.getElementById('txt').innerHTML = v > 0
    ? 'Where the elasticity is <b>' + e.toFixed(1) + '</b>, each restriction lifted goes along with house prices growing ' +
      '<b>' + f2(v) + ' percentage points</b> faster per year. Extra credit meets a fixed stock of houses, so prices rise.'
    : 'Where the elasticity is <b>' + e.toFixed(1) + '</b>, the effect on prices is <b>' + f2(v) + ' points</b>: ' +
      'builders can respond to the extra demand with new houses, so prices barely move.';
}}
document.getElementById('es').addEventListener('input', update);
update();
window.addEventListener('resize', () => chart.resize());
"""
    return _page(body, script)


