"""Exercises: exam-style problems on Favara & Imbs (2015), ordered like the course topics (2b sources of bias,
2c instrumental variables, 1d/2a inference, 2d panel data). Every number comes from our replication."""
import streamlit as st

from common import callout, footer, page_header, section

page_header("Exercises", "Practise with this paper",
            "Exam-style problems in the style of the course exercises, built on the numbers of our replication. "
            "Try them first, then open the solution. This page is more technical than the rest of the site: it is "
            "written for students of the course.")

callout("read", "NUMBERS YOU NEED",
        "Structural equation: Δp<sub>it</sub> = β Δc<sub>it</sub> + ρ Δp<sub>i,t−1</sub> + controls + α<sub>i</sub> + "
        "δ<sub>t</sub> + ε<sub>it</sub>, instrument D<sub>i,t−1</sub> = deregulation index (0–4, state level). "
        "β̂<sub>IV</sub> = 0.141 (SE 0.069 county HAC; 0.129 clustered by state). First-stage F = 10.2 (4.3 with state "
        "clusters). OLS = 0.005 (SE 0.001). ρ̂ = 0.507. Reduced form: 0.0103 per restriction lifted; with interaction "
        "0.0243 · D − 0.0084 · D × elasticity. 1,018 counties in about 50 states, 11,107 county-years, 1994–2005.")


callout("look", "WHERE TO START",
        "The three <b>core questions</b> are at the end of the <a href='/results' target='_self'>Results</a> page. "
        "Everything below is optional extra practice, sorted by course topic. Pick a level to see fewer "
        "exercises at a time.")
LEVELS = ["Easy", "Medium", "Hard"]
shown = st.pills("Show exercises", LEVELS, selection_mode="multi", default=LEVELS) or LEVELS


def exercise(title: str, level: str, question: str, solution: str, latex: list[str] | None = None):
    if level not in shown:
        return
    with st.container(border=True):
        st.markdown(f"**{title}** · {level}")
        st.markdown(question)
        with st.expander("Show solution"):
            st.markdown(solution)
            for eq in latex or []:
                st.latex(eq)


tab_bias, tab_iv, tab_inf, tab_panel = st.tabs(["Sources of bias", "Instrumental variables", "Inference",
                                                "Panel data"])

# --- Topic 2b ------------------------------------------------------------------------------------------------
with tab_bias:
    section("Topic 2b", "Why OLS fails here")
    exercise(
        "B1 · Simultaneous equations", "Medium",
        "Write the credit–price relation as a system of two structural equations (drop controls, fixed effects and "
        "constants):\n\n"
        "[Prices] Δp = β Δc + ε₁  \n[Credit] Δc = γ Δp + π D + ε₂\n\n"
        "with E(ε | D) = 0, Var(ε₁) = σ₁², Var(ε₂) = σ₂², Cov(ε₁, ε₂) = 0, γ > 0 (rising prices raise loan demand) "
        "and γβ < 1.\n\n"
        "(a) Which variables are endogenous, which exogenous? (b) Derive the reduced form for Δc and Δp. "
        "(c) Compute Cov(Δc, ε₁). Is OLS of Δp on Δc biased? In which direction? (d) Show that the ratio of the two "
        "reduced-form coefficients on D recovers β. Which assumption makes this work?",
        "(a) Endogenous: Δp and Δc (jointly determined, one equation each). Exogenous: D.\n\n"
        "(b) Plug the price equation into the credit equation and solve: Δc = (π D + γ ε₁ + ε₂)/(1 − γβ), then "
        "Δp = β Δc + ε₁ = (βπ D + ε₁ + β ε₂)/(1 − γβ).\n\n"
        "(c) Cov(Δc, ε₁) = γ σ₁² / (1 − γβ) > 0. A positive price shock ε₁ raises credit demand, so Δc is correlated "
        "with the error of the price equation: Assumption 2 (mean-zero error) fails and OLS is biased **upward**. "
        "Note that OLS = 0.005 is far *below* IV = 0.141, so simultaneity alone cannot explain the gap (see B2).\n\n"
        "(d) Coefficient on D: π/(1 − γβ) in the credit equation, βπ/(1 − γβ) in the price equation. Their ratio is "
        "exactly **β**: the Wald estimator. This needs D to be **excluded** from the price equation (it enters only "
        "the credit equation, like a supply shifter in the lecture's demand-and-supply example). We checked the "
        "algebra with a simulation (β = 0.14, γ = 0.8): OLS gives 0.22, the Wald ratio 0.140.",
        [r"\Delta c=\frac{\pi D+\gamma\varepsilon_1+\varepsilon_2}{1-\gamma\beta},\qquad "
         r"\Delta p=\frac{\beta\pi D+\varepsilon_1+\beta\varepsilon_2}{1-\gamma\beta}",
         r"\text{Cov}(\Delta c,\varepsilon_1)=\frac{\gamma\sigma_1^2}{1-\gamma\beta}>0,\qquad "
         r"\frac{\beta\pi/(1-\gamma\beta)}{\pi/(1-\gamma\beta)}=\beta"],
    )
    exercise(
        "B2 · Measurement error in x", "Medium",
        "Credit growth comes from HMDA loan records. Suppose measured credit growth is x = x* + η with classical "
        "measurement error. (a) Give plim β̂_OLS as a function of λ = σ²_x* / (σ²_x* + σ²_η). (b) If measurement error "
        "were the *only* problem and IV were consistent, which λ would explain OLS = 0.005 vs. IV = 0.141? Is that "
        "plausible? (c) Why does IV fix measurement error in x, as long as η is unrelated to D?",
        "(a) plim β̂_OLS = λβ: attenuation bias towards zero.\n\n"
        "(b) λ = 0.005 / 0.141 ≈ **0.035**: 96% of the variance of measured credit growth would have to be noise. "
        "Implausible for administrative loan counts, so other forces must pull OLS down too, for example a "
        "negative omitted-variable bias, or IV measuring a larger effect for a specific group of counties "
        "(the compliers, see I4).\n\n"
        "(c) The instrument uses only the part of measured credit growth that D predicts. If Cov(D, η) = 0, the "
        "noise drops out of both Cov(D, Δp) and Cov(D, Δc), and the Wald ratio stays consistent.",
        [r"\operatorname{plim}\hat\beta_{OLS}=\lambda\beta,\quad \lambda=\frac{\sigma^2_{x^*}}{\sigma^2_{x^*}+\sigma^2_\eta}"
         r"\;\Rightarrow\;\lambda=\frac{0.005}{0.141}\approx 0.035"],
    )
    exercise(
        "B3 · Measurement error in y", "Easy",
        "House prices are an index, measured with error: Δp = Δp* + η, η classical. (a) Is β̂ biased? What happens "
        "to its variance? (b) With Moody's prices we get 0.169, with the public FHFA index 0.054 (same counties and "
        "years). Can classical measurement error in y explain this difference?",
        "(a) Unbiased: η just joins the error term, ε = ε* + η, and E(ε | X) = 0 still holds. The variance rises from "
        "σ²_ε* to σ²_ε* + σ²_η, so standard errors get larger.\n\n"
        "(b) No. Classical error in y changes the precision, not the expected value, so it cannot shift the estimate "
        "from 0.17 to 0.05 systematically. The two indices measure **different things**: Moody's tracks the median "
        "sale price (which rises if credit lets people buy *bigger* houses), FHFA the price of the *same* house over "
        "repeated sales. That is non-classical: the 'error' is correlated with credit.",
    )
    exercise(
        "B4 · Omitted variable bias", "Medium",
        "Suppose the true model includes local income growth Δy with a positive effect on prices, but you leave "
        "it out. (a) Give E(α̂₁) in the short regression of Δp on Δc. (b) What sign do you expect for the bias? "
        "(c) Why is adding income growth as a control in the IV regression not a clean fix if deregulation also "
        "raises local incomes?",
        "(a) E(α̂₁) = β₁ + β₂ γ̂, with γ̂ the slope from regressing Δy on Δc.\n\n"
        "(b) Income growth raises both loan demand (γ̂ > 0) and prices (β₂ > 0): **upward** bias. Again the "
        "opposite of what we see, which strengthens the case that OLS is pulled down by something else (B2).\n\n"
        "(c) If deregulation raises incomes, income growth is itself an **outcome** of the instrument. Controlling "
        "for it removes part of the effect you want to measure (a 'bad control'); not controlling for it violates "
        "the exclusion restriction (I5).",
        [r"E(\hat\alpha_1)=\beta_1+\beta_2\,\hat\gamma_{\Delta y,\Delta c}"],
    )

# --- Topic 2c ------------------------------------------------------------------------------------------------
with tab_iv:
    section("Topic 2c", "Instrumental variables in practice")
    exercise(
        "I1 · Reduced form", "Easy",
        "The reduced-form coefficient of house price growth on the deregulation index is 0.0103. (a) Interpret it. "
        "(b) How much faster do prices grow per year when a state goes from fully closed (0) to fully open (4)? "
        "(c) The lecture says: no effect in the reduced form ⇒ no effect, period. Why?",
        "(a) Each restriction lifted raises house price growth in the following year by about **1.03 percentage "
        "points**, holding county and year effects and the controls fixed.\n\n"
        "(b) 4 × 0.0103 = 0.0412 log points, about **4.1 pp** per year (exactly e^0.0412 − 1 ≈ 4.2%).\n\n"
        "(c) Under the exclusion restriction the reduced form equals β · π. With a relevant instrument (π ≠ 0), a "
        "zero reduced form means β = 0.",
    )
    exercise(
        "I2 · The Wald estimator", "Medium",
        "With one endogenous regressor and one instrument, β̂_IV = π̂_yz / π̂_xz. Using β̂_IV = 0.141 and the reduced "
        "form 0.0103, back out the implied first stage π̂_xz and interpret it. Why does the paper still report 2SLS "
        "rather than this ratio?",
        "π̂_xz = 0.0103 / 0.141 ≈ **0.073**: each restriction lifted raises mortgage credit growth by about 7.3 pp. "
        "The interpretation (as in the lecture's Mroz example): if the exclusion restriction holds, deregulation "
        "raises prices by 1 pp *only because* it raises credit growth by 7.3 pp. Caveat: the two published tables "
        "use slightly different samples (12,214 vs. 11,107 county-years), so the ratio is approximate. Also, a ratio "
        "of two separately estimated coefficients has no ready-made standard error, while 2SLS provides one.\n\n"
        "Why not the 2.8 pp of the placebo chart on the Method page? That first stage is the paper's Table 2: "
        "unweighted, with lagged credit growth among the controls and errors clustered by state. The first stage "
        "behind 0.141 is weighted by state and uses Table 5's controls. Same idea, different regression, so the "
        "two numbers need not match.",
        [r"\hat\beta_{IV}=\frac{\hat\pi_{yz}}{\hat\pi_{xz}}\;\Rightarrow\;\hat\pi_{xz}=\frac{0.0103}{0.141}\approx 0.073"],
    )
    exercise(
        "I3 · How strong is the instrument?", "Hard",
        "In Exercise 3 you showed that in the bivariate model Avar(β̂_IV)/Avar(β̂_OLS) = 1/ρ²_xz and 1/F = 1/ρ²_xz − 1 "
        "per observation, so with N observations F ≈ N ρ²_xz / (1 − ρ²_xz). (a) Use F = 10.2 and N = 11,107 to compute "
        "the (partial) correlation ρ_xz between deregulation and credit growth. (b) By how much should the IV "
        "standard error exceed the OLS one? Compare with the actual ratio 0.069 / 0.001. (c) Using the rule that the "
        "bias of 2SLS relative to OLS is about 1/F, how large is it with F = 10.2 and with F = 4.3, and in which "
        "direction?",
        "(a) ρ²_xz = F / (N + F) = 10.2 / 11,117 ≈ 0.00092, so ρ_xz ≈ **0.030**: deregulation explains less than 0.1% "
        "of the variation in credit growth (after fixed effects and controls).\n\n"
        "(b) SE ratio ≈ 1/ρ_xz ≈ **33**. The actual ratio is 69: same order of magnitude, the rest comes from what "
        "the simple formula ignores (weights, HAC errors, different residual variances of OLS and IV).\n\n"
        "(c) About 1/10.2 ≈ **10%** and 1/4.3 ≈ **23%** of the OLS bias. 2SLS is biased **towards OLS** (0.005), so a "
        "weak instrument would make 0.141 too *small*, not too large.",
        [r"\rho_{xz}^2=\frac{F}{N+F}=\frac{10.2}{11{,}117}\approx 0.00092,\qquad "
         r"\frac{SE(\hat\beta_{IV})}{SE(\hat\beta_{OLS})}\approx\frac{1}{|\rho_{xz}|}\approx 33"],
    )
    exercise(
        "I4 · Whose effect?", "Medium",
        "IV estimates the effect for the compliers. (a) Who are the compliers here? (b) Give one reason why their "
        "effect could be larger than the average effect, which would help explain IV > OLS. (c) Which assumption "
        "is needed for this interpretation?",
        "(a) Counties whose mortgage credit actually rises when their state lifts restrictions: places where "
        "**commercial banks** (the only lenders covered by the law) matter and where out-of-state banks want to "
        "enter.\n\n"
        "(b) Out-of-state banks may enter where demand for loans is high and credit was scarce, for example fast-"
        "growing areas with tight supply of land, where extra credit mostly raises prices (see the elasticity "
        "exercise P4). Different compliers, different effects: don't extrapolate 0.141 to all US counties.\n\n"
        "(c) **Monotonicity**: lifting a restriction never *reduces* credit in a county (plus relevance, "
        "exogeneity and exclusion).",
    )
    exercise(
        "I5 · Violated exclusion restriction (same as Results, Question 3)", "Hard",
        "Interstate branching also made credit cheaper for small firms. Suppose deregulation raises house prices "
        "directly by δ > 0 (through local incomes), with first stage π > 0. Derive plim β̂_IV. If 0.3 pp of the "
        "1.03 pp reduced-form effect came through this channel, what would the true β be?",
        "The structural error contains δ·D, so Cov(D, ε) = δ Var(D) and plim β̂_IV = β + δ/π: **upward** bias. Since "
        "β̂_IV = θ/π (θ = reduced form), the bias share is δ/θ = 0.3/1.03 ≈ 0.29, so β ≈ 0.141 × (1 − 0.29) ≈ **0.10**.",
        [r"\operatorname{plim}\hat\beta_{IV}=\beta+\frac{\text{Cov}(D,\varepsilon)}{\text{Cov}(D,\Delta c)}"
         r"=\beta+\frac{\delta}{\pi},\qquad \beta=\hat\beta_{IV}\Bigl(1-\frac{\delta}{\theta}\Bigr)\approx 0.10"],
    )
    exercise(
        "I6 · Testing", "Hard",
        "(a) Describe how to test whether credit growth is endogenous with the (Durbin–Wu–)Hausman control-function "
        "approach. What does a rejection tell you, and what does it assume? (b) Can you test the exclusion "
        "restriction in the paper's specification? (c) The index adds up four separate restrictions. How could you "
        "use them to run an overidentification test, and what is its main weakness here?",
        "(a) Regress Δc on D and all exogenous variables, keep the residual ν̂, add it to the price equation and test "
        "δ = 0 (cluster the errors). Rejecting means OLS and IV differ significantly, so credit growth is "
        "endogenous; the coefficient on Δc in this regression equals 2SLS. The test is only valid if the instrument "
        "is valid.\n\n"
        "(b) No: with one instrument the model is just identified, and IV sets Z′e = 0 by construction.\n\n"
        "(c) Use the four restriction dummies as four instruments (over-identified, L − K = 3) and test with "
        "Sargan / Hansen J (NR² ~ χ²₃). Weakness: all four come from the same state decision, so if the timing of "
        "deregulation is related to local booms, all four are invalid **in the same way** and the test still "
        "passes. Also, each single restriction is a weaker instrument than the sum.",
        [r"\Delta p_{it}=\beta\,\Delta c_{it}+x_{it}'\beta_2+\delta\,\hat\nu_{it}+\varepsilon_{it},\qquad H_0:\delta=0"],
    )

# --- Topics 1d / 2a --------------------------------------------------------------------------------------------
with tab_inf:
    section("Topics 1d and 2a", "Hypothesis tests and standard errors")
    exercise(
        "T1 · t-test and confidence intervals", "Easy",
        "(a) Test H₀: β = 0 at the 5% level with the paper's SE (0.069) and with state-clustered SE (0.129). "
        "(b) Give both 95% confidence intervals. (c) The impulse responses on the Results page show 90% bands. Give "
        "the 90% interval with the paper's SE.",
        "(a) t = 0.141 / 0.069 = **2.04** > 1.96: reject. t = 0.141 / 0.129 = **1.09**: do not reject.\n\n"
        "(b) 0.141 ± 1.96 · 0.069 = **[0.006, 0.276]**; 0.141 ± 1.96 · 0.129 = **[−0.112, 0.394]**.\n\n"
        "(c) 0.141 ± 1.645 · 0.069 = **[0.027, 0.255]**. A 90% band is narrower, so it excludes zero more easily: "
        "keep that in mind when reading the chart.",
    )
    exercise(
        "T2 · Is t = 2.04 enough?", "Medium",
        "The lecture cites Lee, McCrary, Moreira & Porter (2022): F > 10 controls the bias, but for a true 5% t-test "
        "with ±1.96 you need F > 104.7. (a) What does this imply for the paper's t = 2.04 with F = 10.2? (b) Which two "
        "alternatives does the lecture recommend? (c) Our Anderson–Rubin 95% set is [0.05, 0.44] with county "
        "errors and [−0.03, 3.00] with state-clustered errors. What do you conclude?",
        "(a) With F = 10.2 the usual ±1.96 rejects too often; the critical value has to be larger than 1.96, so "
        "t = 2.04 is **not enough** for significance at a true 5% level.\n\n"
        "(b) The **tF** procedure (critical values that depend smoothly on F) or **Anderson–Rubin** confidence sets, "
        "valid however weak the instrument.\n\n"
        "(c) With the paper's errors the effect is positive even with weak-instrument-robust inference. Once "
        "counties in the same state may share shocks, zero is inside and the set is essentially unbounded "
        "above: the data cannot pin down the effect.",
    )
    exercise(
        "T3 · How big is the cluster problem?", "Medium",
        "The instrument varies only at the state level. Use the Moulton approximation "
        "Var_cluster / Var_naive ≈ 1 + (m − 1) ρ_x ρ_u with on average m ≈ 1,018 / 50 ≈ 20 counties per state. Which "
        "residual correlation ρ_u is implied by the two standard errors (ρ_x = 1 because the instrument is constant "
        "within a state)?",
        "Variance ratio (0.129 / 0.069)² ≈ **3.50**, so ρ_u ≈ (3.50 − 1) / 19 ≈ **0.13**. Small, but multiplied by "
        "20 counties per state it more than triples the variance: about 1,000 counties carry the information of "
        "far fewer independent observations. Back-of-the-envelope only: the formula assumes equal cluster sizes and "
        "ignores weights and the HAC correction.",
        [r"\frac{\text{Var}_{cl}}{\text{Var}_{naive}}\approx 1+(\bar m-1)\rho_x\rho_u"
         r"\;\Rightarrow\;\rho_u\approx\frac{(0.129/0.069)^2-1}{20-1}\approx 0.13"],
    )
    exercise(
        "T4 · Comparing two estimates", "Hard",
        "With FHFA prices the IV estimate is 0.054 (SE 0.058), with Moody's prices on the same counties 0.169 "
        "(SE 0.092). Test whether they differ, assuming independence. Why is the assumption wrong here, and in which "
        "direction does it bias the test?",
        "Difference 0.115, SE = √(0.058² + 0.092²) ≈ **0.109**, t ≈ **1.06**: not significant. But both estimates use "
        "the same counties, years and first stage, so they are **positively correlated**: Var(a − b) = Var(a) + "
        "Var(b) − 2 Cov(a, b). Ignoring the covariance overstates the SE, so the test is too conservative. A proper "
        "test stacks both equations with jointly clustered errors (or bootstraps).",
    )
    exercise(
        "T5 · Interaction term", "Medium",
        "The reduced form with interaction is Δp = 0.0243 · D − 0.0084 · D × e + …, with e the Saiz supply "
        "elasticity. (a) Marginal effect of one restriction lifted at e = 1 and e = 2.5? (b) Above which e is it "
        "negative? (c) What do you need for the standard error at e = 1, and how would you test H₀: "
        "b₁ + 1 · b₂ = 0 in R or Stata?",
        "(a) 0.0243 − 0.0084 e: **0.0159** (1.6 pp) at e = 1 and **0.0033** (0.3 pp) at e = 2.5.\n\n"
        "(b) 0.0243 / 0.0084 ≈ **2.9**. Beyond that the linear form predicts falling prices; read it as no effect.\n\n"
        "(c) Var(b₁ + e b₂) = Var(b₁) + e² Var(b₂) + 2e Cov(b₁, b₂): you need the **covariance** (not in the published "
        "table). Test with `lincom D + 1*D_x_e` in Stata or `linearHypothesis(m, \"D + D_x_e = 0\")` in R, the same "
        "logic as the β_business = β_science test in Exercise 2.",
        [r"\frac{\partial\Delta p}{\partial D}=b_1+b_2e,\qquad "
         r"\text{Var}(b_1+b_2e)=\text{Var}(b_1)+e^2\text{Var}(b_2)+2e\,\text{Cov}(b_1,b_2)"],
    )

# --- Topic 2d ------------------------------------------------------------------------------------------------
with tab_panel:
    section("Topic 2d", "Panel data")
    exercise(
        "P1 · Why county fixed effects?", "Medium",
        "Write α_i for everything fixed about county i (land scarcity, coast, climate). (a) Why is pooled OLS "
        "inconsistent here, in the spirit of Mundlak's farmer example in Exercise 4? (b) Which of random effects, "
        "fixed effects and first differences are consistent, and under which assumptions? (c) Why do the year "
        "effects δ_t matter in 1994–2005?",
        "(a) Like soil quality affects the farmer's labour choice, α_i affects both credit and prices: scarce land "
        "attracts lending and raises prices. So Cov(Δc_it, α_i) ≠ 0 and pooled OLS is inconsistent.\n\n"
        "(b) **Random effects** needs Cov(x_it, α_i) = 0: violated. **Fixed effects** and **first differences** "
        "remove α_i and are consistent under strict exogeneity (FE) or Cov(Δx_it, Δε_it) = 0 (FD).\n\n"
        "(c) Nationwide shocks, such as falling mortgage rates, raised credit and prices everywhere at the same "
        "time. Year effects remove them, so identification only comes from states deregulating at different "
        "times.",
    )
    exercise(
        "P2 · Lagged dependent variable", "Hard",
        "The equation includes last year's price growth Δp_{i,t−1}. (a) The lecture says strict exogeneity rules "
        "out lagged dependent variables. Why? (b) With fixed effects and T periods, the within estimator of ρ has "
        "Nickell bias ≈ −(1 + ρ)/(T − 1). With ρ̂ = 0.507 and T ≈ 11, what is the bias-corrected ρ? (c) What does "
        "that do to the long-run effect β/(1 − ρ)? (d) How could you fix the problem?",
        "(a) Strict exogeneity needs Cov(x_is, ε_it) = 0 for all s, t. With Δp_{i,t−1} as regressor, the regressor at "
        "t + 1 is Δp_it, which contains ε_it. After demeaning, the mean of the lagged dependent variable is "
        "correlated with the demeaned error.\n\n"
        "(b) Solve 0.507 = ρ − (1 + ρ)/10: ρ = (0.507 + 0.1)/0.9 ≈ **0.67** (bias ≈ −0.17).\n\n"
        "(c) β/(1 − ρ) rises from 0.141/0.493 ≈ **0.29** to 0.141/0.326 ≈ **0.43**: the long-run effect could be "
        "half again as large. (The approximation is for a simple AR(1); treat it as an order of magnitude.)\n\n"
        "(d) Take first differences and instrument the differenced lag with Δp_{i,t−2} (Anderson–Hsiao) or with "
        "further lags (GMM, which the authors use in an addendum to the paper), or drop the lag (our robustness "
        "check: the effect rises to 0.315).",
        [r"\hat\rho\approx\rho-\frac{1+\rho}{T-1}\;\Rightarrow\;\rho\approx\frac{0.507+0.1}{0.9}\approx 0.67,"
         r"\qquad\frac{0.141}{1-0.67}\approx 0.43"],
    )
    exercise(
        "P3 · Dynamics", "Medium",
        "Take the model Δp_t = β Δc_t + ρ Δp_{t−1} with β = 0.141 and ρ = 0.507 as given. (a) Credit growth rises by "
        "1 pp in year 0 only. Give the extra price growth in years 0–3 and the total effect on the price level. "
        "(b) What if credit growth rises by 1 pp permanently? (c) After how many years has a one-off effect "
        "halved?",
        "(a) Δp_t = β ρ^t: **0.141, 0.072, 0.036, 0.018** pp. Level effect: β / (1 − ρ) = 0.141 / 0.493 ≈ **0.29%**.\n\n"
        "(b) The same number becomes a growth effect: **0.29 pp per year** in the long run.\n\n"
        "(c) ρ^h = 0.5 ⇒ h = ln 0.5 / ln 0.507 ≈ **1.0 year**. (With the corrected ρ ≈ 0.67 from P2: about 1.8 years.)",
        [r"\sum_{t=0}^{\infty}\beta\rho^t=\frac{\beta}{1-\rho}=\frac{0.141}{0.493}\approx 0.29,\qquad "
         r"h_{1/2}=\frac{\ln 0.5}{\ln 0.507}\approx 1.02"],
    )
    exercise(
        "P4 · Design a test", "Hard",
        "Propose one test, with data that exist for US counties, that could detect the small-business channel of "
        "I5. What result would worry you?",
        "(1) Run the reduced form with county **income or small-business employment growth** as outcome; a "
        "positive effect of D signals a direct channel. (2) Run it for **rents**: if deregulation works only "
        "through mortgage credit for buyers, rents should react much less than prices. (3) In counties where "
        "commercial banks hold only a small share of mortgages, the first stage is weak, so the reduced form "
        "should be small too; a large reduced form there would worry you.",
    )

st.caption("All numbers come from our replication (paper/tables/*.tex). Exercise structure follows the course topics "
           "2b–2d and Exercises 2–4. Rules of thumb (1/F, Moulton, Nickell) are approximations. B1 was checked "
           "with a simulation.")
footer()
