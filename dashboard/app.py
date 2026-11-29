"""
Streamlit website for PS4: "Credit Supply and the Price of Housing" (Favara & Imbs 2015).

PS4 requirements (Problem_Set_3_4.pdf, section 5):
  [x] paper summary box in non-technical language     -> section 1
  [x] intuitive headline for every section
  [x] >= 1 chart with dynamic functionality           -> section 2 (map + year slider)
  [x] >= 1 table                                       -> section 3 (regression results, toggle paper vs. ours)
  [x] second interactive chart                         -> section 3b (Figure 3, choose credit measure)
  [x] third interactive chart                          -> section 3c (robustness, choose what changes)
  [x] 3 exam-style questions below the charts          -> section 4
Hosted on Streamlit Community Cloud under a team pseudonym.

Data: only small aggregates in dashboard/data/ (written by scripts/01 and 02).
Run locally:  streamlit run dashboard/app.py
"""
from pathlib import Path

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

DATA = Path(__file__).resolve().parent / "data"
DEREG_FILE = DATA / "deregulation_state_year.csv"   # state_fips, year, dereg_index
REG_FILE = DATA / "regression_results.csv"          # table, column, coef_ours, coef_paper, se_ours, ...
IRF_FILE = DATA / "irf_house_prices.csv"            # series, horizon, coef, se (Figure 3)
ROB_FILE = DATA / "robustness_results.csv"          # label, group, coef, se, first_stage_F, nobs

FIPS_TO_ABBR = {
    "01": "AL", "02": "AK", "04": "AZ", "05": "AR", "06": "CA", "08": "CO", "09": "CT",
    "10": "DE", "11": "DC", "12": "FL", "13": "GA", "15": "HI", "16": "ID", "17": "IL",
    "18": "IN", "19": "IA", "20": "KS", "21": "KY", "22": "LA", "23": "ME", "24": "MD",
    "25": "MA", "26": "MI", "27": "MN", "28": "MS", "29": "MO", "30": "MT", "31": "NE",
    "32": "NV", "33": "NH", "34": "NJ", "35": "NM", "36": "NY", "37": "NC", "38": "ND",
    "39": "OH", "40": "OK", "41": "OR", "42": "PA", "44": "RI", "45": "SC", "46": "SD",
    "47": "TN", "48": "TX", "49": "UT", "50": "VT", "51": "VA", "53": "WA", "54": "WV",
    "55": "WI", "56": "WY",
}

st.set_page_config(page_title="Credit Supply & House Prices", layout="wide")


@st.cache_data
def load_dereg() -> pd.DataFrame | None:
    if not DEREG_FILE.exists():
        return None
    df = pd.read_csv(DEREG_FILE, dtype={"state_fips": str})
    df["state_fips"] = df["state_fips"].str.zfill(2)
    df["state"] = df["state_fips"].map(FIPS_TO_ABBR)
    return df


@st.cache_data
def load_regressions() -> pd.DataFrame | None:
    return pd.read_csv(REG_FILE) if REG_FILE.exists() else None


@st.cache_data
def load_irf() -> pd.DataFrame | None:
    return pd.read_csv(IRF_FILE) if IRF_FILE.exists() else None


@st.cache_data
def load_robustness() -> pd.DataFrame | None:
    return pd.read_csv(ROB_FILE) if ROB_FILE.exists() else None


# --- Header + 1. Summary box ------------------------------------------------
st.title("Does easier access to bank credit push up house prices?")
st.caption("Replication of Favara & Imbs (2015), American Economic Review")

with st.container(border=True):
    st.subheader("The paper in 30 seconds")
    st.markdown(
        "**Question:** Before 2006, US mortgage lending and house prices both boomed. Did more credit "
        "push prices up, or did rising prices simply make people borrow more?\n\n"
        "**Idea:** After 1994, US states removed their barriers to out-of-state banks at different times. "
        "This let commercial banks lend more in some states earlier than in others, for reasons unrelated "
        "to local housing markets. Other lenders were not affected, which gives a built-in placebo test.\n\n"
        "**Takeaway:** In the paper, 1 percent more credit growth raises house price growth by about "
        "0.14 percent. Our replication gets exactly the same number. But the effect becomes uncertain once "
        "we account for counties in the same state sharing shocks, and it shrinks with public house price data."
    )

# --- 2. Interactive map -----------------------------------------------------
st.header("Which states opened their doors to out-of-state banks, and when?")
dereg = load_dereg()
if dereg is None:
    st.info(f"Map data missing: run `scripts/01_data_cleaning.py` to create `{DEREG_FILE.name}`.")
else:
    year = st.slider("Year", min_value=1994, max_value=2005, value=1994, step=1)
    d = dereg[dereg["year"] == year]
    fig = px.choropleth(
        d, locations="state", locationmode="USA-states", scope="usa",
        color="dereg_index", range_color=(0, 4),
        color_continuous_scale="Blues",
        labels={"dereg_index": "Deregulation index (0–4)"},
        hover_name="state",
    )
    fig.update_layout(margin=dict(l=0, r=0, t=0, b=0), height=480)
    st.plotly_chart(fig, width="stretch")
    st.caption("Deregulation index = 4 minus the Rice & Strahan (2010) index: the number of the four "
               "interstate branching restrictions a state has lifted (0 = most restricted, 4 = fully open).")

# --- 3. Regression table ----------------------------------------------------
st.header("How much do house prices react to more credit?")
reg = load_regressions()
if reg is None:
    st.info("Results missing: run `scripts/02_iv_regression.py`.")
else:
    t5 = reg[reg["table"] == "Table 5"]
    show_paper = st.toggle("Compare with the published numbers", value=True)
    out = pd.DataFrame({
        "Credit measure": t5["column"].str.replace(r"^\(\d\) ", "", regex=True),
        "Effect (our replication)": t5["coef_ours"].round(3),
        "Std. error": t5["se_ours"].round(3),
    })
    if show_paper:
        out["Effect (paper)"] = t5["coef_paper"].round(3)
        out["Std. error (paper)"] = t5["se_paper"].round(3)
    out["Observations"] = t5["N_ours"].map("{:,}".format)
    st.dataframe(out, hide_index=True, width="stretch")
    st.caption("Reading example: 1 percent faster growth in mortgage lending, caused by deregulation, "
               "raises house price growth by about 0.12 to 0.14 percent in the same year.")

# --- 3b. Interactive impulse response (Figure 3) ------------------------------
st.header("How long does the effect on house prices last?")
irf = load_irf()
if irf is None:
    st.info("Results missing: run `scripts/02b_impulse_responses.py`.")
else:
    series = st.radio("Measure of credit", sorted(irf["series"].unique()), horizontal=True)
    e = irf[irf["series"] == series].sort_values("horizon")
    lo, hi = e["coef"] - 1.64 * e["se"], e["coef"] + 1.64 * e["se"]
    fig = go.Figure([
        go.Scatter(x=list(e["horizon"]) + list(e["horizon"])[::-1], y=list(hi) + list(lo)[::-1],
                   fill="toself", fillcolor="rgba(70,110,180,0.18)", line=dict(width=0),
                   hoverinfo="skip", name="90% confidence band"),
        go.Scatter(x=e["horizon"], y=e["coef"], mode="lines+markers", name="Effect",
                   line=dict(color="rgb(40,80,160)", width=2.5)),
    ])
    fig.add_hline(y=0, line_color="grey", line_width=1)
    fig.update_layout(xaxis_title="Years after the credit shock", yaxis_title="Effect on house price growth",
                      height=420, margin=dict(l=0, r=0, t=10, b=0), showlegend=False)
    st.plotly_chart(fig, width="stretch")
    st.caption("Replication of Figure 3 in Favara & Imbs (2015), local projections. "
               "The shaded band is the 90 percent confidence interval.")

# --- 3c. Robustness: how fragile is the 0.14? ---------------------------------
st.header("How much does the 0.14 depend on the researchers' choices?")
rob = load_robustness()
if rob is None:
    st.info("Results missing: run `scripts/03_robustness_checks.py`.")
else:
    groups = [g for g in rob["group"].unique() if g != "Original"]
    chosen = st.multiselect("Which choices do you want to change?", groups, default=groups)
    r = rob[rob["group"].isin(["Original", *chosen])].iloc[::-1]
    z = 1.96
    r = r.assign(lo=r["coef"] - z * r["se"], hi=r["coef"] + z * r["se"])
    r["significant"] = (r["lo"] > 0) | (r["hi"] < 0)
    r["Result"] = r["significant"].map({True: "Significant at 5%", False: "Not significant"})
    fig = px.scatter(
        r, x="coef", y="label", color="Result",
        color_discrete_map={"Significant at 5%": "rgb(40,80,160)", "Not significant": "rgb(200,90,60)"},
        error_x=r["hi"] - r["coef"], error_x_minus=r["coef"] - r["lo"],
        hover_data={"group": True, "coef": ":.3f", "se": ":.3f", "first_stage_F": ":.1f",
                    "nobs": ":,", "label": False, "Result": False},
        labels={"coef": "Effect of credit growth on house price growth", "label": "",
                "group": "What changes", "se": "Std. error", "first_stage_F": "First-stage F",
                "nobs": "Observations"},
    )
    fig.add_vline(x=0, line_color="grey", line_width=1)
    fig.add_vline(x=rob.loc[rob["group"] == "Original", "coef"].iloc[0],
                  line_dash="dot", line_color="rgb(40,80,160)", line_width=1)
    fig.update_traces(marker=dict(size=11))
    fig.update_yaxes(categoryorder="array", categoryarray=list(r["label"]))
    fig.update_layout(height=120 + 55 * len(r), margin=dict(l=0, r=0, t=10, b=0),
                      legend=dict(orientation="h", y=-0.2, title=""))
    st.plotly_chart(fig, width="stretch")
    st.caption("Each row changes one thing in the paper's specification (number of loans). Lines show 95 percent "
               "confidence intervals; the dotted line is the paper's estimate. Hover over a point for the "
               "first-stage F: below about 10, the instrument is weak and the estimate unreliable.")
    with st.container(border=True):
        st.markdown(
            "**What we learn:** The sign and size hold up when controls change, but two choices matter a lot. "
            "When errors may be correlated within a state (the deregulation shock is state-wide), the confidence "
            "interval includes zero. When every county counts equally instead of every state, the effect turns "
            "negative. With public FHFA house prices it falls to about 0.05."
        )

# --- 4. Exam-style questions ------------------------------------------------
st.header("Test yourself")
QUESTIONS = [  # getting harder from 1 to 3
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
        "β̂_IV = ρ/π (reduced form over first stage), the bias as a share of the estimate is δ/ρ = 0.3/1.03 ≈ 0.29, "
        "so the true elasticity would be about 0.141 × (1 − 0.29) ≈ 0.10 instead of 0.14. Controlling for income "
        "growth does not fully solve this, because income is itself affected by deregulation (a bad control).",
    ),
]
for q, a in QUESTIONS:
    st.markdown(f"**{q}**")
    with st.expander("Show answer"):
        st.markdown(a)
