"""
Streamlit website for PS4: "Credit Supply and the Price of Housing" (Favara & Imbs 2015).

PS4 minimum requirements (TA slides, 28 Oct 2026) and where they are met:
  [x] paper summary in a highlight box: question, data/method, main result  -> section 1
  [x] intuitive headline for every section (plain-language questions)
  [x] >= 1 results table                                                  -> section 4 (Table 5)
  [x] >= 1 chart with interactivity                                       -> map (slider), placebo (hover),
                                                                             impulse response (radio), robustness (multiselect)
  [x] effective layout: sections, columns, containers                     -> key-number row, two-column blocks
  [x] 3 exam-style questions below the charts                             -> section 7
Hosted on Streamlit Community Cloud, deployed from the GitHub repository.

Data: only small aggregates in dashboard/data/, written by scripts/01, 02, 02b and 03.
Run locally:  streamlit run dashboard/app.py
"""
from pathlib import Path

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

DATA = Path(__file__).resolve().parent / "data"
DEREG_FILE = DATA / "deregulation_state_year.csv"   # state_fips, year, dereg_index            (scripts/01)
REG_FILE = DATA / "regression_results.csv"          # Table 4 and Table 5, ours vs. paper       (scripts/02)
IRF_FILE = DATA / "irf_house_prices.csv"            # Figure 3, local projections              (scripts/02b)
ROB_FILE = DATA / "robustness_results.csv"          # IV estimate under alternative choices    (scripts/03)
PLACEBO_FILE = DATA / "placebo_table2.csv"          # Table 2, commercial banks vs. placebo    (scripts/03)

REPO_URL = "https://github.com/Dietz-P/favara-imbs-replication"          # website repo (fork, PS4)
PS3_REPO_URL = "https://github.com/Duki-cybar/favara-imbs-replication"   # original replication package (PS3)
PAPER_URL = "https://doi.org/10.1257/aer.20121416"
PACKAGE_URL = "https://doi.org/10.3886/E112894V1"

BLUE = "rgb(40,80,160)"
ORANGE = "rgb(200,90,60)"
GREY = "rgb(150,150,150)"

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


# --- Data loading -----------------------------------------------------------------------------
@st.cache_data
def load_csv(path: Path, **kwargs) -> pd.DataFrame | None:
    return pd.read_csv(path, **kwargs) if path.exists() else None


def load_dereg() -> pd.DataFrame | None:
    df = load_csv(DEREG_FILE, dtype={"state_fips": str})
    if df is None:
        return None
    df = df.copy()
    df["state_fips"] = df["state_fips"].str.zfill(2)
    df["state"] = df["state_fips"].map(FIPS_TO_ABBR)
    return df


dereg = load_dereg()
reg = load_csv(REG_FILE)
irf = load_csv(IRF_FILE)
rob = load_csv(ROB_FILE)
placebo = load_csv(PLACEBO_FILE)


def rob_value(label: str, col: str) -> float | None:
    """One number from the robustness file, or None if the file/row is missing."""
    if rob is None:
        return None
    row = rob[rob["label"] == label]
    return float(row[col].iloc[0]) if len(row) else None


def missing(script: str):
    st.info(f"Results missing: run `{script}` (or `python run_all.py`) to create the data for this section.")


# --- Header + 1. Summary box ----------------------------------------------------------------------
st.title("Does easier access to bank credit push up house prices?")
st.caption(f"Replication of Favara & Imbs (2015), *American Economic Review* 105(3) · "
           f"[Paper]({PAPER_URL}) · [Our code on GitHub]({REPO_URL})")

with st.container(border=True):
    st.subheader("The paper in 30 seconds")
    left, right = st.columns(2)
    with left:
        st.markdown(
            "**Question.** Before 2006, US mortgage lending and house prices both boomed. Did more credit "
            "push prices up, or did rising prices simply make people borrow more?\n\n"
            "**Data.** About 1,000 US counties from 1994 to 2005: new mortgages from the public HMDA records, "
            "house prices from Moody's, and an index of how open each state was to banks from other states."
        )
    with right:
        st.markdown(
            "**Method.** After 1994, states removed their barriers to out-of-state banks at different times. "
            "This gives commercial banks more room to lend in some states earlier than in others. The paper "
            "uses this as an *instrument*: it compares how prices move when credit grows *because of* "
            "deregulation, holding each county's and each year's average fixed (2SLS with fixed effects).\n\n"
            "**Result.** 1 percent more credit growth raises house price growth by about **0.14 percent**. "
            "We get exactly the same number, but the effect becomes uncertain once we take into account "
            "that counties in the same state share shocks, and it shrinks with public house price data."
        )

# --- 2. Key numbers ---------------------------------------------------------------------------------
st.header("Four numbers that tell the story")
t5 = reg[reg["table"] == "Table 5"] if reg is not None else None
k1, k2, k3, k4 = st.columns(4)
if t5 is not None and len(t5):
    first = t5.iloc[0]
    k1.metric("Paper's estimate", f"{first['coef_paper']:.3f}",
              help="Table 5, column 1: effect of 1% more credit growth (number of loans) on house price growth, in %.")
    k2.metric("Our replication", f"{first['coef_ours']:.3f}",
              delta=f"{first['coef_ours'] - first['coef_paper']:+.3f} vs. paper", delta_color="off",
              help="Same data and specification, re-estimated with our own Python code.")
se_state = rob_value("Errors grouped by state", "se")
fhfa = rob_value("Public FHFA house prices", "coef")
if se_state is not None:
    k3.metric("Uncertainty, state-level errors", f"± {1.96 * se_state:.2f}",
              help="Half-width of the 95% confidence interval when errors are allowed to be correlated within "
                   f"a state (standard error {se_state:.3f}). The interval then includes zero.")
if fhfa is not None:
    k4.metric("With public FHFA prices", f"{fhfa:.3f}",
              help="Same regression with the public FHFA county house price index instead of Moody's. "
                   "Not significantly different from zero.")

# --- 3. Method, step by step --------------------------------------------------------------------------
st.header("How do you separate cause from effect? The method step by step")

st.subheader("Step 0 · Why a simple comparison is not enough")
s0_left, s0_right = st.columns(2)
with s0_left:
    st.markdown(
        "Counties where mortgage lending grew fast also saw house prices grow fast. But the arrow can point "
        "both ways:\n\n"
        "- **Credit → prices:** easier loans let buyers bid more for the same houses.\n"
        "- **Prices → credit:** when prices rise, buyers need bigger loans, and banks lend more against more "
        "valuable houses.\n\n"
        "A simple regression of price growth on credit growth mixes both directions (and any local boom that "
        "drives both). We need a source of credit growth that has nothing to do with the local housing market."
    )
with s0_right:
    with st.container(border=True):
        st.markdown(
            "**The recipe of an instrumental variable**\n\n"
            "1. Find something that changes credit (*relevance*) → Step 1 and 2\n"
            "2. ...that is not caused by local house prices (*exogeneity*) → Step 1\n"
            "3. ...and that affects prices **only through credit** (*exclusion restriction*) → Step 3\n"
            "4. Use only the part of credit growth that this something explains."
        )

st.subheader("Step 1 · A policy change that hit states at different times")
dcol_text, dcol_map = st.columns([1, 2])
with dcol_text:
    st.markdown(
        "The Interstate Banking and Branching Efficiency Act of 1994 allowed banks to open branches in other "
        "states, but each state could keep up to **four restrictions** against out-of-state banks. States "
        "dropped them in different years.\n\n"
        "Move the slider: darker states had lifted more restrictions. Comparing counties in states that "
        "already opened up with counties in states that had not (yet) is the core of the design."
    )
with dcol_map:
    if dereg is None:
        missing("scripts/01_data_cleaning.py")
    else:
        year = st.slider("Year", min_value=1994, max_value=2005, value=1994, step=1)
        d = dereg[dereg["year"] == year]
        fig = px.choropleth(
            d, locations="state", locationmode="USA-states", scope="usa",
            color="dereg_index", range_color=(0, 4), color_continuous_scale="Blues",
            labels={"dereg_index": "Restrictions lifted (0–4)"}, hover_name="state",
        )
        fig.update_geos(bgcolor="rgba(0,0,0,0)", showlakes=False)
        fig.update_layout(margin=dict(l=0, r=0, t=0, b=0), height=380, paper_bgcolor="rgba(0,0,0,0)")
        st.plotly_chart(fig, width="stretch")
        st.caption("Deregulation index = 4 minus the Rice & Strahan (2010) index "
                   "(0 = fully restricted, 4 = fully open).")

st.subheader("Step 2 · Deregulation raised lending, but only by the banks it affected")
pcol_chart, pcol_text = st.columns([2, 1])
with pcol_chart:
    if placebo is None:
        missing("scripts/03_robustness_checks.py")
    else:
        p = placebo.assign(lo=placebo["coef"] - 1.96 * placebo["se"], hi=placebo["coef"] + 1.96 * placebo["se"])
        fig = px.bar(
            p, x="measure", y="coef", color="lender", barmode="group",
            color_discrete_map={"Commercial banks": BLUE, "Placebo lenders": GREY},
            error_y=p["hi"] - p["coef"], error_y_minus=p["coef"] - p["lo"],
            hover_data={"se": ":.3f", "nobs": ":,", "paper_coef": ":.3f", "measure": False, "lender": False},
            labels={"coef": "Extra credit growth per restriction lifted", "measure": "", "lender": "",
                    "se": "Std. error", "nobs": "Observations", "paper_coef": "Paper"},
        )
        fig.add_hline(y=0, line_color="grey", line_width=1)
        fig.update_layout(height=380, margin=dict(l=0, r=0, t=10, b=0),
                          legend=dict(orientation="h", y=1.08, title=""), yaxis_tickformat=".0%")
        st.plotly_chart(fig, width="stretch")
        st.caption("Replication of Table 2. Lines: 95% confidence intervals, standard errors clustered by state. "
                   "Hover over a bar for the published value.")
with pcol_text:
    st.markdown(
        "Only **commercial banks** were affected by the branching rules. Mortgage companies, thrifts and "
        "credit unions were not.\n\n"
        "After each restriction is lifted, commercial banks' lending grows about **3 percentage points** "
        "faster. The other lenders do not react at all.\n\n"
        "This is the paper's **placebo test**: if deregulation had simply coincided with a local housing "
        "boom, *all* lenders would have lent more."
    )

st.subheader("Step 3 · From more credit to higher prices")
with st.container(border=True):
    st.markdown(
        "The paper then asks: in counties where deregulation pushed credit up, did house prices also rise "
        "faster? The answer comes in two pieces:\n\n"
        "1. **First stage:** how much does credit grow per restriction lifted? (Step 2)\n"
        "2. **Reduced form:** how much do house prices grow per restriction lifted? About **1 percentage "
        "point** per year (paper's Table 4).\n\n"
        "Dividing the second by the first gives the effect of credit on prices, the **instrumental "
        "variable (IV) estimate**. It only works if deregulation affected house prices *through credit "
        "alone*. Question 3 below shows what happens if that is not true."
    )

# --- 4. Regression table --------------------------------------------------------------------------------
st.header("How much do house prices react to more credit?")
if t5 is None:
    missing("scripts/02_iv_regression.py")
else:
    show_paper = st.toggle("Compare with the published numbers", value=True)
    out = pd.DataFrame({
        "Credit measure": t5["column"].str.replace(r"^\(\d\) ", "", regex=True),
        "Effect (our replication)": t5["coef_ours"].round(3),
        "Std. error": t5["se_ours"].round(3),
    })
    if show_paper:
        out["Effect (paper)"] = t5["coef_paper"].round(3)
        out["Std. error (paper)"] = t5["se_paper"].round(3)
    out["First-stage F"] = t5["F_ours"].round(1)
    out["Observations"] = t5["N_ours"].map("{:,}".format)
    st.dataframe(out, hide_index=True, width="stretch")
    st.caption("Replication of Table 5. 2SLS with county and year fixed effects, weighted by the inverse "
               "number of counties per state, HAC standard errors within county (as in the paper).")
    ecol1, ecol2 = st.columns(2)
    with ecol1:
        with st.container(border=True):
            st.markdown(
                "**How to read it:** 1 percent faster growth in mortgage lending, caused by deregulation, "
                "raises house price growth by about **0.12 to 0.14 percent** in the same year. All three ways "
                "of measuring credit give a similar answer."
            )
    with ecol2:
        with st.container(border=True):
            st.markdown(
                "**First-stage F:** how strongly deregulation predicts credit. Values around 10 are "
                "borderline; below 10, the instrument is considered *weak* and estimates become unreliable."
            )

# --- 5. Impulse response (Figure 3) ---------------------------------------------------------------------
st.header("How long does the effect on house prices last?")
if irf is None:
    missing("scripts/02b_impulse_responses.py")
else:
    options = sorted(irf["series"].unique(), key=lambda s: (s != "Number of loans", s))  # main spec first
    series = st.radio("Measure of credit", options, horizontal=True)
    e = irf[irf["series"] == series].sort_values("horizon")
    lo, hi = e["coef"] - 1.64 * e["se"], e["coef"] + 1.64 * e["se"]
    fig = go.Figure([
        go.Scatter(x=list(e["horizon"]) + list(e["horizon"])[::-1], y=list(hi) + list(lo)[::-1],
                   mode="lines", fill="toself", fillcolor="rgba(70,110,180,0.18)", line=dict(width=0),
                   hoverinfo="skip", name="90% confidence band"),
        go.Scatter(x=e["horizon"], y=e["coef"], mode="lines+markers", name="Effect",
                   line=dict(color=BLUE, width=2.5),
                   customdata=e[["se", "first_stage_F", "nobs"]],
                   hovertemplate="Year %{x}: effect %{y:.3f}<br>Std. error %{customdata[0]:.3f}"
                                 "<br>First-stage F %{customdata[1]:.1f}<br>Observations %{customdata[2]:,}"
                                 "<extra></extra>"),
    ])
    fig.add_hline(y=0, line_color="grey", line_width=1)
    fig.update_layout(xaxis_title="Years after the credit shock", yaxis_title="Effect on house price growth",
                      height=420, margin=dict(l=0, r=0, t=10, b=0), showlegend=False)
    st.plotly_chart(fig, width="stretch")
    st.caption("Replication of Figure 3 in Favara & Imbs (2015), local projections (Jordà, 2005). "
               "The shaded band is the 90 percent confidence interval.")
    st.warning(
        "**Read the band with care.** Like the paper, this chart uses standard errors that ignore that counties "
        "in the same state share the same deregulation shock. As the next section shows, allowing for this "
        "roughly doubles the uncertainty, so the true bands are likely wider than shown here."
    )

# --- 6. Robustness ----------------------------------------------------------------------------------
st.header("How much does the 0.14 depend on the researchers' choices?")
if rob is None:
    missing("scripts/03_robustness_checks.py")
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
        color_discrete_map={"Significant at 5%": BLUE, "Not significant": ORANGE},
        error_x=r["hi"] - r["coef"], error_x_minus=r["coef"] - r["lo"],
        hover_data={"group": True, "coef": ":.3f", "se": ":.3f", "first_stage_F": ":.1f",
                    "nobs": ":,", "label": False, "Result": False},
        labels={"coef": "Effect of credit growth on house price growth", "label": "",
                "group": "What changes", "se": "Std. error", "first_stage_F": "First-stage F",
                "nobs": "Observations"},
    )
    fig.add_vline(x=0, line_color="grey", line_width=1)
    fig.add_vline(x=rob.loc[rob["group"] == "Original", "coef"].iloc[0],
                  line_dash="dot", line_color=BLUE, line_width=1)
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
            "negative. With public FHFA house prices it falls to about 0.05.\n\n"
            "**Our verdict:** credit supply probably did raise house prices, but the size of the effect is much "
            "less certain than the paper's main table suggests."
        )

# --- 7. Exam-style questions ------------------------------------------------------------------------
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

# --- Footer -----------------------------------------------------------------------------------------
st.divider()
st.caption(
    f"Sources: Favara, G. & Imbs, J. (2015), [Credit Supply and the Price of Housing]({PAPER_URL}), AER 105(3); "
    f"[authors' replication package]({PACKAGE_URL}) (openICPSR); FHFA annual county house price index. "
    f"All estimates on this page come from [our own replication code]({PS3_REPO_URL}); "
    f"[code of this website]({REPO_URL}). "
    "Empirical Methods, University of Zurich, HS 2026. "
    "AI tools (Claude) helped with writing and debugging code and text; we checked every number against our output."
)
