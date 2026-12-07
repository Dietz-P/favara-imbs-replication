"""Results: main table, simple vs. IV comparison, effect over time, two calculators, exam-style questions."""
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from charts import impulse_responses, long_run, supply_explorer
from common import (BLUE, GREY, ORANGE, TABLES, beta_iv, callout, footer, for_economists, load_csv, missing,
                    mode_label, next_page, page_header, section, stars, table5)

page_header("Results", "How much do house prices react to more credit?",
            "The main number, how long the effect lasts, how it builds up over the years, and where it is "
            "strongest.")

# --- Table 5 (PS4 requirement: >= 1 table) ---------------------------------------------------------------
section("Main result", "The answer in one table")
t5 = table5()
if t5 is None:
    missing("scripts/02_iv_regression.py")
else:
    names = t5["column"].str.replace(r"^\(\d\) ", "", regex=True).tolist()
    t_static, t_live = st.columns([5, 6], gap="large")
    with t_static:
        mode_label(False, "Our replication of the paper's Table 5, laid out as in the paper.")
        cells = {n: [f"{c:.3f}{stars(c, s)}", f"({s:.3f})", f"{f:.1f}", f"{int(n_):,}"]
                 for n, c, s, f, n_ in zip(names, t5["coef_ours"], t5["se_ours"], t5["F_ours"], t5["N_ours"])}
        static_tab = pd.DataFrame(cells, index=["Effect of credit growth", "", "Signal strength (F)",
                                                "County-years"])
        st.table(static_tab)
        st.caption("Standard errors in parentheses. * p < 0.1, ** p < 0.05, *** p < 0.01.")
    with t_live:
        mode_label(True, "Same numbers. Pick how sure you want to be and compare with the published values.")
        level = st.segmented_control("How sure do you want to be?", ["90%", "95%", "99%"], default="95%",
                                     required=True, key="t5_level")
        z = {"90%": 1.645, "95%": 1.96, "99%": 2.576}[level]
        fig = go.Figure()
        for i, (n, c, s, cp) in enumerate(zip(names, t5["coef_ours"], t5["se_ours"], t5["coef_paper"])):
            lo, hi = c - z * s, c + z * s
            col = BLUE if lo > 0 else ORANGE
            fig.add_trace(go.Scatter(x=[lo, hi], y=[n, n], mode="lines", line=dict(color=col, width=7),
                                     opacity=0.35, hoverinfo="skip", showlegend=False))
            fig.add_trace(go.Scatter(x=[cp, c], y=[n, n], mode="lines", line=dict(color=GREY, width=1.5),
                                     hoverinfo="skip", showlegend=False))
            fig.add_trace(go.Scatter(x=[cp], y=[n], mode="markers", name="Published value",
                                     marker=dict(size=11, color="white", line=dict(color=GREY, width=2)),
                                     showlegend=i == 0, hovertemplate=f"Paper: {cp:.3f}<extra></extra>"))
            fig.add_trace(go.Scatter(x=[c], y=[n], mode="markers", name="Our replication",
                                     marker=dict(size=11, color=col), showlegend=i == 0,
                                     hovertemplate=f"Ours: {c:.3f}<br>{level} range: {lo:.3f} to {hi:.3f}"
                                                   "<extra></extra>"))
        fig.add_vline(x=0, line_color="dimgrey", line_width=1)
        fig.update_layout(height=290, margin=dict(l=0, r=10, t=10, b=0), xaxis_range=[-0.06, 0.34],
                          xaxis_title=f"Effect of credit on house prices, {level} range of plausible values",
                          yaxis=dict(autorange="reversed"), legend=dict(orientation="h", y=-0.35))
        st.plotly_chart(fig, width="stretch")
        crosses = [n for n, c, s in zip(names, t5["coef_ours"], t5["se_ours"]) if c - z * s <= 0]
        if crosses:
            callout("care", f"AT {level}",
                    f"The range now includes zero for <b>{', '.join(crosses)}</b>: if you want to be this sure, "
                    "the data cannot rule out that credit had no effect.")
        else:
            callout("look", f"AT {level}",
                    "All three ranges stay above zero. Now try 99%. The published values (white dots) sit almost "
                    "exactly on ours.")
    ecol1, ecol2 = st.columns(2)
    with ecol1:
        callout("read", "IN PLAIN ENGLISH",
                "When mortgage lending grows 1 percent faster because of the rule change, house prices grow "
                "about <b>0.12 to 0.14 percent</b> faster in the same year. All three ways of measuring credit "
                "give a similar answer, and our numbers match the published ones.")
    with ecol2:
        callout("read", "WHAT DOES “± UNCERTAINTY” MEAN?",
                "Roughly: the true effect is likely within two of these steps of the estimate. For 0.141 ± 0.069 "
                "that is about 0.005 to 0.28, so the effect is positive, but its size is quite uncertain.")
    for_economists(
        "Replication of Table 5: 2SLS with county and year fixed effects, weighted by the inverse number of "
        "counties per state. '± uncertainty' = HAC standard errors within county (Bartlett kernel, bandwidth 3), "
        "as in the paper. 'Signal strength' = first-stage F statistic (rule of thumb: F > 10)."
    )

# --- Simple vs. IV ------------------------------------------------------------------------------------------
section("A surprise", "The careful answer is 30 times larger than the simple one")
o_chart, o_text = st.columns([2, 3])
with o_chart:
    b = beta_iv()
    ols = TABLES["ols"]["coef"]
    fig = go.Figure(go.Bar(x=["Simple comparison", "Using the rule change"], y=[ols, b],
                           marker_color=[GREY, BLUE], text=[f"{ols:.3f}", f"{b:.3f}"], textposition="outside",
                           error_y=dict(type="data", array=[1.96 * TABLES["ols"]["se"], 1.96 * 0.069],
                                        color="dimgrey", thickness=1.2)))
    fig.update_layout(height=320, margin=dict(l=0, r=0, t=20, b=0), yaxis_title="Effect of credit on prices",
                      yaxis_range=[0, 0.32])
    st.plotly_chart(fig, width="stretch")
with o_text:
    st.markdown(
        "If you simply compare counties where lending grew faster with those where it grew slower, you find "
        "almost **no** link (0.005). Using only the credit growth caused by the rule change gives **0.141**.\n\n"
        "Story 2 from the Method page (prices driving credit) would make the simple number too *large*, not too "
        "small. So something else must pull it down. Three candidates:"
    )
    st.markdown(
        "- **Noisy lending data.** Random errors in measured lending dilute the simple comparison towards zero.\n"
        "- **Different counties, different effects.** The rule change mostly moves credit in some counties; the "
        "careful answer describes *those* counties.\n"
        "- **A broken assumption.** If the rule change also raised prices some other way (Method, Step 3), the "
        "careful answer is too large."
    )
for_economists(
    "OLS 0.005 (SE 0.001) vs. 2SLS 0.141 (SE 0.069), same sample. Weak-instrument bias pushes 2SLS towards OLS, so "
    "it cannot explain the gap. Candidates: attenuation from measurement error in HMDA credit, LATE for compliers, "
    "or a violated exclusion restriction (upward bias δ/π)."
)

# --- IRF ----------------------------------------------------------------------------------------------------
@st.cache_resource
def static_irf(df: pd.DataFrame):
    """Paper-style Figure 3: black line, dashed 90% bands, no interaction."""
    fig, axes = plt.subplots(1, 3, figsize=(11, 2.9), sharey=True)
    for ax, name in zip(axes, ["Number of loans", "Loan volume", "Loan to income ratio"]):
        d = df[df["series"] == name].sort_values("horizon")
        ax.plot(d["horizon"], d["coef"], color="black", lw=1.6)
        ax.plot(d["horizon"], d["coef"] + 1.645 * d["se"], color="black", lw=0.9, ls="--")
        ax.plot(d["horizon"], d["coef"] - 1.645 * d["se"], color="black", lw=0.9, ls="--")
        ax.axhline(0, color="grey", lw=0.8)
        ax.set_title(name, fontsize=10)
        ax.set_xlabel("Years after credit grows faster", fontsize=8.5)
        ax.tick_params(labelsize=8)
        for side in ("top", "right"):
            ax.spines[side].set_visible(False)
    axes[0].set_ylabel("Effect on house prices", fontsize=8.5)
    fig.tight_layout()
    return fig


section("Over time", "How long does the effect on house prices last?")
irf = load_csv("irf_house_prices.csv")
if irf is None:
    missing("scripts/02b_impulse_responses.py")
else:
    mode_label(False, "The paper's Figure 3 as it would look in print: three panels, one for each way of "
                      "measuring credit.")
    st.pyplot(static_irf(irf), width="stretch")
    mode_label(True, "Exactly the same numbers. What the print version cannot do: read off any year in all three "
                     "panels at once.")
    callout("look", "WHAT TO LOOK FOR",
            "Each panel uses a different way of measuring credit. Hover over a year in any panel: the dashed line "
            "and the numbers above <b>all three</b> panels jump to that year. The effect is strongest about "
            "two years after lending grows faster and fades afterwards.")
    with st.container(border=True):
        st.iframe(impulse_responses(irf), height="content")
    st.caption("Line: how strongly house prices react 0 to 8 years after lending grows faster. "
               "Shaded band: range of plausible values (90%), as in the paper's Figure 3.")
    callout("care", "READ THE BAND WITH CARE",
            "Like the paper, this chart treats every county as independent, although counties in the same state "
            "were hit by the same rule change. Taking this into account roughly doubles the uncertainty "
            "(Robustness page), so the true band is likely wider than shown here.")
    for_economists(
        "Replication of Figure 3: local projections (Jordà, 2005), i.e. the 2SLS coefficient on instrumented "
        "credit growth for house price growth h = 0,…,8 years ahead. Bands: 90% confidence intervals with "
        "heteroskedasticity-robust standard errors, as in the authors' code (no state clustering)."
    )

# --- Long-run calculator ------------------------------------------------------------------------------------
section("Build-up", "Price growth has momentum: what does that mean for a credit push?")
st.markdown(
    "In the paper's main equation, this year's price growth depends on this year's credit growth (0.141) and on "
    f"**last year's price growth** ({TABLES['lagged_price']['coef']:.3f}). So about half of any extra price "
    "growth carries over into the next year. The calculator follows a credit push through time."
)
with st.container(border=True):
    st.iframe(long_run(beta_iv(), TABLES["lagged_price"]["coef"]), height="content")
for_economists(
    "Δp_t = β Δc_t + ρ Δp_{t−1} with β = 0.141, ρ = 0.507 (Table 5, col. 1). One-off shock: Δp_t = β c ρ^t, "
    "cumulative level effect → β c / (1 − ρ). Permanent shock: Δp_t → β c / (1 − ρ) ≈ 0.29 c per year. This uses "
    "the paper's single-equation model only; Figure 3 (above) estimates the dynamics directly and peaks later, "
    "and ρ may be biased downward with county fixed effects in a short panel (Nickell bias)."
)

# --- Supply elasticity ---------------------------------------------------------------------------------------
section("Where it bites", "Does more credit raise prices everywhere?")
st.markdown(
    "Extra credit means more buyers. Whether that raises **prices** depends on whether **builders** can respond. "
    "Where land is scarce (coasts, mountains, strict zoning), the same number of houses meets more demand. "
    "Where land is plentiful, new houses are built instead. The paper tests this with a measure of how easily "
    "new housing can be built in each area (Saiz, 2010)."
)
ri = TABLES["rf_interaction"]
with st.container(border=True):
    st.iframe(supply_explorer(ri["dereg"], ri["inter"]), height="content")
callout("care", "TWO CAVEATS",
        "This is the direct link from the rule change to prices (no division by credit), without extra control "
        "variables, and the straight line is an approximation: beyond the turning point it predicts slightly "
        "<i>falling</i> prices, which should be read as “no effect”. When we instead split counties at the median "
        f"and estimate the full model, the effect is {TABLES['inelastic']['coef']:.3f} where building is hard and "
        f"{TABLES['elastic']['coef']:.3f} where it is easy: the expected order, but both too uncertain to be sure.")
for_economists(
    f"Reduced form with interaction (Table 4, col. 2): Δlog P = {ri['dereg']:.4f} ({ri['dereg_se']:.4f}) · D "
    f"{ri['inter']:.4f} ({ri['inter_se']:.4f}) · D × elasticity, county and year FE, no controls, "
    f"N = {ri['nobs']:,}. Turning point = {ri['dereg']:.4f} / {-ri['inter']:.4f} ≈ {ri['dereg'] / -ri['inter']:.1f}. "
    "Uncertainty of the line is not shown because the covariance of the two coefficients is not in our output."
)

# --- Exam-style questions (PS4 requirement: below the charts) ---------------------------------------------
section("Exam practice", "Test yourself")
st.markdown("Three questions in the format of the course's mock exam: points per part, sub-questions that get "
            "harder, and answers that need no calculator. Try each part before you open the answer. More on the "
            "[Exercises](/exercises) page.")
with st.container(border=True):
    st.markdown(
        "**Setting.** Favara and Imbs (2015) estimate, for US counties *c* in states *s* and years *t* = 1994–2005,")
    st.latex(r"\Delta \log P_{ct} = \beta\,\Delta \log L_{ct} + \rho\,\Delta \log P_{c,t-1} + X_{ct}'\gamma "
             r"+ \alpha_c + \delta_t + \varepsilon_{ct}")
    st.markdown(
        "where *P* is the house price index, *L* the number of new mortgages from commercial banks and *X* "
        "controls (income, population, bank concentration). Credit growth is instrumented with *D*<sub>s,t−1</sub>, "
        "the number of restrictions on out-of-state banks that state *s* had lifted by the previous year (0 to 4). "
        "Standard errors in parentheses.", unsafe_allow_html=True)
    st.table(pd.DataFrame({
        "(1) Paper's specification": ["0.141**", "(0.069)", "0.507***", "(0.029)", "county", "states equal",
                                      "10.2", "11,107"],
        "(2) Errors grouped by state": ["0.141", "(0.129)", "", "", "state", "states equal", "4.3", "11,107"],
        "(3) Every county counts equally": ["−0.034**", "(0.014)", "", "", "county", "counties equal", "43.1",
                                            "11,107"],
        "(4) Simple comparison (OLS)": ["0.005***", "(0.001)", "", "", "county", "states equal", "–", "11,107"],
    }, index=["Δlog L (credit growth)", "", "Δlog P, last year", " ", "Errors grouped by", "Weights",
              "First-stage F", "County-years"]))
    st.caption("All columns include county and year fixed effects and the controls X. * p < 0.1, ** p < 0.05, "
               "*** p < 0.01. Our replication; columns (2) and (3) change one choice each.")

EXAM = [
    ("Question 1 [10 points]: Reading the results", [
        ("(a) [3 points] Interpret the coefficient 0.141 in column (1). Is it statistically significant at the "
         "5% level? Is it economically significant?",
         "Both variables are log changes, so 0.141 is an elasticity: if credit growth that is caused by the rule "
         "change is 1 percentage point higher, house price growth is about 0.14 percentage points higher in the "
         "same year, holding the controls fixed. The t-statistic is 0.141 / 0.069 ≈ 2.0, just above 1.96, so it "
         "is significant at 5%, but only barely. Economically: a credit boom of 10 percentage points raises price "
         "growth by about 1.4 points, which is sizeable compared with typical yearly price growth of about 4% in "
         "these years (median US county, FHFA data 1994–2005)."),
        ("(b) [3 points] Interpret the coefficient 0.507 on last year's price growth. What is the long-run effect "
         "on house price growth of a permanent 1 percentage point increase in credit growth?",
         "Price growth is persistent: about half of last year's growth carries over into this year. A permanent "
         "shock therefore keeps adding up: 0.141 · (1 + 0.507 + 0.507² + …) = 0.141 / (1 − 0.507) ≈ 0.141 / 0.5 "
         "≈ 0.28 (exactly 0.29). The long-run effect is about twice the short-run effect."),
        ("(c) [4 points] Column (4) gives 0.005, about 30 times smaller than the IV estimate. Many people "
         "expect the OLS estimate to be too large here, because rising prices also make people borrow more. "
         "Explain why this reverse causality cannot explain the pattern, and give one reason that can.",
         "Reverse causality (prices → credit) creates a positive correlation between Δlog L and ε, so OLS would "
         "be biased upward, i.e. OLS should be larger than IV. We see the opposite, so something else must "
         "dominate. Candidates: (i) measurement error in credit growth biases OLS towards zero (attenuation); "
         "(ii) IV measures the effect only for counties whose lending reacted to the rule change (a local average "
         "treatment effect), which can be larger than the average effect; (iii) a violated exclusion restriction "
         "would push the IV estimate up (see Question 3)."),
    ]),
    ("Question 2 [12 points]: How sure can we be?", [
        ("(a) [4 points] The instrument varies only by state and year, but in column (1) the errors are only "
         "grouped by county. Why is this a problem? In which direction would you expect the standard error to "
         "change if errors are grouped by state?",
         "Counties in the same state get exactly the same rule change and probably share other state-level "
         "shocks (labour market, state policy), so their errors are correlated. Grouping only by county treats "
         "about 1,000 counties as independent, while the instrument really has about 50 states of variation. "
         "The standard error is therefore too small; grouping by state should make it larger. Column (2) shows "
         "this: 0.069 becomes 0.129."),
        ("(b) [3 points] True, False or Uncertain, with a brief explanation: \"Column (2) gives exactly the same "
         "coefficient as column (1), so the paper's conclusion does not change.\"",
         "False. The point estimate is the same, but the t-statistic falls to 0.141 / 0.129 ≈ 1.1, so the effect "
         "is no longer significantly different from zero. In addition, the first-stage F falls to 4.3, so the "
         "instrument is weak (next part)."),
        ("(c) [2 points] True, False or Uncertain, with a brief explanation: \"The first-stage F in column (2) "
         "is below 10, but since we only care about the point estimate and not the standard error, a weak "
         "instrument is not a problem.\"",
         "False. With a weak instrument, 2SLS is biased towards OLS (here 0.005) even in large samples, and its "
         "distribution is far from normal, so both the point estimate and the usual standard errors are "
         "unreliable."),
        ("(d) [3 points] A weak-instrument-robust (Anderson–Rubin) 95% confidence set with errors grouped by "
         "state runs from −0.03 to 3.00, where 3.00 is the end of the grid we searched. What do you conclude?",
         "The set contains zero, so we cannot reject that credit had no effect on prices, and it has no upper "
         "limit within the grid, so very large effects cannot be ruled out either. Once the state structure "
         "of the instrument is taken into account, the data are almost uninformative about the size of β."),
    ]),
    ("Question 3 [14 points]: Is the instrument valid?", [
        ("(a) [3 points] State the two conditions the instrument D must satisfy. Which of them can you check "
         "with data, and how?",
         "Relevance: D must move credit growth, Cov(D, Δlog L) ≠ 0. This can be checked with the first-stage "
         "regression (F-statistic). Exogeneity / exclusion: D may affect house prices only through credit, "
         "Cov(D, ε) = 0. This cannot be tested directly; one can only make it plausible, e.g. by showing that "
         "future rule changes do not predict today's prices (no anticipation)."),
        ("(b) [5 points] Lifting the restrictions also made credit cheaper for small firms (Rice and Strahan, "
         "2010). Suppose this raises local income and housing demand directly, so that D enters the price "
         "equation with a coefficient δ > 0. With first stage π > 0, derive the probability limit of the IV "
         "estimator and sign the bias. If 30% of the reduced-form effect of D on prices came through this "
         "channel, what would the true β be approximately?",
         "The error now contains δ·D, so plim β̂_IV = β + Cov(D, ε)/Cov(D, Δlog L) = β + δ/π. With δ > 0 and "
         "π > 0 the bias is upward: the IV estimate overstates the effect of credit. Because β̂_IV = θ/π "
         "(reduced form over first stage), the bias as a share of the estimate is δ/θ = 0.3, so the true β is "
         "about 0.7 · 0.14 ≈ 0.10. Adding income growth as a control does not fully fix this, because income is "
         "itself affected by D (a bad control)."),
        ("(c) [3 points] Column (3) gives every county the same weight instead of every state, and the estimate "
         "turns negative (−0.034), with a strong first stage (F = 43). How can the weighting change the sign?",
         "If the effect differs across states, each weighting estimates a different weighted average of those "
         "effects. The paper's weights give states with few counties a lot of influence; equal county weights "
         "let states with many counties dominate. A sign flip means the positive effect comes from the "
         "first group. Since F = 43, this is not a weak-instrument artefact."),
        ("(d) [3 points] Which are your preferred results? Why?",
         "There is no single right answer; the argument counts. A good answer: the instrument varies by state, so "
         "errors should be grouped by state (column 2) and inference should rely on weak-instrument-robust sets. "
         "With that, the effect of the rule change on lending is clear, but its effect on house prices is not "
         "precisely estimated, and it is sensitive to the weighting (column 3). So 0.14 is one plausible value, "
         "not a robust finding."),
    ]),
]
for title, parts in EXAM:
    with st.container(border=True):
        st.markdown(f"#### {title}")
        for q, a in parts:
            st.markdown(q)
            with st.expander("Show answer"):
                st.markdown(a)
next_page("views/robustness.py", "How robust is the answer?")
footer()
