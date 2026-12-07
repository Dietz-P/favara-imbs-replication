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
st.markdown("Three questions in the style of the course exam, getting harder. More on the "
            "[Exercises](/exercises) page.")
QUESTIONS = [
    (
        "Question 1: The IV estimate is 0.141 and the coefficient on last year's house price growth is 0.507. "
        "Interpret both numbers. What is the long-run effect of a permanent 1 percentage point increase in "
        "credit growth?",
        "Both variables are log changes, so 0.141 is an elasticity: if credit growth caused by deregulation is "
        "1 percentage point higher, house price growth is about 0.14 percentage points higher in the same year, "
        "holding the controls fixed. The 0.507 means price growth is persistent: half of this year's growth "
        "carries over to next year. With a permanent shock, the effect builds up to "
        "0.141 / (1 − 0.507) ≈ 0.29 in the long run (a geometric series).",
    ),
    (
        "Question 2: The deregulation index varies only by state and year, but the paper's standard errors only "
        "allow for correlation within a county over time. Why is this a problem, and what happens when we "
        "cluster by state?",
        "Counties in the same state receive the same deregulation shock and likely share other state-level "
        "shocks (labour market, state policy), so their errors are correlated. Ignoring this treats about 1,000 "
        "counties as independent pieces of information when the instrument really only has about 50 states "
        "of variation, so standard errors are too small (Bertrand, Duflo and Mullainathan, 2004). With state "
        "clusters the estimate stays 0.141, but the standard error rises from 0.069 to 0.129, so it is no "
        "longer significant. The first-stage F falls from 10.2 to 4.3, below the rule of thumb of 10, so the "
        "instrument becomes weak and Anderson–Rubin confidence sets, which include zero, are more reliable.",
    ),
    (
        "Question 3: Interstate branching also made credit cheaper for small firms (Rice and Strahan, 2010). "
        "Suppose this raises local incomes and housing demand directly, by δ > 0, with first stage π > 0. "
        "Derive the bias of the IV estimator and its direction. How large would it be if 0.3 of the 1.03 "
        "percentage point reduced-form effect came through this channel?",
        "This violates the exclusion restriction: deregulation D affects house prices not only through mortgage "
        "credit L, so δ·D ends up in the error term. Then plim β̂_IV = β + Cov(D, ε) / Cov(D, Δlog L) = β + δ/π. "
        "With δ > 0 and π > 0 the bias is upward, so the IV estimate overstates the effect of credit. Since "
        "β̂_IV = θ/π (reduced form θ over first stage π), the bias as a share of the estimate is δ/θ = 0.3/1.03 ≈ 0.29, "
        "so the true elasticity would be about 0.141 × (1 − 0.29) ≈ 0.10 instead of 0.14. Controlling for income "
        "growth does not fully solve this, because income is itself affected by deregulation (a bad control).",
    ),
]
for q, a in QUESTIONS:
    st.markdown(f"**{q}**")
    with st.expander("Show answer"):
        st.markdown(a)
next_page("views/robustness.py", "How robust is the answer?")
footer()
