"""
Streamlit website for PS4: "Credit Supply and the Price of Housing" (Favara & Imbs 2015).

Entry point. The site has several pages (dashboard/views/), shown as tabs in the top bar:
  Overview   -> hero, summary box (question, data, method, result), key numbers, boom-and-bust context
  The policy -> the four restrictions, two live maps (restrictions | house prices) with a state timeline
  Method     -> step-by-step explanation: two stories, why not compare states, recipe, placebo, mechanism,
                signal strength
  Results    -> Table 5, simple vs. IV comparison, effect over time (synchronised panels), long-run
                calculator, housing supply explorer, the three exam-style questions
  Robustness -> researchers' choices (tabs), confidence sets, public house price data, verdict
  Exercises  -> more exercises in the style of the course, with worked solutions
  About      -> data, code, reproducibility, use of AI

PS4 minimum requirements (TA slides, 28 Oct 2026): summary box (Overview), intuitive headlines (all pages),
>= 1 table (Results), >= 1 interactive chart (all pages), layout with sections/columns/containers,
3 exam-style questions below the charts (end of Results). Hosted on Streamlit Community Cloud.

Run locally:  streamlit run dashboard/app.py
"""
import streamlit as st

from common import inject_style

st.set_page_config(page_title="Credit Supply & House Prices", layout="wide",
                   page_icon=":material/home_work:")
inject_style()

PAGES = [
    st.Page("views/overview.py", title="Overview", icon=":material/home:", default=True),
    st.Page("views/policy.py", title="The policy", icon=":material/map:"),
    st.Page("views/method.py", title="Method", icon=":material/account_tree:"),
    st.Page("views/results.py", title="Results", icon=":material/insights:"),
    st.Page("views/robustness.py", title="Robustness", icon=":material/fact_check:"),
    st.Page("views/exercises.py", title="Exercises", icon=":material/edit_note:"),
    st.Page("views/about.py", title="About", icon=":material/info:"),
]
st.navigation(PAGES, position="top").run()
