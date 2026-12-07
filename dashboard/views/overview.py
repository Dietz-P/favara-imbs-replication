"""Overview: what the paper asks, how, what it finds, and the boom-and-bust context."""
import plotly.graph_objects as go
import streamlit as st

from common import (BLUE, ORANGE, PAPER_URL, PS3_REPO_URL, REPO_URL, beta_iv, callout, footer,
                    for_economists, load_csv, next_page, rob_value, section, table5)

b = beta_iv()
t5 = table5()
counties = int(t5.iloc[0]["counties_ours"]) if t5 is not None and len(t5) else 1018

st.markdown(f"""
<div class="hero">
  <span class="badge">AER 2015 · REPLICATION</span>
  <h1>Does easier access to bank credit push up house prices?</h1>
  <div class="sub">An interactive look at Favara &amp; Imbs, <i>Credit Supply and the Price of Housing</i>,
  redone with our own code.</div>
  <div class="bignums">
    <div><b>{counties:,}</b><span>US counties</span></div>
    <div><b>12</b><span>years, 1994–2005</span></div>
    <div><b>42</b><span>of 50 states opened up</span></div>
    <div><b>{b:.2f}</b><span>% faster price growth per 1% more credit</span></div>
  </div>
</div>""", unsafe_allow_html=True)
st.caption(f"[Paper]({PAPER_URL}) · [Code of this website]({REPO_URL}) · [Our replication package]({PS3_REPO_URL})")

# --- Summary box (PS4 requirement) -------------------------------------------------------------------
with st.container(border=True):
    st.subheader("The paper in 30 seconds")
    left, right = st.columns(2)
    with left:
        st.markdown(
            "**Question.** Before 2006, US mortgage lending and house prices both boomed. Did more credit "
            "push prices up, or did rising prices simply make people borrow more?\n\n"
            "**Data.** About 1,000 US counties from 1994 to 2005: how many new mortgages banks gave out, "
            "how much house prices changed, and how open each state was to banks from other states."
        )
    with right:
        st.markdown(
            "**Method.** After 1994, states removed their barriers to out-of-state banks at different times. "
            "So in some states banks could suddenly lend more, for reasons that had nothing to do with the "
            "local housing market. The paper compares how house prices moved when credit grew *because of* "
            "this rule change.\n\n"
            "**Result.** When credit grows 1 percent faster, house prices grow about **0.14 percent** faster. "
            "We get exactly the same number. But once we allow for the fact that counties in the same state "
            "are hit by the same shocks, we can no longer be sure the effect is not zero, and with public "
            "house price data it shrinks. If every county counts equally, it even turns negative."
        )
for_economists(
    "Panel IV (2SLS) with county and year fixed effects, US counties 1994–2005. Outcome: Δlog house price index "
    "(Moody's). Endogenous regressor: Δlog mortgage originations by commercial banks (HMDA). Instrument: lagged "
    "interstate branching deregulation index (4 minus Rice & Strahan, 2010). Controls: lagged house price growth, "
    "income, population and Herfindahl changes (current and lagged). Weighted by the inverse number of counties "
    "per state; HAC standard errors within county (Bartlett, bandwidth 3), as in the paper."
)

# --- Key numbers --------------------------------------------------------------------------------------
section("At a glance", "Four numbers that tell the story")
k1, k2, k3, k4 = st.columns(4)
if t5 is not None and len(t5):
    first = t5.iloc[0]
    k1.metric("Effect in the paper", f"{first['coef_paper']:.3f}", border=True,
              help="How much faster house prices grow (in %) when credit grows 1% faster. "
                   "Paper's Table 5, column 1.")
    k2.metric("Our replication", f"{first['coef_ours']:.3f}", border=True,
              delta=f"{first['coef_ours'] - first['coef_paper']:+.3f} vs. paper", delta_color="off",
              help="Same data and the same calculation, redone with our own code.")
se_state = rob_value("Errors grouped by state", "se")
fhfa_coef = rob_value("Public FHFA house prices", "coef")
if se_state is not None:
    k3.metric("Margin of error, state level", f"± {1.96 * se_state:.2f}", border=True,
              help="Range of plausible values once we allow counties in the same state to share shocks. "
                   "It is larger than the effect itself, so zero cannot be ruled out. "
                   f"(95% confidence interval, standard errors clustered by state: {se_state:.3f}.)")
if fhfa_coef is not None:
    k4.metric("With public house price data", f"{fhfa_coef:.3f}", border=True,
              help="The same calculation with freely available house prices (FHFA) instead of Moody's. "
                   "The effect is about a third as large and could be zero.")

# --- Context: boom and bust ---------------------------------------------------------------------------
section("Why this matters", "A boom, then the biggest housing bust in decades")
fhfa = load_csv("fhfa_state_year.csv")
c_text, c_chart = st.columns([1, 2])
with c_text:
    st.markdown(
        "In the years the paper studies, US house prices rose every single year. From 2006 the boom slowed, "
        "banks failed, the world slid into the 2008 financial crisis, and from 2009 prices fell.\n\n"
        "A big question since then: **was cheap and easy mortgage credit one of the causes of the boom?** If "
        "yes, rules on how much and to whom banks may lend are also tools to prevent the next bubble.\n\n"
        "The paper answers this question for 1994–2005, when no one yet knew how the story would end."
    )
with c_chart:
    if fhfa is None:
        st.info("Run `scripts/04_website_data.py` to create the house price data for this chart.")
    else:
        us = fhfa[fhfa["state"] == "US"].sort_values("year")
        colors = [ORANGE if v < 0 else BLUE for v in us["median_growth"]]
        fig = go.Figure(go.Bar(x=us["year"], y=us["median_growth"], marker_color=colors,
                               hovertemplate="%{x}: %{y:.1f}%<extra></extra>"))
        phases = [(1989.5, 1993.5, "Before<br>the 1994 law", "rgba(150,150,150,0.08)", "dimgrey"),
                  (1993.5, 2005.5, "<b>Paper's years:</b> states open up", "rgba(40,80,160,0.08)", BLUE),
                  (2005.5, 2008.5, "Growth<br>slows", "rgba(200,90,60,0.05)", ORANGE),
                  (2008.5, 2012.5, "Prices<br>fall", "rgba(200,90,60,0.12)", ORANGE)]
        for x0, x1, label, fill, color in phases:
            fig.add_vrect(x0=x0, x1=x1, fillcolor=fill, line_width=0, layer="below")
            fig.add_annotation(x=(x0 + x1) / 2, y=9.6, text=label, showarrow=False, yanchor="top",
                               font=dict(color=color, size=11))
        fig.update_layout(height=360, margin=dict(l=0, r=0, t=40, b=0), yaxis_title="House price growth, %",
                          yaxis_range=[-4.5, 10], showlegend=False,
                          title=dict(text="In the typical US county, house prices rose every year until 2008, "
                                          "then fell 2009–2012",
                                     font=dict(size=15), x=0, xanchor="left"))
        st.plotly_chart(fig, width="stretch")
        st.caption("Median yearly change of house prices across all US counties covered by the FHFA index "
                   "(public data, repeat sales). Our own calculation, `scripts/04_website_data.py`.")

# --- Guided tour --------------------------------------------------------------------------------------
section("Explore", "What you will find on this site")
cards = [
    ("views/policy.py", ":material/map:", "The policy",
     "Watch the states open up to out-of-state banks, year by year, next to their house prices."),
    ("views/method.py", ":material/account_tree:", "Method",
     "How to tell cause from effect, step by step, with a built-in reality check."),
    ("views/results.py", ":material/insights:", "Results",
     "The main table, how long the effect lasts, and two calculators to play with."),
    ("views/robustness.py", ":material/fact_check:", "Robustness",
     "How much the answer depends on the researchers' choices, and our verdict."),
    ("views/exercises.py", ":material/edit_note:", "Exercises",
     "Exam-style questions on this paper, with worked solutions."),
]
cols = st.columns(len(cards))
for col, (page, icon, title, text) in zip(cols, cards):
    with col.container(border=True, height="stretch"):
        st.page_link(page, label=title, icon=icon)
        st.caption(text)
callout("read", "HOW TO READ THIS SITE",
        "Every page starts with plain language. Grey boxes labelled <i>For economists</i> fold away the technical "
        "details. All numbers come from our own replication code; hover over any chart for exact values.")
next_page("views/policy.py", "The policy that changed bank lending")
footer()
