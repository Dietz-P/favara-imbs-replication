"""
Streamlit website for PS4: "Credit Supply and the Price of Housing" (Favara & Imbs 2015).

PS4 minimum requirements (TA slides, 28 Oct 2026) and where they are met:
  [x] paper summary in a highlight box: question, data/method, main result  -> "The paper in 30 seconds"
  [x] intuitive headline for every section (plain-language questions)
  [x] >= 1 results table                                                  -> Table 5 section
  [x] >= 1 chart with interactivity                                       -> map (live slider, play, hover),
                                                                             mechanism (live slider), effect over
                                                                             time (synchronised hover), robustness (tabs)
  [x] effective layout: sections, columns, containers                     -> hero, key numbers, two-column blocks
  [x] 3 exam-style questions below the charts                             -> "Test yourself"
Hosted on Streamlit Community Cloud, deployed from the GitHub repository.

Data: only small aggregates in dashboard/data/, written by scripts/01, 02, 02b and 03.
Interactive charts (map, mechanism, effect over time) are ECharts components, see charts.py.
Run locally:  streamlit run dashboard/app.py
"""
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

from charts import deregulation_map, impulse_responses, mechanism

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

STYLE = """
<style>
.block-container {max-width: 1180px; padding-top: 2.2rem;}
.hero {padding: 4px 0 6px;}
.badge {display: inline-block; background: #2850A0; color: #fff; font-size: 12px; font-weight: 700;
        letter-spacing: .07em; padding: 3px 10px; border-radius: 6px;}
.hero h1 {font-size: 2.6rem; line-height: 1.15; margin: .6rem 0 .3rem; color: #1F2633; padding: 0;}
.hero .sub {color: #4B5563; font-size: 1.1rem; margin-bottom: .4rem;}
.bignums {display: flex; flex-wrap: wrap; gap: 14px 56px; margin: 1.1rem 0 .6rem;}
.bignums b {display: block; font-family: ui-monospace, Consolas, monospace; font-size: 2.3rem; color: #2850A0;
            line-height: 1.1;}
.bignums span {font-size: .78rem; text-transform: uppercase; letter-spacing: .06em; color: #6B7280;}
.kicker {font-size: .78rem; font-weight: 700; letter-spacing: .1em; text-transform: uppercase; color: #2E8B57;
         margin: 1.6rem 0 -.9rem;}
.callout {border-left: 4px solid; border-radius: 8px; padding: .7rem 1rem; margin: .3rem 0 1rem; font-size: .98rem;}
.callout .t {font-weight: 700; font-size: .82rem; letter-spacing: .03em; margin-bottom: .2rem;}
.callout.look {background: #ECF7F1; border-color: #2E8B57;} .callout.look .t {color: #2E8B57;}
.callout.read {background: #EEF2FA; border-color: #2850A0;} .callout.read .t {color: #2850A0;}
.callout.care {background: #FBEFEA; border-color: #C85A3C;} .callout.care .t {color: #C85A3C;}
.view {border-radius: 10px; padding: .8rem 1rem; height: 100%; font-size: .98rem;}
.view.a {background: #EEF2FA; border: 1px solid #C9D5EE;}
.view.b {background: #FBEFEA; border: 1px solid #F0CDBF;}
.view .t {font-weight: 700; margin-bottom: .25rem;}
</style>
"""
st.markdown(STYLE, unsafe_allow_html=True)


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
t5 = reg[reg["table"] == "Table 5"] if reg is not None else None


def rob_value(label: str, col: str) -> float | None:
    """One number from the robustness file, or None if the file/row is missing."""
    if rob is None:
        return None
    row = rob[rob["label"] == label]
    return float(row[col].iloc[0]) if len(row) else None


def missing(script: str):
    st.info(f"Results missing: run `{script}` (or `python run_all.py`) to create the data for this section.")


def for_economists(text: str):
    """Technical details, folded away so the main text stays free of jargon."""
    with st.expander("For economists: the technical details"):
        st.markdown(text)


def section(kicker: str, title: str):
    """Small coloured label above each section headline (layout borrowed from the course portal)."""
    st.markdown(f'<div class="kicker">{kicker}</div>', unsafe_allow_html=True)
    st.header(title)


def callout(kind: str, title: str, html: str):
    """Coloured box: kind = 'look' (what to look for), 'read' (how to read), 'care' (be careful)."""
    st.markdown(f'<div class="callout {kind}"><div class="t">{title}</div>{html}</div>', unsafe_allow_html=True)


# --- Hero -------------------------------------------------------------------------------------------
beta_iv = float(t5.iloc[0]["coef_ours"]) if t5 is not None and len(t5) else 0.141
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
    <div><b>50</b><span>states changing their rules</span></div>
    <div><b>{beta_iv:.2f}</b><span>% faster price growth per 1% more credit</span></div>
  </div>
</div>""", unsafe_allow_html=True)
st.caption(f"[Paper]({PAPER_URL}) · [Code of this website]({REPO_URL}) · [Our replication package]({PS3_REPO_URL})")

# --- 1. Summary box ----------------------------------------------------------------------------------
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
            "this policy change.\n\n"
            "**Result.** When credit grows 1 percent faster, house prices grow about **0.14 percent** faster. "
            "We get exactly the same number. But once we allow for the fact that counties in the same state "
            "are hit by the same shocks, we can no longer be sure the effect is not zero, and with public "
            "house price data it shrinks."
        )
for_economists(
    "Panel IV (2SLS) with county and year fixed effects, US counties 1994–2005. Outcome: Δlog house price index "
    "(Moody's). Endogenous regressor: Δlog mortgage originations by commercial banks (HMDA). Instrument: lagged "
    "interstate branching deregulation index (4 minus Rice & Strahan, 2010). Controls: lagged house price growth, "
    "income, population and Herfindahl changes (current and lagged). Weighted by the inverse number of counties "
    "per state; HAC standard errors within county (Bartlett, bandwidth 3), as in the paper."
)

# --- 2. Key numbers ---------------------------------------------------------------------------------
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
fhfa = rob_value("Public FHFA house prices", "coef")
if se_state is not None:
    k3.metric("Honest margin of error", f"± {1.96 * se_state:.2f}", border=True,
              help="Range of plausible values once we allow counties in the same state to share shocks. "
                   "It is larger than the effect itself, so zero cannot be ruled out. "
                   f"(95% confidence interval, standard errors clustered by state: {se_state:.3f}.)")
if fhfa is not None:
    k4.metric("With public house price data", f"{fhfa:.3f}", border=True,
              help="The same calculation with freely available house prices (FHFA) instead of Moody's. "
                   "The effect is about a third as large and could be zero.")

# --- 3. Method, step by step --------------------------------------------------------------------------
section("The method, step by step", "How do you separate cause from effect?")

st.subheader("Step 0 · Is it credit driving prices, or prices driving credit?")
st.markdown("Counties where mortgage lending grew fast also saw house prices grow fast. "
            "But two opposite stories fit that same picture:")
v1, v2 = st.columns(2)
v1.markdown('<div class="view a"><div class="t">Story 1 · Credit → prices</div>Easier loans let buyers bid '
            'more for the same houses, so prices go up.</div>', unsafe_allow_html=True)
v2.markdown('<div class="view b"><div class="t">Story 2 · Prices → credit</div>When prices rise, buyers need '
            'bigger loans and banks lend more against more valuable houses.</div>', unsafe_allow_html=True)
s0_left, s0_right = st.columns(2)
with s0_left:
    st.markdown(
        "\nSimply comparing counties mixes up both stories (plus any local boom that drives both). To isolate "
        "story 1 we need a reason for credit to grow that has nothing to do with the local housing market."
    )
with s0_right:
    with st.container(border=True):
        st.markdown(
            "**The recipe**\n\n"
            "1. Find something that changes how much banks lend *(Steps 1 and 2)*,\n"
            "2. that is not itself caused by local house prices *(Step 1)*,\n"
            "3. and that can affect house prices **only through more lending** *(Step 3)*.\n"
            "4. Then look only at the part of credit growth that this something explains."
        )
for_economists(
    "This is the logic of an instrumental variable: (1) relevance, (2) exogeneity / as-good-as-random timing, "
    "(3) the exclusion restriction, (4) two-stage least squares. OLS on the same sample gives 0.005, about "
    "30 times smaller than the IV estimate."
)

st.subheader("Step 1 · Where does the extra credit come from? A rule change that hit states at different times")
m_text, m_look = st.columns(2)
with m_text:
    st.markdown(
        "The Interstate Banking and Branching Efficiency Act of 1994 allowed banks to open branches in other "
        "states, but each state could keep up to **four restrictions** against out-of-state banks. States "
        "dropped them in different years. The study compares counties in states that had already opened up "
        "with counties in states that had not (yet)."
    )
with m_look:
    callout("look", "WHAT TO LOOK FOR",
            "Press <b>Play</b> or drag the slider. In 1994 every state is closed. By 1996, 13 states have lifted "
            "at least one restriction, by 1998 already 38, but by 2005 only 12 have lifted all four. "
            "Hover over a state to compare its path with the US average; click to keep it.")
if dereg is None:
    missing("scripts/01_data_cleaning.py")
else:
    with st.container(border=True):
        st.iframe(deregulation_map(dereg), height="content")
    st.caption("Colour: number of restrictions against out-of-state banks a state had lifted (0 = all four still "
               "in place, 4 = fully open). One square per state. Source: Rice & Strahan (2010). "
               "No data for Washington, D.C.")

st.subheader("Step 2 · But does it work? Only the banks the rule applied to lent more")
pcol_chart, pcol_text = st.columns([2, 1])
with pcol_chart:
    if placebo is None:
        missing("scripts/03_robustness_checks.py")
    else:
        p = placebo.assign(lo=placebo["coef"] - 1.96 * placebo["se"], hi=placebo["coef"] + 1.96 * placebo["se"],
                           lender=placebo["lender"].replace({"Placebo lenders": "Other lenders (not affected)"}))
        fig = px.bar(
            p, x="measure", y="coef", color="lender", barmode="group",
            color_discrete_map={"Commercial banks": BLUE, "Other lenders (not affected)": GREY},
            error_y=p["hi"] - p["coef"], error_y_minus=p["coef"] - p["lo"],
            hover_data={"se": ":.3f", "nobs": ":,", "paper_coef": ":.3f", "measure": False, "lender": False},
            labels={"coef": "Extra lending growth per restriction lifted", "measure": "", "lender": "",
                    "se": "Std. error", "nobs": "County-years", "paper_coef": "Published value"},
        )
        fig.add_hline(y=0, line_color="grey", line_width=1)
        measures = list(p["measure"].unique())
        cb = p[p["lender"] == "Commercial banks"]
        other = p[p["lender"] != "Commercial banks"]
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

st.subheader("Step 3 · What if the rule change raised prices some other way?")
st.markdown(
    "The paper asks: in counties where the rule change pushed credit up, did house prices also rise faster? "
    "It measures two things, how much faster **lending** grew per restriction lifted (Step 2) and how much "
    "faster **prices** grew (about **1 percentage point** per year), and divides the second by the first. "
    "That only works if the rule change raised prices **through lending alone**. The diagram shows the "
    "assumption, and the slider shows what it is worth."
)
with st.container(border=True):
    st.iframe(mechanism(beta_iv), height="content")
for_economists(
    "Piece 1 is the first stage (π), piece 2 the reduced form (ρ, paper's Table 4: 0.0103 per index point). "
    "The IV estimate is β = ρ/π (here obtained by 2SLS on the joint sample, weighted, which is why it cannot be "
    "computed by hand from Table 2 and Table 4). The 'through lending alone' condition is the exclusion "
    "restriction. If the policy also has a direct effect δ on prices, plim β̂_IV = β + δ/π, so with a share "
    "s = δ/ρ of the reduced form bypassing credit the true β is β̂_IV·(1 − s). This is what the slider computes; "
    "see Question 3."
)

# --- 4. Regression table --------------------------------------------------------------------------------
section("Main result", "How much do house prices react to more credit?")
if t5 is None:
    missing("scripts/02_iv_regression.py")
else:
    show_paper = st.toggle("Compare with the published numbers", value=True)
    out = pd.DataFrame({
        "How credit is measured": t5["column"].str.replace(r"^\(\d\) ", "", regex=True),
        "Effect (our replication)": t5["coef_ours"].round(3),
        "± uncertainty": t5["se_ours"].round(3),
    })
    if show_paper:
        out["Effect (paper)"] = t5["coef_paper"].round(3)
        out["± uncertainty (paper)"] = t5["se_paper"].round(3)
    out["Signal strength"] = t5["F_ours"].round(1)
    out["County-years"] = t5["N_ours"].map("{:,}".format)
    st.dataframe(out, hide_index=True, width="stretch")
    ecol1, ecol2 = st.columns(2)
    with ecol1:
        callout("read", "IN PLAIN ENGLISH",
                "When mortgage lending grows 1 percent faster because of the rule change, house prices grow "
                "about <b>0.12 to 0.14 percent</b> faster in the same year. All three ways of measuring credit "
                "give a similar answer, and our numbers match the published ones.")
    with ecol2:
        callout("read", "WHAT IS “SIGNAL STRENGTH”?",
                "How strongly the rule change moves lending. Around 10 is borderline; below 10 the signal is "
                "too weak and the effect cannot be pinned down reliably.")
    for_economists(
        "Replication of Table 5: 2SLS with county and year fixed effects, weighted by the inverse number of "
        "counties per state. '± uncertainty' = HAC standard errors within county (Bartlett kernel, bandwidth 3), "
        "as in the paper. 'Signal strength' = first-stage F statistic (rule of thumb: F > 10, Stock et al. 2002)."
    )

# --- 5. Impulse response (Figure 3) ---------------------------------------------------------------------
section("Over time", "How long does the effect on house prices last?")
if irf is None:
    missing("scripts/02b_impulse_responses.py")
else:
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
            "were hit by the same rule change. As the next section shows, taking this into account roughly "
            "doubles the uncertainty, so the true band is likely wider than shown here.")
    for_economists(
        "Replication of Figure 3: local projections (Jordà, 2005), i.e. the 2SLS coefficient on instrumented "
        "credit growth for house price growth h = 0,…,8 years ahead. Bands: 90% confidence intervals with "
        "heteroskedasticity-robust standard errors, as in the authors' code (no state clustering)."
    )

# --- 6. Robustness ----------------------------------------------------------------------------------
section("Robustness", "How much does the 0.14 depend on the researchers' choices?")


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
        "counts equally instead, the effect <b>turns slightly negative</b>: the result rests on small states.",
    "Which controls are used": "Dropping last year's price growth or all extra variables makes the effect "
        "<b>larger</b> (about 0.3), so the paper's choice is the cautious one.",
    "Which house price data": "With freely available FHFA prices the effect falls to <b>about 0.05</b> and "
        "could be zero. Moody's prices on the same counties give 0.17, so the data source matters, not just "
        "the sample.",
}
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
    with st.container(border=True):
        st.markdown(
            "**Our verdict:** more credit probably did raise house prices, but the size of the effect is much "
            "less certain than the paper's main table suggests."
        )
    for_economists(
        "All rows: 2SLS, credit measured by the number of loans (Table 5, column 1). 'Errors grouped by state' = "
        "standard errors clustered by state (first-stage F drops to 4.3; Anderson–Rubin sets include zero). "
        "'Every county counts equally' = unweighted regression. Dropping last year's price growth avoids Nickell "
        "bias from a lagged dependent variable with fixed effects, but omits price dynamics. FHFA rows: "
        "repeat-sales index on the 10,272 county-years where both indices exist."
    )

# --- 7. Exam-style questions ------------------------------------------------------------------------
section("Exam practice", "Test yourself")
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
    f"[code of this website]({REPO_URL}). Interactive charts: Apache ECharts. "
    "Empirical Methods, University of Zurich, HS 2026. "
    "AI tools (Claude) helped with writing and debugging code and text; we checked every number against our output."
)
