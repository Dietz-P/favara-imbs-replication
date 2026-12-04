"""Method: the identification strategy step by step, with self-critical questions as headlines."""
import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from charts import STATE_NAMES, mechanism
from common import (BLUE, GREY, ORANGE, TABLES, beta_iv, callout, footer, for_economists, load_csv, load_dereg,
                    missing, next_page, page_header, section)

page_header("Method", "How do you separate cause from effect?",
            "Credit and house prices rise together. This page shows, step by step, how the paper tries to find out "
            "which one drives the other, and where the argument could break.")

# --- Step 0 -------------------------------------------------------------------------------------------
section("Step 0", "Is it credit driving prices, or prices driving credit?")
st.markdown("Counties where mortgage lending grew fast also saw house prices grow fast. "
            "But two opposite stories fit that same picture:")
v1, v2 = st.columns(2)
v1.markdown('<div class="view a"><div class="t">Story 1 · Credit → prices</div>Easier loans let buyers bid '
            'more for the same houses, so prices go up.</div>', unsafe_allow_html=True)
v2.markdown('<div class="view b"><div class="t">Story 2 · Prices → credit</div>When prices rise, buyers need '
            'bigger loans and banks lend more against more valuable houses.</div>', unsafe_allow_html=True)
st.markdown("")
callout("read", "WHY IT MATTERS",
        "A simple comparison of lending and prices across counties gives an effect of only <b>0.005</b>, about "
        "30 times smaller than the paper's answer. It mixes both stories, plus any local boom that drives both, "
        "plus errors in how lending is measured. To isolate story 1 we need a reason for credit to grow that has "
        "nothing to do with the local housing market.")

# --- Why not compare states? ---------------------------------------------------------------------------
section("A first try", "Why not simply compare states that opened up with those that did not?")
dereg = load_dereg()
fhfa = load_csv("fhfa_state_year.csv")
s_chart, s_text = st.columns([3, 2])
with s_chart:
    if dereg is None or fhfa is None:
        missing("scripts/04_website_data.py")
    else:
        a = dereg.groupby("state")["dereg_index"].mean()
        p = fhfa[fhfa["year"].between(1994, 2005) & (fhfa["state"] != "US")].groupby("state")["median_growth"].mean()
        sc = pd.concat([a, p], axis=1).dropna().reset_index().rename(columns={"index": "state"})
        sc["name"] = sc["state"].map(STATE_NAMES)
        slope, intercept = np.polyfit(sc["dereg_index"], sc["median_growth"], 1)
        corr = sc["dereg_index"].corr(sc["median_growth"])
        fig = px.scatter(sc, x="dereg_index", y="median_growth", text="state", hover_name="name",
                         labels={"dereg_index": "Average restrictions lifted, 1994–2005",
                                 "median_growth": "Average house price growth, % per year"},
                         hover_data={"state": False, "dereg_index": ":.2f", "median_growth": ":.1f"})
        fig.update_traces(marker=dict(size=9, color=BLUE, opacity=0.7), textposition="top center",
                          textfont=dict(size=10, color="dimgrey"))
        xs = np.array([0, 3.4])
        fig.add_trace(go.Scatter(x=xs, y=intercept + slope * xs, mode="lines", hoverinfo="skip",
                                 line=dict(color=ORANGE, width=2, dash="dash"), showlegend=False))
        for st_, ax, ay in [("CA", 40, -20), ("IA", 40, 30)]:
            row = sc[sc["state"] == st_].iloc[0]
            fig.add_annotation(x=row["dereg_index"], y=row["median_growth"], ax=ax, ay=ay, arrowhead=2,
                               text=f"{row['name']}", font=dict(size=11, color=GREY), arrowcolor=GREY)
        fig.update_layout(height=380, margin=dict(l=0, r=0, t=10, b=0))
        st.plotly_chart(fig, width="stretch")
        st.caption(f"One dot per state. Dashed line: best straight-line fit (correlation {corr:.2f}). "
                   "House prices: FHFA, our calculation.")
with s_text:
    st.markdown(
        "Across states, opening up and house price growth **barely line up**. That does not mean credit does "
        "not matter: states differ in a hundred ways. California has little land to build on and a booming tech "
        "sector; Iowa has neither. Comparing them tells us about California and Iowa, not about credit.\n\n"
        "So the paper does two things instead:\n"
        "- it compares every county **with itself** over time, which removes everything that is fixed about a "
        "place (land, climate, coast);\n"
        "- it compares counties **in the same year**, which removes shocks that hit the whole country at once "
        "(for example lower interest rates)."
    )
    callout("look", "IN OTHER WORDS",
            "What is left is the question: <i>did lending and prices in a county grow faster than usual right "
            "after its state opened up, compared with counties in states that had not (yet)?</i>")
for_economists(
    "County fixed effects (within transformation) and year fixed effects; identification comes from the timing of "
    "state-level deregulation. The scatter is a between-state comparison of 1994–2005 averages, i.e. what county "
    "fixed effects remove."
)

# --- Recipe ---------------------------------------------------------------------------------------------
section("The plan", "The recipe in four steps")
with st.container(border=True):
    st.markdown(
        "1. Find something that changes how much banks lend *(the rule change, see [The policy](/policy))*,\n"
        "2. that is not itself caused by local house prices *(the timing check on the same page)*,\n"
        "3. and that can affect house prices **only through more lending** *(Step 3 below)*.\n"
        "4. Then look only at the part of credit growth that this something explains, and see whether house "
        "prices follow."
    )
for_economists(
    "This is the logic of an instrumental variable: (1) relevance, (2) exogeneity / as-good-as-random timing, "
    "(3) the exclusion restriction, (4) two-stage least squares."
)

# --- Step 2: placebo ------------------------------------------------------------------------------------
section("Step 1–2", "But does it work? Only the banks the rule applied to lent more")
placebo = load_csv("placebo_table2.csv")
pcol_chart, pcol_text = st.columns([2, 1])
with pcol_chart:
    if placebo is None:
        missing("scripts/03_robustness_checks.py")
    else:
        pl = placebo.assign(lo=placebo["coef"] - 1.96 * placebo["se"], hi=placebo["coef"] + 1.96 * placebo["se"],
                            lender=placebo["lender"].replace({"Placebo lenders": "Other lenders (not affected)"}))
        fig = px.bar(
            pl, x="measure", y="coef", color="lender", barmode="group",
            color_discrete_map={"Commercial banks": BLUE, "Other lenders (not affected)": GREY},
            error_y=pl["hi"] - pl["coef"], error_y_minus=pl["coef"] - pl["lo"],
            hover_data={"se": ":.3f", "nobs": ":,", "paper_coef": ":.3f", "measure": False, "lender": False},
            labels={"coef": "Extra lending growth per restriction lifted", "measure": "", "lender": "",
                    "se": "Std. error", "nobs": "County-years", "paper_coef": "Published value"},
        )
        fig.add_hline(y=0, line_color="grey", line_width=1)
        measures = list(pl["measure"].unique())
        cb = pl[pl["lender"] == "Commercial banks"]
        other = pl[pl["lender"] != "Commercial banks"]
        fig.add_annotation(x=measures[0], y=float(cb["hi"].iloc[0]), xshift=-38, ax=40, ay=-38,
                           text="Affected banks lend<br>~3 points faster", showarrow=True, arrowhead=2,
                           arrowcolor=BLUE, font=dict(color=BLUE, size=13), align="left")
        fig.add_annotation(x=measures[-1], y=float(other["hi"].iloc[-1]), xshift=38, ax=-10, ay=-60,
                           text="Unaffected lenders:<br>no reaction", showarrow=True, arrowhead=2,
                           arrowcolor="grey", font=dict(color="dimgrey", size=13))
        fig.update_layout(height=400, margin=dict(l=0, r=0, t=30, b=0),
                          legend=dict(orientation="h", y=1.12, title=""), yaxis_tickformat=".0%")
        st.plotly_chart(fig, width="stretch")
        st.caption("Thin lines: range of plausible values (95%). Hover over a bar for the published value.")
with pcol_text:
    st.markdown(
        "Only **commercial banks** were affected by the branching rules. Mortgage companies, savings "
        "institutions and credit unions were not.\n\n"
        "After each restriction is lifted, commercial banks' lending grows about **3 percentage points** "
        "faster. The other lenders do not react at all."
    )
    callout("read", "WHY THIS MATTERS",
            "It is a built-in <b>reality check</b>: if the rule change had simply happened during a local "
            "housing boom, <i>all</i> lenders would have lent more.")
for_economists(
    "Replication of Table 2 (first stage and placebo): fixed-effects regressions of Δlog lending on the lagged "
    "deregulation index, lagged dependent variable and controls, county and year fixed effects, unweighted, "
    "standard errors clustered by state. Placebo lenders: independent mortgage companies, thrifts, credit unions."
)

# --- Step 3: mechanism ----------------------------------------------------------------------------------
section("Step 3", "What if the rule change raised prices some other way?")
st.markdown(
    "The paper measures two things: how much faster **lending** grew per restriction lifted (Step 2), and how "
    f"much faster **prices** grew (about **{TABLES['reduced_form']['coef'] * 100:.0f} percentage point** per "
    "year). Dividing the second by the first gives the effect of credit on prices. That only works if the rule "
    "change raised prices **through lending alone**. The diagram shows this assumption; the slider shows what it "
    "is worth."
)
with st.container(border=True):
    st.iframe(mechanism(beta_iv()), height="content")
for_economists(
    "Piece 1 is the first stage (π), piece 2 the reduced form (ρ, paper's Table 4: 0.0103 per index point). "
    "The IV estimate is β = ρ/π (here obtained by 2SLS on the joint sample, weighted, which is why it cannot be "
    "computed by hand from Table 2 and Table 4). The 'through lending alone' condition is the exclusion "
    "restriction. If the policy also has a direct effect δ on prices, plim β̂_IV = β + δ/π, so with a share "
    "s = δ/ρ of the reduced form bypassing credit the true β is β̂_IV·(1 − s). This is what the slider computes; "
    "see Question 3 on the Results page."
)

# --- Signal strength ----------------------------------------------------------------------------------
section("Step 4", "Is the signal strong enough?")
f_chart, f_text = st.columns([3, 2])
with f_chart:
    fs = pd.DataFrame(list(TABLES["first_stage_F"].items()), columns=["spec", "F"])
    fs["ok"] = np.where(fs["F"] >= 10, "Strong enough", "Too weak")
    fig = px.bar(fs.sort_values("F"), x="F", y="spec", orientation="h", color="ok", text="F",
                 color_discrete_map={"Strong enough": BLUE, "Too weak": ORANGE},
                 labels={"F": "Signal strength", "spec": "", "ok": ""})
    fig.add_vline(x=10, line_dash="dash", line_color="dimgrey")
    fig.add_annotation(x=10, y=1.06, yref="paper", text="Rule of thumb: 10", showarrow=False,
                       font=dict(size=12, color="dimgrey"), xanchor="left")
    fig.update_traces(texttemplate="%{text:.1f}", textposition="outside", cliponaxis=False)
    fig.update_layout(height=300, margin=dict(l=0, r=30, t=30, b=0), legend=dict(orientation="h", y=-0.25))
    st.plotly_chart(fig, width="stretch")
with f_text:
    st.markdown(
        "The rule change only helps if it moves lending **clearly**. If it moves lending just a little, the "
        "division in Step 3 divides by a number close to zero, and small errors blow up.\n\n"
        "In the paper's own calculation the signal is just at the usual threshold of 10. Once we account for "
        "counties in the same state sharing shocks, it falls to **4.3**: too weak to trust the usual margins of "
        "error. The Robustness page shows a method that still works with a weak signal."
    )
for_economists(
    "Signal strength = first-stage F statistic of the excluded instrument, computed with the same standard errors "
    "as the row (HAC within county, or clustered by state). Rule of thumb F > 10 (Staiger & Stock 1997; Stock, Wright & Yogo 2002). With a weak instrument "
    "2SLS is biased towards OLS and Wald intervals have poor coverage; Anderson–Rubin sets remain valid."
)
next_page("views/results.py", "What the paper finds")
footer()
