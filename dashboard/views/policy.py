"""The policy: interstate branching deregulation, shown on two live maps."""
import streamlit as st

from charts import policy_map
from common import callout, footer, for_economists, load_csv, load_dereg, missing, next_page, page_header, section

page_header("The policy", "A rule change that hit states at different times",
            "Where does the extra credit in this study come from? From a 1994 federal law that each state "
            "could put into practice at its own pace.")

st.markdown(
    "Until 1994, a bank from New York could not simply open a branch in New Jersey. The **Interstate Banking and "
    "Branching Efficiency Act** of 1994 changed that for the whole country, but it allowed every state to keep "
    "up to **four restrictions** against banks from other states. Some states dropped them quickly, others "
    "slowly, some never. The paper counts how many of the four a state had dropped in each year."
)

rules = [
    ("1", "Minimum age", "Out-of-state banks may only buy local banks that have existed for some years "
                         "(up to five)."),
    ("2", "No new branches", "An out-of-state bank may not open a brand-new branch; it has to buy an existing "
                             "bank."),
    ("3", "No single branches", "It may not buy just one branch of a local bank, only the whole bank."),
    ("4", "Deposit cap", "One bank may hold only a limited share of all deposits in the state."),
]
cols = st.columns(4)
for col, (n, t, d) in zip(cols, rules):
    col.markdown(f'<div class="rule"><div class="n">{n}</div><div class="t">{t}</div><div class="d">{d}</div></div>',
                 unsafe_allow_html=True)
st.caption("Each restriction dropped counts as one step: 0 = all four in place, 4 = fully open. "
           "Source: Rice & Strahan (2010).")

section("Year by year", "Who opened up when, and what did house prices do?")
m_text, m_look = st.columns(2)
with m_text:
    st.markdown(
        "**Left map:** how many restrictions each state had dropped. **Right map:** how fast house prices grew "
        "in that state that year (public FHFA data).\n\n"
        "Below the maps you see the path of one state at a time: the blue step line is its rules, the orange bars "
        "its house price growth. Without hovering, it shows the US as a whole."
    )
with m_look:
    callout("look", "WHAT TO LOOK FOR",
            "Press <b>Play</b> or drag the slider. In 1994 every state is closed. By 1996, 13 states have lifted "
            "at least one restriction, by 1998 already 38, but by 2005 only 12 have lifted all four. Then hover "
            "over states that opened early, like Maryland or Pennsylvania, and late or never, like Colorado or "
            "Iowa: prices rose in both groups, fast in some states and slowly in others, which is why a simple "
            "look at the maps cannot answer the question.")

dereg = load_dereg()
fhfa = load_csv("fhfa_state_year.csv")
if dereg is None:
    missing("scripts/01_data_cleaning.py")
else:
    with st.container(border=True):
        st.iframe(policy_map(dereg, fhfa), height="content")
    st.caption("State borders: Plotly. House prices: median yearly change across a state's counties, FHFA "
               "all-transactions index (our calculation). No restriction data for Washington, D.C.")

section("Is the timing random?", "Did states open up because their housing markets were booming?")
q1, q2 = st.columns(2)
with q1:
    st.markdown(
        "The whole study rests on one idea: a state's decision to open up had **nothing to do** with its local "
        "housing market. If states had opened up *because* prices were booming, we would again mix up cause "
        "and effect.\n\n"
        "Whether that is true cannot be proven directly, but it can be checked: see the box on the right."
    )
with q2:
    callout("read", "OUR CHECK",
            "If states opened up in response to booming housing markets, credit and prices should already rise "
            "<i>before</i> a state drops a restriction. We tested this in our replication: future rule changes "
            "predict <b>neither</b> credit growth <b>nor</b> house price growth. That supports the paper.")
for_economists(
    "Anticipation test (PS3 repository): adding leads of the deregulation index to the first-stage and "
    "reduced-form regressions; the lead coefficients are small and insignificant. The instrument is lagged one "
    "year (Linter_bra) so that credit can respond."
)
next_page("views/method.py", "How to separate cause from effect")
footer()
