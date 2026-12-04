"""About: data sources, how to reproduce every number, use of AI tools."""
import streamlit as st

from common import FHFA_URL, PACKAGE_URL, PAPER_URL, PS3_REPO_URL, REPO_URL, footer, page_header, section

page_header("About", "Where the numbers come from",
            "Data sources, how to reproduce every chart on this site, and how we used AI tools.")

section("Data", "Three sources")
c1, c2, c3 = st.columns(3)
with c1.container(border=True, height="stretch"):
    st.markdown(f"**The authors' replication package**\n\nCounty data on mortgage lending (HMDA), house prices "
                f"(Moody's), controls and the deregulation index, 1994–2005. [openICPSR]({PACKAGE_URL})")
with c2.container(border=True, height="stretch"):
    st.markdown(f"**FHFA county house price index**\n\nPublic repeat-sales index of the US Federal Housing "
                f"Finance Agency, used for our extension, the maps and the boom-and-bust chart. "
                f"[Download]({FHFA_URL})")
with c3.container(border=True, height="stretch"):
    st.markdown(f"**The paper**\n\nFavara, G. & Imbs, J. (2015). Credit Supply and the Price of Housing. "
                f"*American Economic Review* 105(3), 958–992. [DOI]({PAPER_URL})")

section("Reproducibility", "How to recreate everything")
st.markdown(
    f"The replication code is in our [replication package]({PS3_REPO_URL}); [this repository]({REPO_URL}) contains "
    "it plus the website and script 04. One command runs every script in order and writes the tables and the "
    "small data files the website reads:"
)
st.code("python run_all.py            # scripts 01–04: cleaning, IV, robustness, website data\n"
        "streamlit run dashboard/app.py", language="bash")
st.markdown(
    "- `01_data_cleaning.py`: builds the county panel and the deregulation index.\n"
    "- `02_iv_regression.py`, `02b_impulse_responses.py`: Tables 4 and 5, Figure 3.\n"
    "- `03_robustness_checks.py`: placebo, clustering, weights, controls, FHFA, confidence sets.\n"
    "- `04_website_data.py`: state-level FHFA house price growth for the maps.\n\n"
    "The authors' data are not public in every detail, so the website ships only small aggregated files "
    "(`dashboard/data/`) and never the raw county data."
)

section("AI use", "How we used AI tools")
st.markdown(
    "We used Claude (Anthropic) to help write and debug the website code and to simplify the wording. "
    "Every number on the site was checked against the output of our own code; the interpretations are ours."
)
footer()
