"""
Shared pieces for all pages of the website: data loading, constants, layout helpers.

Every number shown on the site comes either from the CSV files in dashboard/data/ (written by the scripts in
scripts/) or from TABLES below, which copies results of our replication from paper/tables/*.tex (written by
scripts/02 and 03, which need the authors' non-public data and therefore cannot run on the web server).
"""
from pathlib import Path

import pandas as pd
import streamlit as st

DATA = Path(__file__).resolve().parent / "data"

REPO_URL = "https://github.com/Dietz-P/favara-imbs-replication"          # website repo (fork, PS4)
PS3_REPO_URL = "https://github.com/Duki-cybar/favara-imbs-replication"   # original replication package (PS3)
PAPER_URL = "https://doi.org/10.1257/aer.20121416"
PACKAGE_URL = "https://doi.org/10.3886/E112894V1"
FHFA_URL = "https://www.fhfa.gov/hpi/download/annual/hpi_at_county.xlsx"

BLUE = "rgb(40,80,160)"
ORANGE = "rgb(200,90,60)"
GREEN = "rgb(46,139,87)"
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

# Results of our replication that are not in the CSV files (copied from paper/tables/*.tex).
TABLES = {
    "ols": dict(coef=0.005, se=0.001, nobs=11107),                       # robustness.tex, OLS row
    "lagged_price": dict(coef=0.507, se=0.029),                          # table5_iv.tex, col. 1
    "reduced_form": dict(coef=0.0103, se=0.0041, nobs=12214),            # table4_reduced_form.tex, col. 1
    "rf_interaction": dict(dereg=0.0243, dereg_se=0.0055,                # table4_reduced_form.tex, col. 2
                           inter=-0.0084, inter_se=0.0020, nobs=10627),
    "inelastic": dict(coef=0.070, se=0.058, F=7.9, nobs=4851),           # robustness.tex, supply split
    "elastic": dict(coef=-0.031, se=0.045, F=4.3, nobs=4829),
    "first_stage_F": {                                                   # robustness.tex / extension.tex
        "Paper's specification": 10.2, "Errors grouped by state": 4.3, "Every county counts equally": 43.1,
        "Without any controls": 23.9, "Public FHFA house prices": 5.5,
    },
    "conf_sets": [                                                       # robustness.tex, 95% sets
        ("Number of loans", "Usual method (as in the paper)", 0.01, 0.28),
        ("Number of loans", "Weak-signal-proof, county errors", 0.05, 0.44),
        ("Number of loans", "Weak-signal-proof, state errors", -0.03, 3.00),
        ("Loan volume", "Usual method (as in the paper)", 0.01, 0.26),
        ("Loan volume", "Weak-signal-proof, county errors", 0.05, 0.40),
        ("Loan volume", "Weak-signal-proof, state errors", -0.03, 1.81),
        ("Loan to income ratio", "Usual method (as in the paper)", 0.01, 0.23),
        ("Loan to income ratio", "Weak-signal-proof, county errors", 0.04, 0.40),
        ("Loan to income ratio", "Weak-signal-proof, state errors", -0.03, 1.03),
    ],
}

STYLE = """
<style>
.block-container {max-width: 1180px; padding-top: 3.2rem;}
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
.pagehead .kicker {margin-top: 0;}
.pagehead p {color: #4B5563; font-size: 1.08rem; margin-top: -.4rem;}
.callout {border-left: 4px solid; border-radius: 8px; padding: .7rem 1rem; margin: .3rem 0 1rem; font-size: .98rem;}
.callout .t {font-weight: 700; font-size: .82rem; letter-spacing: .03em; margin-bottom: .2rem;}
.callout.look {background: #ECF7F1; border-color: #2E8B57;} .callout.look .t {color: #2E8B57;}
.callout.read {background: #EEF2FA; border-color: #2850A0;} .callout.read .t {color: #2850A0;}
.callout.care {background: #FBEFEA; border-color: #C85A3C;} .callout.care .t {color: #C85A3C;}
.view {border-radius: 10px; padding: .8rem 1rem; height: 100%; font-size: .98rem;}
.view.a {background: #EEF2FA; border: 1px solid #C9D5EE;}
.view.b {background: #FBEFEA; border: 1px solid #F0CDBF;}
.view .t {font-weight: 700; margin-bottom: .25rem;}
.rule {border: 1px solid #E3E7EE; border-radius: 10px; padding: .7rem .9rem; height: 100%; background: #fff;}
.rule .n {font-family: ui-monospace, Consolas, monospace; color: #2850A0; font-weight: 700; font-size: 1.3rem;}
.rule .t {font-weight: 700; margin: .1rem 0 .2rem;}
.rule .d {font-size: .93rem; color: #374151;}
.nextlink {margin-top: 1.4rem;}
.mode {display: inline-block; font-size: 11px; font-weight: 700; letter-spacing: .08em; padding: 2px 9px;
       border-radius: 5px; margin: .2rem 0 .35rem;}
.mode.static {background: #ECEEF1; color: #4B5563;}
.mode.live {background: #E3F3EA; color: #2E8B57;}
.modehint {font-size: .88rem; color: #6B7280; margin: -.2rem 0 .4rem;}
</style>
"""


def inject_style():
    st.markdown(STYLE, unsafe_allow_html=True)


# --- Data loading -----------------------------------------------------------------------------
@st.cache_data
def load_csv(name: str, **kwargs) -> pd.DataFrame | None:
    path = DATA / name
    return pd.read_csv(path, **kwargs) if path.exists() else None


def load_dereg() -> pd.DataFrame | None:
    df = load_csv("deregulation_state_year.csv", dtype={"state_fips": str})
    if df is None:
        return None
    df = df.copy()
    df["state_fips"] = df["state_fips"].str.zfill(2)
    df["state"] = df["state_fips"].map(FIPS_TO_ABBR)
    return df


def table5() -> pd.DataFrame | None:
    reg = load_csv("regression_results.csv")
    return reg[reg["table"] == "Table 5"] if reg is not None else None


def beta_iv() -> float:
    t5 = table5()
    return float(t5.iloc[0]["coef_ours"]) if t5 is not None and len(t5) else 0.141


def rob_value(label: str, col: str) -> float | None:
    """One number from the robustness file, or None if the file/row is missing."""
    rob = load_csv("robustness_results.csv")
    if rob is None:
        return None
    row = rob[rob["label"] == label]
    return float(row[col].iloc[0]) if len(row) else None


# --- Layout helpers ----------------------------------------------------------------------------
def missing(script: str):
    st.info(f"Results missing: run `{script}` (or `python run_all.py`) to create the data for this section.")


def for_economists(text: str):
    """Technical details, folded away so the main text stays free of jargon."""
    with st.expander("For economists: the technical details"):
        st.markdown(text)


def page_header(kicker: str, title: str, lead: str):
    st.markdown(f'<div class="pagehead"><div class="kicker">{kicker}</div></div>', unsafe_allow_html=True)
    st.title(title)
    st.markdown(f'<div class="pagehead"><p>{lead}</p></div>', unsafe_allow_html=True)


def section(kicker: str, title: str):
    """Small coloured label above each section headline (layout borrowed from the course portal)."""
    st.markdown(f'<div class="kicker">{kicker}</div>', unsafe_allow_html=True)
    st.header(title)


def callout(kind: str, title: str, html: str):
    """Coloured box: kind = 'look' (what to look for), 'read' (how to read), 'care' (be careful)."""
    st.markdown(f'<div class="callout {kind}"><div class="t">{title}</div>{html}</div>', unsafe_allow_html=True)


def mode_label(live: bool, hint: str = ""):
    """Tag above a chart: STATIC (as printed in a paper) or INTERACTIVE (same data, explorable)."""
    tag = '<span class="mode live">INTERACTIVE</span>' if live else '<span class="mode static">STATIC</span>'
    st.markdown(tag + (f'<div class="modehint">{hint}</div>' if hint else ""), unsafe_allow_html=True)


def stars(coef: float, se: float) -> str:
    t = abs(coef / se) if se else 0
    return "***" if t > 2.576 else "**" if t > 1.96 else "*" if t > 1.645 else ""


def next_page(page: str, label: str):
    """'Next: ...' link at the end of a page, like a guided tour."""
    st.markdown('<div class="nextlink"></div>', unsafe_allow_html=True)
    st.page_link(page, label=f"Next: {label}", icon=":material/arrow_forward:")


def footer():
    st.divider()
    st.caption(
        f"Sources: Favara, G. & Imbs, J. (2015), [Credit Supply and the Price of Housing]({PAPER_URL}), AER 105(3); "
        f"[authors' replication package]({PACKAGE_URL}) (openICPSR); [FHFA annual county house price index]"
        f"({FHFA_URL}). All estimates come from [our own replication code]({PS3_REPO_URL}); "
        f"[code of this website]({REPO_URL}). Interactive charts: Apache ECharts and Plotly. "
        "Empirical Methods, University of Zurich, HS 2026. AI tools (Claude) helped with writing and debugging "
        "code and text; we checked every number against our output."
    )
