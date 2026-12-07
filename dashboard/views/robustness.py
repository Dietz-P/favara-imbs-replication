"""Robustness: researchers' choices, weak-signal-proof confidence sets, public house price data, verdict."""
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from common import (BLUE, GREY, ORANGE, TABLES, callout, footer, for_economists, load_csv, missing, mode_label,
                    next_page, page_header, section)

page_header("Robustness", "How much does the 0.14 depend on the researchers' choices?",
            "Every study involves choices. We changed them one at a time and checked whether the answer survives.")

rob = load_csv("robustness_results.csv")


def robustness_chart(r: pd.DataFrame, key: str):
    r = r.iloc[::-1].assign(lo=r["coef"] - 1.96 * r["se"], hi=r["coef"] + 1.96 * r["se"])
    r["Result"] = ((r["lo"] > 0) | (r["hi"] < 0)).map({True: "Clearly above or below zero",
                                                         False: "Could be zero"})
    fig = px.scatter(
        r, x="coef", y="label", color="Result",
        color_discrete_map={"Clearly above or below zero": BLUE, "Could be zero": ORANGE},
        error_x=r["hi"] - r["coef"], error_x_minus=r["coef"] - r["lo"],
        hover_data={"group": True, "coef": ":.3f", "se": ":.3f", "first_stage_F": ":.1f",
                    "nobs": ":,", "label": False, "Result": False},
        labels={"coef": "Effect of credit growth on house price growth", "label": "",
                "group": "What changes", "se": "± uncertainty", "first_stage_F": "Signal strength",
                "nobs": "County-years"},
    )
    paper = float(rob.loc[rob["group"] == "Original", "coef"].iloc[0])
    fig.add_vline(x=0, line_color="grey", line_width=1)
    fig.add_vline(x=paper, line_dash="dot", line_color=BLUE, line_width=1)
    fig.add_annotation(x=paper, y=1, yref="paper", text="Paper's estimate", showarrow=True, arrowhead=2,
                       ax=60, ay=-14, font=dict(color=BLUE, size=12), arrowcolor=BLUE)
    fig.add_annotation(x=0, y=1, yref="paper", text="No effect", showarrow=True, arrowhead=2,
                       ax=-50, ay=-14, font=dict(color="dimgrey", size=12), arrowcolor="grey")
    fig.update_traces(marker=dict(size=12))
    fig.update_yaxes(categoryorder="array", categoryarray=list(r["label"]))
    fig.update_layout(height=150 + 55 * len(r), margin=dict(l=0, r=0, t=34, b=0),
                      legend=dict(orientation="h", y=-0.25, title=""))
    st.plotly_chart(fig, width="stretch", key=key)


ROB_TAKEAWAY = {
    "How uncertainty is measured": "The rule change was decided state by state, so counties in the same state "
        "are not independent. Allowing for that leaves the estimate unchanged but almost doubles the margin of "
        "error: <b>zero can no longer be ruled out</b>.",
    "How counties are weighted": "The paper gives every <i>state</i> the same weight. If every <i>county</i> "
        "counts equally instead, the effect becomes <b>negative and clearly different from zero</b> (−0.034, "
        "plausible range −0.06 to −0.01). The signal is strong in this version (43), so this is no weak-signal "
        "accident: the positive answer rests on giving states with few counties a large weight.",
    "Which controls are used": "Dropping last year's price growth or all extra variables makes the effect "
        "<b>larger</b> (about 0.3), so the paper's choice is the cautious one.",
    "Which house price data": "With freely available FHFA prices the effect falls to <b>about 0.05</b> and "
        "could be zero. Moody's prices on the same counties give 0.17, so the data source matters, not just "
        "the sample (see below).",
}

section("One change at a time", "What happens if we make different choices?")
if rob is None:
    missing("scripts/03_robustness_checks.py")
else:
    groups = [g for g in rob["group"].unique() if g != "Original"]
    tabs = st.tabs(["All choices", *groups])
    with tabs[0]:
        robustness_chart(rob, "rob_all")
        callout("read", "HOW TO READ THIS CHART",
                "Each row changes one thing in the paper's calculation. The dot is the estimate, the line the "
                "range of plausible values (95%). <b>Orange</b> rows touch zero. Pick a tab to look at one "
                "choice at a time.")
    for tab, g in zip(tabs[1:], groups):
        with tab:
            robustness_chart(rob[rob["group"].isin(["Original", g])], f"rob_{g}")
            callout("look", "WHAT WE LEARN", ROB_TAKEAWAY.get(g, ""))
    for_economists(
        "All rows: 2SLS, credit measured by the number of loans (Table 5, column 1). 'Errors grouped by state' = "
        "standard errors clustered by state. 'Every county counts equally' = unweighted regression (first-stage "
        "F = 43, so not a weak-instrument problem). Dropping last year's price growth avoids Nickell bias from a "
        "lagged dependent variable with fixed effects, but omits price dynamics. FHFA rows: repeat-sales index on "
        "the 10,272 county-years where both indices exist."
    )

    # --- B: model switcher ----------------------------------------------------------------------------------
    section("Your turn", "Make one choice yourself and see what happens to the answer")
    base = rob[rob["group"] == "Original"].iloc[0]
    alts = rob[rob["group"] != "Original"]
    WHY = {
        "Errors grouped by state": "Counties in the same state share shocks, so we measure uncertainty state by state.",
        "Every county counts equally": "The paper gives every state the same weight; here each county counts once.",
        "Without last year's price growth": "Last year's price growth is left out of the calculation.",
        "Without any controls": "No extra variables (income, population, competition between banks).",
        "Public FHFA house prices": "Free house price data from the US housing agency instead of Moody's.",
        "Moody's, same counties as FHFA": "Moody's prices again, but only on the counties FHFA also covers.",
    }
    mode_label(True, "Pick a choice. The big number, the chart and the sentence update.")
    pick = st.segmented_control("Change one choice", list(alts["label"]), default=list(alts["label"])[0],
                                required=True, key="rob_pick")
    r = alts[alts["label"] == pick].iloc[0]
    lo, hi = r["coef"] - 1.96 * r["se"], r["coef"] + 1.96 * r["se"]
    blo, bhi = base["coef"] - 1.96 * base["se"], base["coef"] + 1.96 * base["se"]
    m1, m2, m3 = st.columns([1, 1, 2])
    m1.metric("Effect with this choice", f"{r['coef']:.3f}", delta=f"{r['coef'] - base['coef']:+.3f} vs. paper",
              delta_color="off", border=True)
    m2.metric("Signal strength", f"{r['first_stage_F']:.1f}", border=True,
              delta="strong (above 10)" if r["first_stage_F"] >= 10 else "weak (below 10)",
              delta_color="normal" if r["first_stage_F"] >= 10 else "inverse",
              help="How strongly the rule change moves lending (first-stage F). Below about 10 the answer can be "
                   "misleading.")
    with m3:
        st.markdown(f"**What changes:** {WHY.get(pick, '')}")
        if lo > 0:
            verdict = "The range of plausible values stays <b>above zero</b>: the paper's answer survives."
            kind = "look"
        elif hi < 0:
            verdict = "The whole range is <b>below zero</b>: more credit would have <i>lowered</i> prices."
            kind = "care"
        else:
            verdict = "The range of plausible values <b>includes zero</b>: we cannot rule out that credit had no effect."
            kind = "care"
        callout(kind, f"95% RANGE: {lo:.2f} TO {hi:.2f}", verdict)
    fig = go.Figure()
    for y, name, c, l_, h_, col in [(1, "Paper's choice", base["coef"], blo, bhi, BLUE),
                                     (0, pick, r["coef"], lo, hi, ORANGE if lo <= 0 <= hi or hi < 0 else BLUE)]:
        fig.add_trace(go.Scatter(x=[l_, h_], y=[y, y], mode="lines", line=dict(color=col, width=8), opacity=0.35,
                                 hoverinfo="skip", showlegend=False))
        fig.add_trace(go.Scatter(x=[c], y=[y], mode="markers+text", marker=dict(size=13, color=col),
                                 text=[f"{c:.3f}"], textposition="top center", showlegend=False,
                                 hovertemplate=f"{name}: {c:.3f}<br>range {l_:.3f} to {h_:.3f}<extra></extra>"))
    fig.add_vline(x=0, line_color="dimgrey", line_width=1)
    fig.add_annotation(x=0, y=1.55, text="No effect", showarrow=False, font=dict(size=11, color="dimgrey"))
    fig.update_layout(height=200, margin=dict(l=0, r=10, t=10, b=0),
                      xaxis=dict(range=[-0.15, 0.62], title="Effect of credit on house prices (95% range)"),
                      yaxis=dict(tickvals=[0, 1], ticktext=[pick, "Paper's choice"], range=[-0.6, 1.8]))
    st.plotly_chart(fig, width="stretch", key="rob_switch_chart")

# --- Confidence sets -------------------------------------------------------------------------------------
section("When the signal is weak", "A range of plausible values that does not rely on a strong signal")
c_chart, c_text = st.columns([3, 2])
with c_chart:
    cs = pd.DataFrame(TABLES["conf_sets"], columns=["measure", "method", "lo", "hi"])
    colors = {"Usual method (as in the paper)": BLUE, "Weak-signal-proof, county errors": GREY,
              "Weak-signal-proof, state errors": ORANGE}
    measures = list(dict.fromkeys(cs["measure"]))
    offsets = {m: o for m, o in zip(colors, [0.22, 0, -0.22])}
    fig = go.Figure()
    for method, g in cs.groupby("method", sort=False):
        xs, ys, hover = [], [], []
        for _, r in g.iterrows():
            y = measures.index(r["measure"]) + offsets[method]
            hi = min(r["hi"], 1.2)
            xs += [r["lo"], hi, None]
            ys += [y, y, None]
            txt = f"{r['measure']}: from {r['lo']:.2f} to {r['hi']:.2f}"
            hover += [txt, txt, None]
        fig.add_trace(go.Scatter(x=xs, y=ys, mode="lines", name=method, text=hover, hoverinfo="text",
                                 line=dict(color=colors[method], width=9)))
    fig.add_vline(x=0, line_color="grey", line_width=1)
    fig.add_vline(x=0.141, line_dash="dot", line_color=BLUE, line_width=1)
    for m, (_, r) in zip(measures, cs[cs["method"] == "Weak-signal-proof, state errors"].iterrows()):
        if r["hi"] > 1.2:
            fig.add_annotation(x=1.2, y=measures.index(m) - 0.22, text=f"→ {r['hi']:.2f}", showarrow=False,
                           font=dict(size=11, color=ORANGE), xanchor="left")
    fig.update_layout(height=360, margin=dict(l=0, r=40, t=10, b=0),
                      xaxis=dict(range=[-0.1, 1.2], title="Plausible values of the effect"),
                      yaxis=dict(tickvals=list(range(len(measures))), ticktext=measures, range=[-0.6, 2.6]),
                      legend=dict(orientation="h", y=-0.25))
    st.plotly_chart(fig, width="stretch")
with c_text:
    st.markdown(
        "The usual range of plausible values (blue) assumes the signal from the rule change is strong. "
        "A second method (grey and orange) stays honest even when the signal is weak.\n\n"
        "- With the paper's way of measuring uncertainty, it **excludes zero** (grey): good news for the paper.\n"
        "- Once counties in the same state may share shocks, it **includes zero** and stretches far to the "
        "right (orange). For the number of loans it has **no upper limit** at all."
    )
    callout("care", "WHAT THIS MEANS",
            "With the more honest way of measuring uncertainty, the data cannot tell a zero effect apart from "
            "a large one.")
for_economists(
    "95% Wald intervals (HAC) vs. Anderson–Rubin (1949) confidence sets, inverted over a grid up to 3.0, with HAC "
    "or state-clustered errors. AR sets are robust to weak instruments; with one instrument they can be unbounded."
)

# --- FHFA ------------------------------------------------------------------------------------------------
section("Our extension", "Does the result hold with house price data anyone can download?")
ext = pd.DataFrame({
    "measure": ["Number of loans", "Loan volume", "Loan to income ratio"] * 2,
    "data": ["Public FHFA prices"] * 3 + ["Moody's prices, same counties"] * 3,
    "coef": [0.054, 0.050, 0.045, 0.169, 0.155, 0.136],
    "se": [0.058, 0.052, 0.045, 0.092, 0.080, 0.072],
})
e_chart, e_text = st.columns([3, 2])
with e_chart:
    st.markdown("**Same counties, same years: swapping Moody's for public prices cuts the effect by about "
                "two thirds**")
    show_ci = st.toggle("Show 95% ranges", value=False, key="fhfa_ci")
    measures = list(dict.fromkeys(ext["measure"]))
    fig = go.Figure()
    for m in measures:
        f_, mo = ext[(ext["measure"] == m) & (ext["data"] == "Public FHFA prices")].iloc[0], \
            ext[(ext["measure"] == m) & (ext["data"] == "Moody's prices, same counties")].iloc[0]
        fig.add_trace(go.Scatter(x=[f_["coef"], mo["coef"]], y=[m, m], mode="lines",
                                 line=dict(color=GREY, width=3), hoverinfo="skip", showlegend=False))
    for data, color, pos in [("Public FHFA prices", ORANGE, "middle left"),
                             ("Moody's prices, same counties", BLUE, "middle right")]:
        g = ext[ext["data"] == data]
        fig.add_trace(go.Scatter(
            x=g["coef"], y=g["measure"], mode="markers+text", name=data, marker=dict(size=15, color=color),
            text=[f"  {v:.3f}  " for v in g["coef"]], textposition=pos, textfont=dict(color=color),
            error_x=dict(type="data", array=list(1.96 * g["se"]), color=color, thickness=1.2,
                         visible=show_ci),
            customdata=g["se"], hovertemplate="%{y}: %{x:.3f} (± %{customdata:.3f})<extra>" + data + "</extra>"))
    fig.add_vline(x=0, line_color="grey", line_width=1)
    fig.update_layout(height=300, margin=dict(l=0, r=0, t=10, b=0),
                      xaxis=dict(title="Effect of credit on house prices",
                                 range=[-0.08, 0.36] if show_ci else [-0.02, 0.24]),
                      yaxis=dict(autorange="reversed"), legend=dict(orientation="h", y=-0.28))
    st.plotly_chart(fig, width="stretch", key="fhfa_dumbbell")
with e_text:
    st.markdown(
        "The paper uses house prices from Moody's, which are not public. We re-ran the calculation with the "
        "free index of the US housing agency (FHFA), on exactly the same counties and years.\n\n"
        "The effect falls to about **a third** and could be zero. A plausible reason: Moody's tracks the "
        "**median** price of homes sold, FHFA follows the **same house** over repeated sales. If easier credit "
        "lets people buy *bigger* houses, the median rises even if no single house got more expensive."
    )
for_economists(
    "Extension table: 2SLS as in Table 5 with Δlog FHFA all-transactions county index (developmental) as outcome; "
    "first-stage F 5.5 / 5.9 / 4.9 on 10,272 county-years; Moody's on the same sample F 7.2 / 7.8 / 6.4. The "
    "difference (0.115) is not formally tested; treating the estimates as independent its SE is about 0.11."
)

section("Bottom line", "Our verdict")
with st.container(border=True):
    st.markdown(
        "**Convincing:** the rule change really did increase lending, and only by the banks it applied to, also "
        "with the more honest margins of error.\n\n"
        "**Less convincing:** the size of the effect on house prices. It is no longer clearly different from zero "
        "once counties in the same state may share shocks, it **turns negative** when every county counts equally "
        "(with a strong signal), and it shrinks with public house price data.\n\n"
        "**So:** the rule change clearly raised lending. Whether that extra lending raised house prices, and by "
        "how much, depends on choices the data cannot settle. 0.14 is one possible answer, not a precise number."
    )
next_page("views/exercises.py", "Practise with exam-style exercises")
footer()
