# UST10Y Macro Ontology
## Nominal 10-year U.S. Treasury constant-maturity yield

**Ontology identifier:** `ONTOLOGY_US_UST10Y`  
**Series identifier:** `UST10Y`  
**Canonical public series:** Federal Reserve H.15 / FRED `DGS10`  
**As-of date:** 2026-12-30  
**Research status:** Initial research ontology; evidence-backed framework, not a fully populated historical database  
**Scope:** United States; nominal Treasury curve; daily market observations and macro-financial transmission

---

## 0. Executive definition and modeling rules

UST10Y is the annualized nominal market yield, expressed in percent per annum, at the 10-year point of the U.S. Treasury nominal constant-maturity curve. The commonly used FRED series `DGS10` is daily, not seasonally adjusted, and sourced from the Board of Governors' H.15 Selected Interest Rates release.

**Important distinction:** `DGS10` is not the yield on one uniquely identified 10-year Treasury note. It is an interpolated constant-maturity point on a yield curve. It can therefore exist on a day when no individual outstanding security has exactly ten years remaining. Keep these objects separate:

1. The economic concept: long-term nominal U.S. risk-free benchmark interest rate.
2. The statistical series: `DGS10`, a daily constant-maturity observation.
3. The curve point: the 10-year point on the nominal Treasury par-yield curve.
4. The securities: individual 10-year Treasury notes and reopenings, each with its own coupon, issue date, maturity, price and yield.
5. The model-derived components: expected future short rates, inflation compensation, real-rate expectations and term premiums. These are estimates, not directly observed components of DGS10.

The nominal 10-year yield is best analyzed as a joint outcome of (a) the expected path of future short-term nominal rates and (b) compensation for bearing duration, inflation and other risks. A useful conceptual identity is:

`Nominal 10Y yield ≈ expected average future short rate + 10Y term premium`

A complementary decomposition is:

`Nominal 10Y yield ≈ expected average real short rate + expected inflation + real term premium + inflation-risk premium + model / liquidity / convexity residual`

These are analytical decompositions, not independently observable accounting identities. Definitions vary across models; components must be tagged with model name, vintage, sample and methodology. Do not add components from incompatible models.

### 0.1 Epistemic labels

Use the following status vocabulary throughout this ontology:

- `OBSERVED`: directly published market or statistical observation.
- `MATHEMATICAL_IDENTITY`: exact definition or arithmetic relation.
- `ACCOUNTING_IDENTITY`: exact accounting relation.
- `CONTRACTUAL_MECHANISM`: follows from security or contract terms.
- `THEORETICAL_MECHANISM`: supported by economic theory but not necessarily identified in the specific episode.
- `EMPIRICALLY_IDENTIFIED_CAUSAL_EFFECT`: causal effect supported by an appropriate identification design.
- `STATISTICAL_ASSOCIATION`: measured association; not proof of causation.
- `PREDICTIVE_RELATIONSHIP`: demonstrated predictive usefulness in a defined sample/model.
- `UNTESTED_HYPOTHESIS`: plausible but not yet established.
- `MODEL_ESTIMATE`: estimate that depends on a statistical or term-structure model.
- `CONTEXTUAL`: relevant background that is not itself a causal claim.

### 0.2 Sign convention

A higher yield means a lower price for an existing fixed-coupon bond, all else equal. A yield increase is generally adverse for the market value of existing fixed-rate duration assets and tends to raise benchmark borrowing costs, but the eventual macroeconomic and investment effect depends on why the yield moved, what was already priced, the maturity of the exposure, hedges, convexity and the policy response.

---

## 1. Series identity and measurement

| Attribute | Value |
|---|---|
| `series_id` | `UST10Y` |
| Primary ticker / mnemonic | `DGS10` |
| Series title | Market Yield on U.S. Treasury Securities at 10-Year Constant Maturity, Quoted on an Investment Basis |
| Publisher / originating source | Board of Governors of the Federal Reserve System; H.15 Selected Interest Rates |
| Distribution platform | Federal Reserve Bank of St. Louis, FRED |
| Frequency | Daily |
| Units | Percent per annum |
| Seasonal adjustment | Not seasonally adjusted |
| Geography | United States |
| Instrument class | Nominal U.S. Treasury securities |
| Maturity point | Constant 10-year maturity |
| Observation type | Market-based yield-curve estimate |
| Primary source URL | https://fred.stlouisfed.org/series/DGS10 |
| Methodology | Treasury constant-maturity yield curve methodology; H.15 notes |
| Release / source URL | https://www.federalreserve.gov/releases/h15/ |
| Methodology URL | https://home.treasury.gov/resource-center/data-chart-center/interest-rates/pages/textview?type=daily_treasury_yield_curve |

### 1.1 How the observation is constructed

The constant-maturity nominal yields are interpolated by the U.S. Treasury from the daily nominal Treasury yield curve. The curve is based on closing market bid yields on actively traded over-the-counter Treasury securities; market quotations are compiled from dealer quotations. A fixed 10-year maturity yield is read from the fitted curve even when no outstanding security has exactly ten years remaining.

The Treasury's current curve methodology describes indicative bid-side quotations for recently auctioned securities, obtained from the Federal Reserve Bank of New York at or near the daily close, converted to yields and used to construct a fitted par curve. The methodology is subject to revision. Do not treat the constant-maturity rate as a transaction price or as the yield of a single on-the-run issue.

### 1.2 Related series and instruments

| Object | Identifier / source | Role |
|---|---|---|
| 10-year nominal constant maturity | `DGS10` | Primary target series |
| 2-year nominal constant maturity | `DGS2` | Policy-sensitive curve comparison |
| 5-year nominal constant maturity | `DGS5` | Intermediate curve point |
| 30-year nominal constant maturity | `DGS30` | Long-end curve comparison |
| 3-month Treasury bill | `DTB3` / relevant H.15 series | Short-rate / policy anchor proxy |
| Effective federal funds rate | `EFFR` | Realized overnight policy-market rate |
| 10-year Treasury inflation-indexed constant maturity | `DFII10` | Real-yield comparator |
| 10-year breakeven inflation | `T10YIE` | Nominal minus TIPS yield proxy |
| 10-year expected inflation / inflation compensation | Model / survey-specific | Expected inflation plus inflation risk and liquidity effects |
| 10-year ACM term premium | NY Fed ACM data | Model-estimated term premium |
| 10-year Kim-Wright term premium | Federal Reserve model data | Alternative model-estimated decomposition |
| 10-year zero-coupon yield | Gürkaynak-Sack-Wright (GSW) | Zero-coupon curve / model input |
| Treasury auction results | U.S. Treasury Fiscal Data | Supply, auction demand and issue characteristics |
| Foreign Treasury holdings / flows | Treasury TIC | Foreign holdings and cross-border flow context |

**Do not equate** `DGS10`, the 10-year par yield, a 10-year zero-coupon yield, an on-the-run 10-year note yield, a 10-year TIPS real yield, or a model-implied expected short-rate average. They are related but distinct.

---

## 2. Core entity ontology — what exists?

Entity records below are canonical ontology seeds. IDs are proposed stable identifiers; reconcile them with the master ontology before insertion.

| Entity ID | Entity name | Type | Definition / role |
|---|---|---|---|
| `ent_ust10y_series` | UST10Y / DGS10 | `MACRO_FINANCIAL_SERIES` | Daily nominal 10-year constant-maturity Treasury yield series. |
| `ent_ust10y_concept` | 10-year nominal Treasury yield | `FINANCIAL_CONCEPT` | Nominal annualized yield at the 10-year point of the U.S. Treasury curve. |
| `ent_ust_nominal_curve` | U.S. nominal Treasury yield curve | `CURVE` | Relationship between remaining maturity and nominal Treasury yields. |
| `ent_ust10y_par_point` | 10-year par curve point | `CURVE_POINT` | Interpolated par yield at exactly ten years to maturity. |
| `ent_ust10y_note` | 10-year Treasury note | `FINANCIAL_INSTRUMENT_CLASS` | Marketable U.S. Treasury note with ten-year original maturity. |
| `ent_treasury` | U.S. Department of the Treasury | `GOVERNMENT_INSTITUTION` | Issuer and debt manager for marketable Treasury securities. |
| `ent_fed` | Federal Reserve System | `CENTRAL_BANK` | Conducts monetary policy and influences expected short rates and financial conditions. |
| `ent_fomc` | Federal Open Market Committee | `POLICY_BODY` | Sets the target range for the federal funds rate and communicates policy guidance. |
| `ent_frbny` | Federal Reserve Bank of New York | `CENTRAL_BANK_BRANCH` | Provides market operations and quotation-related inputs / market infrastructure functions. |
| `ent_fred` | Federal Reserve Bank of St. Louis FRED | `DATA_DISTRIBUTOR` | Distributes the DGS10 series and metadata. |
| `ent_bls` | Bureau of Labor Statistics | `STATISTICAL_INSTITUTION` | Publishes CPI, employment and other labor-price statistics relevant to yield formation. |
| `ent_bea` | Bureau of Economic Analysis | `STATISTICAL_INSTITUTION` | Publishes GDP, PCE and national-account data. |
| `ent_congress` | U.S. Congress | `GOVERNMENT_INSTITUTION` | Determines fiscal and debt-limit legislation. |
| `ent_us_govt_debt` | U.S. federal debt | `SOVEREIGN_LIABILITY` | Government debt stock and maturity composition. |
| `ent_fed_funds` | Federal funds rate | `INTEREST_RATE` | Overnight interbank reserve-market rate and policy implementation reference. |
| `ent_expected_short_rates` | Expected future short-term nominal rates | `EXPECTATION_VARIABLE` | Market-implied expected path / average of future short rates. |
| `ent_term_premium` | 10-year term premium | `MODEL_ESTIMATED_VARIABLE` | Compensation for bearing long-duration interest-rate risk, as defined by a model. |
| `ent_real_yield` | 10-year real Treasury yield | `MARKET_YIELD` | Yield on inflation-indexed Treasury curve at 10-year maturity. |
| `ent_breakeven` | 10-year breakeven inflation | `MARKET_DERIVED_SPREAD` | Nominal Treasury yield less comparable TIPS real yield; includes inflation-risk and liquidity effects. |
| `ent_inflation_expectations` | Expected inflation | `EXPECTATION_VARIABLE` | Expected future price inflation over a specified horizon. |
| `ent_inflation_risk_premium` | Inflation risk premium | `RISK_PREMIUM` | Compensation for uncertainty about future inflation. |
| `ent_real_term_premium` | Real term premium | `RISK_PREMIUM` | Compensation for uncertainty in future real rates / real duration. |
| `ent_duration_supply` | Net duration supply to private investors | `MARKET_SUPPLY_VARIABLE` | Duration risk the non-central-bank sector must absorb after issuance, redemptions and official holdings. |
| `ent_qe` | Quantitative easing | `MONETARY_POLICY_TOOL` | Central-bank purchases of longer-term assets that can affect duration supply and term premiums. |
| `ent_qt` | Quantitative tightening | `MONETARY_POLICY_TOOL` | Reduction / runoff of central-bank securities holdings. |
| `ent_tips` | Treasury Inflation-Protected Securities | `FINANCIAL_INSTRUMENT_CLASS` | Inflation-indexed Treasury securities used to infer real yields and inflation compensation. |
| `ent_dollar` | U.S. dollar | `CURRENCY` | Currency denomination and global funding / reserve asset. |
| `ent_oil` | Crude oil | `COMMODITY` | Energy input and potential inflation shock source. |
| `ent_equities` | U.S. equities | `ASSET_CLASS` | Risk assets sensitive to discount rates, earnings and risk appetite. |
| `ent_mortgage_rates` | U.S. mortgage rates | `INTEREST_RATE` | Household mortgage borrowing rates, commonly benchmarked partly to longer Treasury / swap rates. |
| `ent_corporate_spreads` | Corporate credit spreads | `CREDIT_MARKET_VARIABLE` | Yield premium of corporate debt over comparable government benchmarks. |
| `ent_housing` | U.S. housing activity | `ECONOMIC_SECTOR` | Housing demand, construction, transactions and residential investment. |
| `ent_business_capex` | Business fixed investment | `ECONOMIC_VARIABLE` | Corporate capital expenditure and investment activity. |
| `ent_bank_lending` | Bank lending conditions | `FINANCIAL_CONDITION` | Availability and price of credit to households and firms. |
| `ent_foreign_investors` | Foreign Treasury investors | `INVESTOR_CLASS` | Foreign official and private holders / purchasers of Treasury securities. |
| `ent_domestic_investors` | Domestic Treasury investors | `INVESTOR_CLASS` | U.S. households, funds, banks, insurers, pensions, dealers and other holders. |
| `ent_primary_dealers` | Primary dealers | `MARKET_INTERMEDIARY` | Dealers that intermediate Treasury issuance and secondary-market liquidity. |
| `ent_pension_insurers` | Pension funds and insurers | `INVESTOR_CLASS` | Long-duration investors with liability-matching demand. |
| `ent_money_managers` | Asset managers and bond funds | `INVESTOR_CLASS` | Investors allocating duration across fixed-income portfolios. |
| `ent_repo` | Treasury repo market | `FUNDING_MARKET` | Secured financing market supporting Treasury inventory and arbitrage. |
| `ent_term_structure` | Term structure of interest rates | `FINANCIAL_CONCEPT` | Maturity-yield relationship across debt instruments. |
| `ent_fiscal_deficit` | U.S. federal fiscal deficit | `FISCAL_VARIABLE` | Government outlays less receipts over a period. |
| `ent_growth` | Expected real economic growth | `MACRO_EXPECTATION` | Expected future real activity / productivity growth. |
| `ent_uncertainty` | Macro and rate uncertainty | `RISK_VARIABLE` | Uncertainty about inflation, policy, growth, fiscal outcomes and yields. |
| `ent_safe_haven` | Safe-haven demand | `MARKET_STATE` | Demand for liquid high-quality assets during risk-off episodes. |
| `ent_global_rates` | Foreign sovereign long-term yields | `MARKET_VARIABLE` | Competing global duration yields influencing cross-border allocation. |
| `ent_usd_fx` | Broad U.S. dollar index | `FX_INDEX` | Dollar exchange value; affected by relative expected rates and risk conditions. |

### 2.1 Distinguish concept, measure and data series

- `ent_ust10y_concept` is the economic / financial concept.
- `ent_ust10y_par_point` is the curve point produced by curve construction.
- `ent_ust10y_series` is the published daily numerical series `DGS10`.
- An individual Treasury note is a specific security with its own coupon and maturity; it is not the series itself.

### 2.2 Additional macro variables to link

Core explanatory and diagnostic variables:

- Inflation: CPI, core CPI, PCE price index, core PCE, PPI, wage growth, inflation swaps and survey expectations.
- Activity: real GDP, GDPNow / nowcasts, ISM / PMI, industrial production, retail sales, payrolls, unemployment, vacancies, productivity and unit labor costs.
- Policy: federal funds target range, EFFR, FOMC statements, Summary of Economic Projections, speeches, balance-sheet runoff / reinvestment policy.
- Fiscal: deficit, Treasury borrowing estimates, coupon issuance, bill share, debt outstanding, debt maturity profile, interest expense, tax receipts and fiscal legislation.
- Curve / rates: 3m, 2y, 5y, 10y, 20y and 30y yields; 2s10s and 5s30s slopes; forward rates; swap rates; OIS; SOFR.
- Inflation compensation: 5y and 10y breakevens, 5y5y forward inflation compensation, TIPS real yields.
- Risk / liquidity: MOVE index, Treasury bid-ask spreads, market depth, repo rates, fails, dealer inventories, auction tails, bid-to-cover and indirect bidder shares.
- Global: Bund, JGB and gilt yields; foreign exchange; foreign official holdings; cross-border flows; global risk aversion.
- Asset-market outcomes: mortgage rates, investment-grade and high-yield spreads, equity valuation multiples, REITs, gold, USD and credit availability.

---

## 3. Relationship ontology

Use the controlled vocabulary from the master ontology. Every material relationship should be a separately stored record with validity dates, evidence links and verification status.

| Subject | Predicate | Object | Interpretation | Type / epistemic status |
|---|---|---|---|---|
| `ent_ust10y_series` | `MEASURES` | `ent_ust10y_concept` | DGS10 measures the 10-year nominal constant-maturity yield concept. | Mathematical / measurement |
| `ent_ust10y_series` | `PUBLISHED_BY` | `ent_fed` | Series originates in Federal Reserve H.15 data. | Institutional |
| `ent_fred` | `DISTRIBUTES`* | `ent_ust10y_series` | FRED distributes the series. | Institutional; `DISTRIBUTES` may be added to vocabulary |
| `ent_ust10y_par_point` | `PART_OF` | `ent_ust_nominal_curve` | 10-year point belongs to the nominal curve. | Hierarchical |
| `ent_ust10y_note` | `IS_A` | `ent_ust_nominal_curve`* | Note is an instrument represented in the curve input universe, not itself the curve. | Structural; use more precise `CONTRIBUTES_TO` if available |
| `ent_treasury` | `ISSUES` | `ent_ust10y_note` | Treasury issues 10-year notes. | Contractual |
| `ent_ust10y_series` | `CORRELATES_WITH` | `ent_real_yield` | Nominal and real yields commonly co-move. | Statistical |
| `ent_ust10y_series` | `DERIVED_FROM` | `ent_real_yield` + `ent_breakeven` | Approximate nominal-real decomposition; not exact for all curve conventions. | Mathematical approximation |
| `ent_ust10y_series` | `INFLUENCED_BY`* | `ent_expected_short_rates` | Expected future short-rate path influences the yield. | Theoretical / empirical |
| `ent_ust10y_series` | `INFLUENCED_BY`* | `ent_term_premium` | Term premium influences the yield. | Theoretical / model-based |
| `ent_fomc` | `INFLUENCES` | `ent_fed_funds` | FOMC sets target range and influences overnight rates. | Policy / institutional |
| `ent_fed_funds` | `INFLUENCES` | `ent_expected_short_rates` | Current and expected policy shape the expected short-rate path. | Theoretical / empirical |
| `ent_treasury` | `ISSUES` | `ent_us_govt_debt` | Treasury finances federal government through debt issuance. | Contractual |
| `ent_duration_supply` | `INFLUENCES` | `ent_term_premium` | Greater duration supply to private investors can raise required compensation, conditional on demand and risk-bearing capacity. | Theoretical / empirical; conditional |
| `ent_qe` | `INFLUENCES` | `ent_duration_supply` | Purchases reduce duration held by private investors, all else equal. | Theoretical / empirical |
| `ent_qt` | `INFLUENCES` | `ent_duration_supply` | Runoff increases duration to be absorbed by private investors, all else equal. | Theoretical / empirical |
| `ent_inflation_expectations` | `INFLUENCES` | `ent_expected_short_rates` | Persistent expected inflation can raise expected nominal policy rates. | Conditional causal hypothesis |
| `ent_inflation_expectations` | `INFLUENCES` | `ent_breakeven` | Expected inflation is one component of inflation compensation. | Theoretical / model-based |
| `ent_growth` | `INFLUENCES` | `ent_expected_short_rates` | Stronger expected real growth may raise expected real short rates and policy rates. | Conditional causal hypothesis |
| `ent_uncertainty` | `INFLUENCES` | `ent_term_premium` | Higher uncertainty can increase required compensation, though safe-haven demand may offset it. | Conditional causal hypothesis |
| `ent_safe_haven` | `INFLUENCES` | `ent_ust10y_series` | Flight-to-quality buying tends to raise Treasury prices and lower yields. | Conditional causal hypothesis |
| `ent_foreign_investors` | `INFLUENCES` | `ent_duration_supply` | Foreign demand affects the amount of duration absorbed by other investors. | Market mechanism |
| `ent_primary_dealers` | `MEDIATES` | `ent_duration_supply` | Dealer intermediation transmits issuance and client demand into market clearing. | Market mechanism |
| `ent_repo` | `INFLUENCES` | `ent_ust10y_series` | Funding constraints / repo dislocations can affect relative-value demand and liquidity. | Conditional market mechanism |
| `ent_ust10y_series` | `INFLUENCES` | `ent_mortgage_rates` | Long Treasury yields are one benchmark input to mortgage rates. | Empirical association / transmission |
| `ent_ust10y_series` | `INFLUENCES` | `ent_corporate_spreads`* | Treasury yield is a benchmark component of corporate yields; spread is a separate risk premium. | Benchmark arithmetic plus market transmission |
| `ent_ust10y_series` | `INFLUENCES` | `ent_equities` | Higher discount rates can compress equity valuations, conditional on earnings and risk premia. | Conditional causal hypothesis |
| `ent_ust10y_series` | `INFLUENCES` | `ent_housing` | Mortgage-rate transmission affects affordability and housing demand. | Conditional causal hypothesis |
| `ent_ust10y_series` | `INFLUENCES` | `ent_business_capex` | Higher long-term financing costs can reduce marginal investment. | Conditional causal hypothesis |
| `ent_ust10y_series` | `INFLUENCES` | `ent_usd_fx` | Relative yields may affect dollar demand; global risk and policy expectations matter. | Conditional / statistical |
| `ent_tips` | `SUBSTITUTES_FOR` | `ent_ust10y_note` | TIPS and nominal notes are alternative Treasury duration exposures with different inflation cash flows. | Instrument / portfolio relation |

`*` If the master schema does not contain the predicate shown, use the closest controlled predicate only if semantically valid, or add a vocabulary extension with documentation. Do not silently force a false `IS_A` relation.

### 3.1 Relationship record example

```json
{
  "relationship_id": "rel_ust10y_001",
  "subject_entity_id": "ent_ust10y_series",
  "predicate": "MEASURES",
  "object_entity_id": "ent_ust10y_concept",
  "relationship_description": "DGS10 is the daily published measure of the nominal Treasury constant-maturity yield at ten years.",
  "relationship_type": "mathematical",
  "direction": "subject_to_object",
  "magnitude": null,
  "magnitude_unit": null,
  "conditions": [],
  "economic_regimes": [],
  "geographic_scope": "United States",
  "valid_from": "1980-01-02",
  "valid_to": null,
  "first_known_at": null,
  "recorded_at": "2026-12-30",
  "supporting_evidence_ids": ["ev_fred_dgs10", "ev_fed_h15"],
  "contradicting_evidence_ids": [],
  "verification_status": "verified"
}
```

---

## 4. State ontology — what is happening?

### 4.1 Observation schema

Store each DGS10 observation as a raw observation. Do not overwrite it with transformations.

```json
{
  "observation_id": "obs_dgs10_YYYYMMDD",
  "series_id": "UST10Y",
  "observation_start": "YYYY-MM-DD",
  "observation_end": "YYYY-MM-DD",
  "value": null,
  "unit": "percent_per_annum",
  "previous_value": null,
  "change": null,
  "expected_value": null,
  "surprise": null,
  "transformation": "raw_daily_close_constant_maturity_yield",
  "publication_time": null,
  "ingestion_time": null,
  "vintage_date": null,
  "revision_of": null,
  "economic_regime_id": "",
  "associated_event_ids": [],
  "evidence_ids": ["ev_fred_dgs10"]
}
```

### 4.2 Derived observations

Calculate and preserve methodology for:

- Daily change in percentage points: `DGS10_t - DGS10_(t-1)`.
- Daily change in basis points: `100 * (DGS10_t - DGS10_(t-1))`.
- 5-, 20- and 60-trading-day changes.
- 1-, 3-, 6- and 12-month changes.
- Rolling volatility of daily yield changes.
- Rolling high / low and drawdown / rally from local extrema.
- 2s10s slope: `DGS10 - DGS2`.
- 5s30s slope: `DGS30 - DGS5`.
- 10-year nominal-real spread proxy: `DGS10 - DFII10`, with curve-construction caveats.
- 10-year term premium estimates (ACM, KW, CR) as separate model observations.
- Auction-event windows: yield change from pre-auction close to post-auction close; identify confounding releases.
- Macro surprise windows: change around CPI, payrolls, PCE, GDP, FOMC and Treasury refunding announcements.

### 4.3 State/event classes to investigate

1. **Inflation shocks:** CPI, PCE, wage and inflation-expectation surprises.
2. **Growth shocks:** payrolls, GDP, consumption, productivity and business surveys.
3. **Policy repricing:** FOMC decisions, forward guidance, speeches, dots and policy-path changes.
4. **Fiscal / supply shocks:** deficit projections, borrowing estimates, coupon issuance, refunding announcements, debt-limit events.
5. **Term-premium shocks:** uncertainty, duration supply, investor risk capacity, volatility and hedging demand.
6. **Global portfolio shocks:** foreign sovereign yields, currency hedging costs, foreign official and private flows.
7. **Safe-haven shocks:** geopolitical risk, financial stress, recession fears and market dislocations.
8. **Market-functioning shocks:** dealer balance-sheet constraints, repo stress, liquidity deterioration, forced selling and basis-trade deleveraging.
9. **Structural regime shifts:** inflation regime, monetary-policy regime, fiscal regime, central-bank balance-sheet regime and market regulation changes.

### 4.4 Historical episodes — research anchors, not causal conclusions

| Period / episode | Potential UST10Y relevance | Research treatment |
|---|---|---|
| 2008 global financial crisis | Safe-haven demand, policy easing, flight to liquidity, collapsing growth/inflation expectations | Separate expected-rate declines from term-premium and liquidity effects. |
| 2013 taper tantrum | Repricing of expected asset purchases and duration risk | Examine announcement windows, forward rates and term-premium estimates. |
| 2016–2018 normalization | Policy-rate expectations, growth/inflation repricing and balance-sheet policy | Distinguish realized hikes from expected future policy. |
| 2020 COVID shock | Safe-haven demand, emergency easing, QE, recession shock | Separate initial risk-off from subsequent policy / inflation repricing. |
| 2021–2022 inflation and tightening | Inflation surprises, expected policy repricing and real yields | Compare nominal yield, TIPS real yield, breakeven and term-premium estimates. |
| 2023 Treasury market repricing | Fiscal issuance expectations, term premium, dealer / market absorption and policy expectations | Use event studies and multiple term-premium models; do not attribute all movement to one cause. |
| 2024–2026 long-end repricing | Potentially changing fiscal, inflation, real-rate and duration-risk compensation | Test with current data and alternative model decompositions; do not assume one model is definitive. |

No episode should be assigned a single cause solely because it preceded a yield move. Store competing explanations and evidence.

---

## 5. Causal ontology — why does UST10Y move?

### 5.1 Primary decomposition

A practical first-pass model:

`y10_nominal = expected_average_short_nominal_rate_10y + term_premium_10y`

The term premium is not directly observable. NY Fed ACM, Federal Reserve Kim-Wright and other model estimates may differ because of model structure, input data, sample period and survey use. The expected-rate component is also model-dependent.

A more granular conceptual decomposition:

`y10_nominal ≈ expected_real_short_rate + expected_inflation + real_term_premium + inflation_risk_premium + residual`

The residual can absorb liquidity, convexity, tax, measurement and model effects depending on the methodology. Breakeven inflation is not a pure expectation of inflation: it can include inflation-risk and TIPS liquidity premia.

### 5.2 Causal mechanism records

The following are mechanism hypotheses / theoretical channels. Unless a specific identification study is linked, use `THEORETICAL_MECHANISM`, `STATISTICAL_ASSOCIATION` or `UNTESTED_HYPOTHESIS`, not `EMPIRICALLY_IDENTIFIED_CAUSAL_EFFECT`.

#### M01 — Expected Fed policy path

- **Cause:** Unexpectedly stronger inflation, labor-market tightness, demand or hawkish policy communication.
- **Effect:** Higher expected average nominal short rates over the 10-year horizon; UST10Y tends to rise.
- **Channel:** Data / communication → expected policy reaction function → OIS / futures / forward rates → Treasury curve.
- **Mediators:** Expected federal funds rate, OIS curve, 1y1y / 5y5y forwards, expected neutral rate.
- **Moderators:** Fed credibility, inflation persistence, labor-market slack, financial stability, policy reaction function, starting policy stance.
- **Conditions:** News changes the expected policy path rather than merely confirming what was priced.
- **Opposing / reversal conditions:** Growth collapse, disinflation, financial stress or dovish Fed reaction.
- **Lag:** Often immediate market repricing; real-economy transmission takes quarters.
- **Status:** `THEORETICAL_MECHANISM`; event-study evidence can identify specific announcement effects.

#### M02 — Expected real-rate / productivity / trend-growth channel

- **Cause:** Higher expected productivity, potential growth or real investment returns.
- **Effect:** Higher expected equilibrium real short rates and potentially higher UST10Y.
- **Channel:** Productivity / expected returns → investment demand and neutral real-rate expectations → expected real short rates → nominal yield.
- **Moderators:** Savings preferences, demographics, global capital flows, fiscal policy, risk aversion.
- **Conditions:** Growth improvement is persistent and not fully offset by lower inflation or a more dovish policy path.
- **Opposing conditions:** Productivity disappointment, recession risk, excess saving or safe-haven demand.
- **Status:** `THEORETICAL_MECHANISM`; long-run neutral-rate estimates are uncertain.

#### M03 — Inflation expectations and inflation-risk compensation

- **Cause:** Higher expected inflation or greater uncertainty about future inflation.
- **Effect:** Higher nominal yield through expected nominal policy rates and/or inflation-risk premium.
- **Channel:** Inflation shock → expected price level / policy response / inflation uncertainty → breakeven and nominal yields.
- **Mediators:** CPI/PCE expectations, survey expectations, inflation swaps, breakeven inflation, inflation risk premium.
- **Moderators:** Central-bank credibility, indexation, supply shocks, wage setting, fiscal-monetary interaction.
- **Conditions:** Shock is expected to persist or increase uncertainty; a transitory supply shock may have a smaller effect on long-horizon expectations.
- **Opposing conditions:** Credible disinflation, falling inflation expectations, weaker demand.
- **Status:** `THEORETICAL_MECHANISM` plus event-study evidence; breakevens are not pure expectations.

#### M04 — Real term premium / duration risk

- **Cause:** Greater uncertainty about future real rates, higher rate volatility, risk-bearing constraints or lower investor willingness to hold duration.
- **Effect:** Higher real term premium and higher UST10Y, all else equal.
- **Channel:** Uncertainty / risk capacity → required compensation for duration → lower bond price → higher yield.
- **Mediators:** MOVE, realized / implied rate volatility, dealer balance-sheet capacity, investor duration demand, hedging flows.
- **Moderators:** Pension / insurer demand, liability matching, convexity hedging, central-bank holdings, risk appetite.
- **Conditions:** Marginal investors require more compensation and demand does not absorb supply at unchanged yields.
- **Opposing conditions:** Strong duration demand, falling uncertainty, safe-haven flows, QE.
- **Status:** `THEORETICAL_MECHANISM` and `MODEL_ESTIMATE`; term premium is unobservable.

#### M05 — Fiscal issuance and net duration supply

- **Cause:** Larger expected deficits, increased coupon issuance or a change toward longer-maturity issuance.
- **Effect:** Potentially higher UST10Y term premium / yield.
- **Channel:** Treasury borrowing plan → coupon / duration supply → private-sector absorption and dealer intermediation → clearing price and yield.
- **Mediators:** Quarterly refunding, auction sizes, net marketable borrowing, weighted-average maturity, SOMA runoff / reinvestment.
- **Moderators:** Investor demand elasticity, foreign demand, Fed holdings, issuance composition, economic outlook, Treasury cash balance.
- **Conditions:** Additional duration must be absorbed by price-sensitive investors; demand may offset supply.
- **Opposing conditions:** Strong domestic / foreign demand, bill-heavy issuance, QE, safe-haven demand.
- **Status:** `THEORETICAL_MECHANISM`; empirical estimates are regime-dependent. A deficit increase does not mechanically imply a yield increase.

#### M06 — Quantitative easing / quantitative tightening

- **Cause:** Change in central-bank holdings of longer-duration Treasury securities.
- **Effect:** QE may lower term premium and long yields; QT may raise duration available to private investors and put upward pressure on term premium.
- **Channel:** Central-bank purchases / runoff → private duration supply → portfolio balance and scarcity / liquidity effects → yield.
- **Moderators:** Purchase maturity composition, expected policy path, market functioning, pace of runoff, investor demand.
- **Conditions:** Portfolio-balance and signaling channels are active; market participants believe the policy path is persistent.
- **Opposing conditions:** Policy signaling offsets portfolio-balance effect; private demand increases.
- **Status:** `THEORETICAL_MECHANISM`; event-study / model evidence should be attached by episode.

#### M07 — Safe-haven and liquidity demand

- **Cause:** Recession fears, geopolitical shock, financial instability or broad risk-off event.
- **Effect:** Treasury prices may rise and UST10Y may fall.
- **Channel:** Risk-off → demand for liquid high-quality collateral / duration → bond buying → lower yield.
- **Moderators:** Inflation risk, Treasury-specific fiscal concerns, funding stress, dollar funding needs, positioning.
- **Conditions:** Treasury safe-haven role dominates inflation or supply concerns.
- **Opposing conditions:** Inflationary supply shock, Treasury-market dysfunction, forced liquidation or concern about fiscal credibility.
- **Status:** `THEORETICAL_MECHANISM`; direction is conditional, not universal.

#### M08 — Global relative yields and cross-border portfolio allocation

- **Cause:** Changes in Bund / JGB / gilt yields, FX-hedging costs, foreign reserve management or currency expectations.
- **Effect:** Changes in foreign demand for Treasuries and UST10Y.
- **Channel:** Relative risk-adjusted returns → hedged / unhedged allocation → cross-border Treasury demand → yield.
- **Mediators:** TIC flows and holdings, FX basis, cross-currency basis, foreign sovereign curves, central-bank reserves.
- **Moderators:** Currency-hedging cost, reserve policy, capital controls, home bias, geopolitical constraints.
- **Conditions:** Investors can and do rebalance across markets.
- **Opposing conditions:** Safe-haven demand for Treasuries despite lower relative yield; hedging-cost changes.
- **Status:** `STATISTICAL_ASSOCIATION` / `THEORETICAL_MECHANISM`.

#### M09 — Auction demand, dealer intermediation and liquidity

- **Cause:** Weak auction demand, larger auction tails, concentrated dealer inventories, poor market depth or constrained balance sheets.
- **Effect:** Concession / higher yield may be required to clear issuance; secondary-market yields may rise.
- **Channel:** Auction supply → bids and dealer take-down → inventory / financing capacity → secondary-market price discovery.
- **Mediators:** Bid-to-cover, auction tail, indirect bidder share, dealer allotment, repo funding, bid-ask spread, market depth.
- **Moderators:** Auction size, market volatility, client demand, settlement dates, dealer balance-sheet capacity.
- **Conditions:** Demand is price-sensitive and dealer capacity is constrained.
- **Opposing conditions:** Strong end-investor demand and efficient intermediation.
- **Status:** `CONTRACTUAL_MECHANISM` for auction allocation rules; causal yield impact is conditional / empirical.

#### M10 — Inflation supply shock (energy / commodities)

- **Cause:** Oil, gas, food, shipping or other supply shock.
- **Effect:** Short-run inflation compensation may rise; UST10Y response depends on persistence, growth damage and Fed reaction.
- **Channel:** Input costs → headline / core inflation outlook → policy expectations and inflation risk premium.
- **Moderators:** Demand conditions, pass-through, wage effects, central-bank credibility, shock duration.
- **Opposing conditions:** Demand destruction / recession and falling real yields may dominate.
- **Status:** `THEORETICAL_MECHANISM`; sign of total nominal-yield response is ambiguous.

#### M11 — Growth / labor-market surprise

- **Cause:** Stronger-than-expected payrolls, wages, consumption or activity.
- **Effect:** Often higher expected real rates and policy rates, potentially higher UST10Y.
- **Channel:** Activity surprise → growth and labor tightness outlook → policy path / real-rate repricing.
- **Moderators:** Inflation backdrop, productivity, participation, revisions, starting market pricing.
- **Opposing conditions:** Strong supply-side productivity with disinflation; market interprets growth as improving fiscal sustainability.
- **Status:** `STATISTICAL_ASSOCIATION` / event-study estimable.

#### M12 — Treasury market funding / basis-trade deleveraging

- **Cause:** Repo funding stress, margin increases, volatility shock or balance-sheet constraints affecting leveraged relative-value positions.
- **Effect:** Forced selling of cash Treasuries can temporarily raise yields and impair liquidity.
- **Channel:** Funding / margin shock → position reduction → cash-bond selling → price dislocation / yield increase.
- **Moderators:** Dealer capacity, repo facilities, leverage, market depth, central-bank backstops.
- **Conditions:** Leveraged positions are material and unwind is disorderly.
- **Opposing conditions:** Stable funding and sufficient dealer / end-investor absorption.
- **Status:** `THEORETICAL_MECHANISM`; episode-specific evidence required.

#### M13 — Convexity hedging and mortgage duration

- **Cause:** Large changes in mortgage prepayment expectations as rates move.
- **Effect:** Mortgage investors may adjust hedges, amplifying or dampening Treasury duration demand.
- **Channel:** Mortgage rates → prepayment / effective duration → MBS hedge rebalancing → Treasury / swap demand.
- **Moderators:** Mortgage convexity, refinancing incentives, MBS holdings, volatility and dealer positioning.
- **Status:** `THEORETICAL_MECHANISM`; magnitude varies by mortgage-market structure.

### 5.3 Confounders and identification risks

At minimum, test for:

- Simultaneous inflation and growth news.
- Fed communication coinciding with macro releases.
- Endogenous fiscal issuance responses to economic conditions.
- Reverse causality between financial conditions and policy expectations.
- Global shocks affecting U.S. and foreign yields together.
- Risk-on / risk-off shifts that affect both equities and Treasuries.
- Market liquidity and positioning changes.
- Revisions to macro data and changes in survey expectations.
- Anticipation: the market may price an event before publication.
- Sample / regime instability in term-structure models.

Do not infer causation from a simple correlation or from the ordering of two events.

---

## 6. Conditionality ontology

Store conditions as first-class records. Example condition definitions:

| Condition ID | Condition | Operator / evaluation | Why it matters |
|---|---|---|---|
| `cond_inflation_persistent` | Inflation surprise is persistent | `INCREASING` over multiple releases / horizon defined by model | More likely to affect long-horizon inflation and policy expectations. |
| `cond_policy_credible` | Inflation expectations remain anchored | `EXISTS` / survey and market measures within a defined stability band | Limits pass-through from near-term inflation shocks to long-run yields. |
| `cond_growth_positive` | Expected real growth is revised up | `INCREASING` in real-time forecast vintage | Can raise expected real short rates. |
| `cond_duration_supply_up` | Net duration supply to private investors rises | `INCREASING` using defined duration-equivalent measure | May raise required term premium if demand is not elastic. |
| `cond_private_absorption_weak` | Marginal investor demand weakens | Evidence-based qualitative state | Amplifies issuance / QT pressure. |
| `cond_safe_haven_dominates` | Safe-haven demand dominates inflation / supply concerns | `REGIME_IS` risk-off / funding-stress regime | Can lower yields even when uncertainty rises. |
| `cond_fx_hedge_cost_high` | Cost of hedging USD exposure is high | `GREATER_THAN` a documented market threshold | Can reduce foreign investor demand for Treasuries. |
| `cond_market_liquidity_weak` | Treasury liquidity deteriorates | `LESS_THAN` defined depth or `GREATER_THAN` bid-ask / price impact | Amplifies shocks and price dislocations. |
| `cond_dealer_capacity_tight` | Dealer balance-sheet capacity is constrained | Evidence-based qualitative state / dealer utilization metrics | Can increase issuance absorption costs. |
| `cond_mortgage_convexity_active` | MBS duration / convexity hedging flows are material | `EXISTS` with observable proxy | Can amplify yield moves. |

Do not create arbitrary numerical thresholds. Where a threshold is required, store its source, sample, unit, frequency and calibration method.

### 6.1 Example logical conditions

```text
IF inflation_surprise > consensus
AND inflation_surprise_is_persistent
AND inflation_expectations_are_not_anchored
THEN expected_inflation and/or expected_policy_rates may rise
AND UST10Y may rise.
```

```text
IF net_duration_supply_to_private_sector increases
AND investor_absorption_capacity does_not_increase
AND market_liquidity_is_not_abundant
THEN term_premium may rise
AND UST10Y may rise.
```

```text
IF geopolitical_risk increases
AND Treasury_safe_haven_demand dominates inflation_and_fiscal_concerns
THEN Treasury_prices may rise
AND UST10Y may fall.
```

```text
IF expected_policy_rates fall
AND term_premium rises by a larger amount
THEN UST10Y may still rise.
```

---

## 7. Transmission paths

Each path is an ordered list of separately identified mechanisms. The path's aggregate effect is not automatically proven by evidence for each individual link.

| Path ID | Ordered transmission | Expected net direction for UST10Y / economy | Main conditions |
|---|---|---|---|
| `path_ust10y_inflation` | Inflation surprise → inflation persistence expectations → expected policy path / inflation risk premium → nominal 10Y yield | Usually UST10Y ↑ if persistence and policy repricing dominate | Credibility, persistence, demand conditions |
| `path_ust10y_growth` | Positive growth surprise → expected real growth / neutral rate → expected real short rates → UST10Y | Often UST10Y ↑ | Inflation and policy response |
| `path_ust10y_fiscal_supply` | Higher borrowing needs → larger / longer coupon issuance → greater private duration supply → term premium → UST10Y | Potential UST10Y ↑ | Demand elasticity, issuance composition, Fed holdings |
| `path_ust10y_qt` | QT runoff → more duration held outside central bank → investor absorption / dealer balance sheets → term premium → UST10Y | Potential UST10Y ↑ | Market capacity, expectations, demand |
| `path_ust10y_qe` | QE purchases → less duration held by private investors → portfolio balance / scarcity → term premium → UST10Y | Potential UST10Y ↓ | Purchase maturity, signaling, market conditions |
| `path_ust10y_safehaven` | Risk shock → safe-haven / liquidity demand → Treasury buying → UST10Y ↓ | UST10Y ↓ if flight-to-quality dominates | Inflation shock and Treasury-specific risks |
| `path_ust10y_housing` | UST10Y ↑ → mortgage / MBS rates ↑ → affordability ↓ → housing demand / construction ↓ → residential investment ↓ | Economic activity ↓ with lags | Mortgage spreads, credit availability, supply constraints |
| `path_ust10y_capex` | UST10Y ↑ → corporate long-term borrowing / discount rates ↑ → hurdle rates ↑ → marginal capex ↓ → future demand / earnings ↓ | Capex and activity may ↓ | Corporate cash balances, credit spreads, project returns |
| `path_ust10y_equity` | UST10Y ↑ → discount rate ↑ → present value of distant cash flows ↓ → equity valuation multiples may compress | Valuation headwind | Earnings revisions, equity risk premium, growth outlook |
| `path_ust10y_credit` | UST10Y ↑ → Treasury benchmark component of corporate yields ↑ → refinancing / debt service costs ↑ → credit quality may deteriorate | Borrowing cost ↑; spread response ambiguous | Credit spread, maturity wall, leverage |
| `path_ust10y_usd` | UST10Y relative to foreign yields ↑ → relative return / carry changes → capital allocation and USD demand | USD may appreciate | FX hedging cost, risk regime, expected Fed path |
| `path_ust10y_fiscal_feedback` | UST10Y ↑ → new government borrowing cost ↑ → interest expense rises as debt rolls over → deficit / issuance pressure may increase → duration supply | Potential reinforcing loop | Average maturity, tax receipts, fiscal response |

### 7.1 First-, second- and third-order effects

- **First order:** Bond price / yield changes; benchmark mortgage, corporate and government borrowing rates; mark-to-market P&L on duration.
- **Second order:** Housing affordability, capex hurdle rates, refinancing costs, equity valuation, bank securities valuations, collateral values and credit spreads.
- **Third order:** Consumption and investment, employment, tax receipts, fiscal interest expense, debt issuance, policy response and possible feedback into term premiums.

### 7.2 Feedback loops

**Fiscal loop:** Higher yields → higher interest cost on newly issued and refinanced debt → larger deficit / borrowing needs (if policy does not offset) → additional issuance → potential higher term premium. This is delayed and not mechanical; maturity structure, growth, taxes and spending policy matter.

**Monetary-policy loop:** Higher long yields → tighter financial conditions → weaker demand / inflation → lower expected policy rates. This can partly offset the initial yield rise.

**Market-liquidity loop:** Higher volatility → lower dealer / investor risk capacity → weaker liquidity and forced selling → higher volatility. Policy backstops and end-investor demand can interrupt the loop.

---

## 8. Financial transmission and exposure ontology

### 8.1 Asset-market mapping

| Asset / market | UST10Y transmission | Important counterforces |
|---|---|---|
| Existing nominal Treasury bonds | Yield ↑ → price ↓; duration and convexity determine sensitivity | Coupon, maturity, convexity, carry / roll-down |
| TIPS | Nominal yield changes split between real yield and inflation compensation | Inflation accrual, real yield, liquidity |
| Investment-grade credit | Treasury benchmark plus credit spread; all-in yield often rises with UST10Y | Spread compression / widening |
| High-yield credit | Benchmark rate plus spread; refinancing and default risk can compound | Growth and risk appetite |
| Equities | Higher risk-free discount rate can compress valuation multiples | Earnings growth, equity risk premium, sector composition |
| REITs | Higher discount / financing costs can pressure NAV and funding | Rent growth, property cap rates, leverage, inflation linkage |
| Residential housing | Mortgage rates / affordability / transaction volume | Housing supply, credit standards, income growth |
| Commercial real estate | Cap rates, debt refinancing and valuation pressure | Lease income, asset quality, lending conditions |
| USD | Relative rate expectations and safe-haven demand | FX hedge costs and global risk |
| Gold | Higher real yields can raise opportunity cost; inflation / risk hedging can offset | USD, central-bank demand, geopolitical risk |
| Commodities | Dollar and growth channels; discount rates may affect inventories / investment | Physical supply-demand fundamentals |
| Volatility | Rate volatility / uncertainty can rise with macro repricing | Stable policy and improved liquidity |

### 8.2 Corporate financial-statement channels

UST10Y is a benchmark and discount-rate input, not a direct operating driver for every company. Exposure must be company-specific.

| Financial metric | Potential impact from higher UST10Y | Company characteristics that moderate impact |
|---|---|---|
| Interest expense | Higher refinancing / new debt costs; floating-rate debt may reprice through short rates, not mechanically through 10Y | Debt maturity schedule, fixed/floating mix, hedges, cash |
| Revenue | Lower rate-sensitive demand in housing, autos, capital goods and discretionary spending | Pricing power, customer financing, product mix |
| Sales volume | Demand may weaken if household / business financing tightens | Essentiality, backlog, substitution |
| Selling prices | Inflation-driven yield rise may coincide with higher input prices and nominal pricing | Pricing power, contract terms |
| COGS / operating expenses | Indirect effects via demand, wage, commodity and financing conditions | Cost pass-through, sourcing, productivity |
| Gross margin / EBITDA | Demand and financing pressure can reduce operating leverage | Variable cost share, capacity utilization |
| Net income | Higher interest expense and possible demand / valuation effects | Net cash, debt profile, tax position |
| Working capital | Higher carrying cost of inventory and receivables | Inventory turns, supplier terms |
| Capex | Higher hurdle rates may defer marginal projects | Project IRR, strategic necessity, internal cash |
| Free cash flow | Potentially lower operating cash flow and higher interest / capex financing burden | Cash conversion, maintenance capex, leverage |
| Valuation multiples | Higher discount rate can lower present value, especially long-duration growth assets | Earnings duration, terminal growth, risk premium |
| Credit risk | Higher refinancing cost can weaken coverage and liquidity | Leverage, maturity wall, covenants, cash |

### 8.3 Duration and price sensitivity

For a fixed-rate bond, a first-order approximation is:

`Percentage price change ≈ - modified_duration × change_in_yield`

A more complete approximation adds convexity:

`Percentage price change ≈ -D_mod × Δy + 0.5 × Convexity × (Δy)^2`

Where `Δy` is in decimal yield units, not percentage points. This is a bond-pricing approximation, not a direct sensitivity coefficient for every asset or for the DGS10 series itself.

---

## 9. Forecasting and scenario ontology

Do not publish fabricated probabilities. Scenarios below are conditional templates. Populate probabilities, bounds and expected values only when a defined model / forecast distribution and a timestamped data vintage are available.

| Scenario ID | Shock / condition | Expected UST10Y channel | What would confirm / invalidate |
|---|---|---|---|
| `scn_inflation_reacceleration` | Persistent upside inflation surprises; expectations unanchored | Expected policy path and/or inflation risk premium ↑; yield may rise | CPI/PCE breadth, wages, surveys, breakevens, forwards |
| `scn_disinflation_soft_landing` | Inflation declines while activity remains resilient | Inflation compensation / expected policy path may decline; real-rate expectations may remain firm | Core inflation, wages, productivity, unemployment |
| `scn_growth_downside` | Activity and labor demand weaken materially | Expected policy path and real yields may fall; safe-haven demand may lower yield | Payrolls, claims, GDP, credit conditions |
| `scn_productivity_upside` | Persistent productivity / potential growth upgrade | Expected real rates may rise; nominal yield response depends on inflation | Productivity, unit labor costs, capex, margins |
| `scn_fiscal_duration_shock` | Larger-than-expected long coupon issuance / deficit duration | Term premium may rise if private absorption is price-sensitive | Refunding, borrowing estimates, auction metrics, ACM/KW |
| `scn_qt_absorption_stress` | QT plus high issuance and weak investor absorption | Term premium / liquidity premium may rise | Dealer inventories, market depth, repo, auction tails |
| `scn_safe_haven_recession` | Severe risk-off shock and flight to quality | Treasury demand rises; yield may fall | Volatility, credit spreads, funding stress, dollar |
| `scn_supply_inflation_shock` | Energy / supply disruption | Breakevens may rise while real yields fall; net nominal effect ambiguous | Energy prices, inflation swaps, growth forecasts |
| `scn_global_yield_repricing` | Foreign yields rise or fall relative to U.S. yields | Foreign allocation and cross-border demand change | FX-hedged yields, TIC, Bund/JGB curves |
| `scn_market_functioning_dislocation` | Funding / dealer capacity shock | Temporary yield overshoot / liquidity premium possible | Bid-ask, depth, repo, fails, dealer positions |

### 9.1 Forecast model candidates

- **ACM term structure model:** NY Fed estimates of expected average short rates and term premium.
- **Kim-Wright model:** Federal Reserve estimates incorporating survey expectations.
- **CR model:** San Francisco Fed decomposition; model definitions differ.
- **GSW zero-coupon curve:** curve factors and forward rates.
- **Survey expectations:** Blue Chip, Survey of Primary Dealers, Survey of Market Expectations, professional forecasters.
- **Event studies:** high-frequency / daily changes around macro releases and policy announcements.
- **Local projections / VAR:** dynamic response estimates, with identification caveats.
- **Macro-finance models:** jointly model inflation, growth, policy and term premiums.

Each model record must contain model version, estimation sample, input series, data vintage, frequency, forecast origin, horizon, methodology, parameter uncertainty and limitations. Do not combine model outputs as if they were observed facts.

---

## 10. Investment intelligence — conditional implications

This section generates hypotheses, not trade instructions. No transaction should be executed from this ontology alone.

### 10.1 Decompose the move before interpreting it

For every material UST10Y move, classify the dominant observed / estimated driver:

1. **Expected policy / short-rate repricing:** compare OIS, fed funds futures, forward rates, surveys and policy communication.
2. **Real-rate repricing:** compare TIPS real yields and real-rate model estimates.
3. **Inflation compensation:** compare breakevens, inflation swaps and survey expectations; adjust for risk and liquidity premia.
4. **Term-premium repricing:** compare ACM, KW, CR and survey-based estimates; record model disagreement.
5. **Supply / liquidity:** review Treasury borrowing announcements, coupon sizes, auction results, dealer capacity, repo and market depth.
6. **Safe-haven / global allocation:** review foreign yields, FX, TIC, risk indicators and funding conditions.

### 10.2 Conditional hypotheses

| Hypothesis ID | Conditional hypothesis | Potential assets / sectors | Key invalidation conditions |
|---|---|---|---|
| `inv_ust10y_duration_selloff` | If UST10Y rises because term premium rises and the move is not offset by better growth / earnings, long-duration nominal bonds may underperform. | Long-duration Treasuries, duration-heavy credit | Yield rise is already priced; recession / safe-haven reversal; term premium falls | QUANT
| `inv_ust10y_real_rate_growth` | If real yields rise because expected productivity / real growth improves, cyclical earnings may offset some valuation pressure. | Cyclicals, quality companies with pricing power | Real yields rise because risk premium / fiscal stress, not growth | Economic
| `inv_ust10y_inflation_shock` | If inflation compensation rises persistently and policy credibility weakens, nominal duration may be vulnerable relative to inflation-linked exposure. | TIPS versus nominal Treasuries | Breakeven increase is liquidity / risk premium; inflation proves transitory | Econocmic
| `inv_ust10y_recession_rally` | If UST10Y falls due to recession expectations and safe-haven demand, Treasury duration may rally while credit risk worsens. | Treasuries; cautious credit exposure | Inflation / supply concerns keep long yields high | TO BE IMPROVED
| `inv_ust10y_supply_premium` | If term premium rises with net duration supply and weak auction absorption, long-end duration may cheapen relative to shorter maturities. | Curve / maturity-bucket relative value | Strong investor demand, issuance mix change, term-premium reversal | Economic
| `inv_ust10y_mortgage_sensitivity` | If UST10Y rise passes through to mortgage rates without offsetting spread compression, housing-sensitive activity may weaken. | Homebuilders, mortgage originators, housing-linked retail | Mortgage spreads narrow, incomes rise, supply constraints dominate | Quantitative
| `inv_ust10y_equity_discount` | If real yields rise while earnings expectations are unchanged, high-duration equity valuations may face greater discount-rate pressure. | Growth equities / long-duration cash flows | Earnings revisions accelerate or equity risk premium compresses | Economic (check with TIPS)

### 10.3 Required distinction in every investment memo

Keep these five questions separate:

- What happened to the economic variable?
- What happened to corporate fundamentals?
- What did the market already expect?
- How did valuation change?
- What is the prospective return after price, risk and portfolio constraints?

A positive macroeconomic development does not automatically imply a positive security return. The price may already discount it.

---

## 11. Research and evidence ontology

### 11.1 Source hierarchy

Prioritize primary and methodological sources:

1. Federal Reserve Board H.15 and yield-curve methodology.
2. U.S. Treasury yield curve methodology, auction data, borrowing estimates and refunding statements.
3. NY Fed term-premium data, Treasury market research and market-functioning studies.
4. BLS, BEA and other official statistical releases for inflation, labor and growth.
5. Federal Reserve model documentation and FEDS Notes.
6. Peer-reviewed academic research and working papers with transparent identification.
7. Financial statements / earnings transcripts for company-specific exposures.
8. Reputable financial news for event chronology, not as sole proof of causality.

### 11.2 Initial evidence register

| Evidence ID | Source / title | Evidence use | Limitations |
|---|---|---|---|
| `ev_fred_dgs10` | FRED, DGS10: https://fred.stlouisfed.org/series/DGS10 | Series identity, frequency, units, latest observation and provenance | FRED is distributor; underlying source is Federal Reserve H.15 |
| `ev_fed_h15` | Federal Reserve H.15: https://www.federalreserve.gov/releases/h15/ | Constant-maturity series description and publication conventions | Methodology and release notes may change |
| `ev_treasury_curve_method` | Treasury Yield Curve Methodology: https://home.treasury.gov/resource-center/data-chart-center/interest-rates/pages/textview?type=daily_treasury_yield_curve | Curve construction and input quote methodology | Fitted curve; not a direct transaction yield |
| `ev_treasury_notes` | TreasuryDirect, Treasury Notes: https://www.treasurydirect.gov/marketable-securities/treasury-notes/ | Ten-year note terms, coupon payments and issuance | Security terms do not define DGS10 |
| `ev_treasury_auctions` | Treasury Fiscal Data, Securities Auctions: https://fiscaldata.treasury.gov/datasets/treasury-securities-auctions-data/ | Auction supply, security terms, yields and demand metrics | Auction results do not alone identify secondary-market causal impact |
| `ev_treasury_financing` | U.S. Treasury, Financing the Government: https://home.treasury.gov/policy-issues/financing-the-government | Debt-management objective, issuance and refunding context | Policy announcements are not causal estimates |
| `ev_nyfed_acm` | NY Fed, Treasury Term Premia: https://www.newyorkfed.org/research/data-indicators/term-premia-tabs | ACM expected-rate / term-premium estimates | Model estimates, not official observed components |
| `ev_fed_term_model` | Federal Reserve, Three-Factor Nominal Term Structure Model: https://www.federalreserve.gov/data/three-factor-nominal-term-structure-model.htm | Term premium definition and model outputs | Model-specific definition and revision risk |
| `ev_fed_yield_models` | Federal Reserve, Yield Curve Models and Data: https://www.federalreserve.gov/data/yield-curve-models.htm | Nominal / TIPS curves, breakevens and model overview | Staff research product; may be revised |
| `ev_fed_tantrum` | Federal Reserve FEDS Note, The Treasury Tantrum of 2023: https://www.federalreserve.gov/econres/notes/feds-notes/the-treasury-tantrum-of-2023-20240903.html | Why expected-rate vs term-premium decomposition matters; model comparison | Retrospective episode analysis; not a universal rule |
| `ev_fed_transmission` | Federal Reserve speech on monetary-policy transmission: https://www.federalreserve.gov/newsevents/speech/jefferson20231009a.htm | Financial conditions, borrowing rates, asset prices and spending channels | Speech is explanatory, not an identified coefficient |
| `ev_nyfed_expectations` | NY Fed Staff Report 775, The Term Structure of Expectations and Bond Yields: https://www.newyorkfed.org/research/staff_reports/sr775 | Survey-based expected short rates and term premium; evidence on term-premium importance | Research paper; estimates depend on sample and method |
| `ev_fed_term_robustness` | Federal Reserve FEDS Note, Robustness of Long-Maturity Term Premium Estimates: https://www.federalreserve.gov/econres/notes/feds-notes/robustness-of-long-maturity-term-premium-estimates-20170403.html | Model uncertainty and differences across term-premium estimates | Published model comparison; not a live estimate |
| `ev_tic` | Treasury International Capital system: https://home.treasury.gov/data/treasury-international-capital-tic-system | Foreign holdings and cross-border portfolio data | Holdings and flows do not identify investor motivation |
| `ev_dealer_capacity` | NY Fed Staff Report 1070, Dealer Capacity and U.S. Treasury Market Functionality: https://www.newyorkfed.org/research/staff_reports/sr1070 | Dealer balance-sheet constraints and liquidity | Market-functioning study; external validity varies by regime |
| `ev_stlouis_yields` | St. Louis Fed, Beyond Fed Expectations: What Drives Treasury Yields?: https://www.stlouisfed.org/on-the-economy/2026/dec/what-drives-treasury-yields | Recent decomposition discussion and model uncertainty | Blog / synthesis; component estimates are model dependent |

### 11.3 Evidence record template

```json
{
  "evidence_id": "ev_ust10y_0001",
  "document_id": "doc_fed_h15",
  "source_location": "H.15 notes: Treasury constant-maturity securities",
  "claim": "Constant-maturity Treasury yields are interpolated from the Treasury yield curve.",
  "claim_type": "methodological",
  "relevant_entity_ids": [
    "ent_ust10y_series",
    "ent_ust_nominal_curve",
    "ent_ust10y_par_point"
  ],
  "relevant_mechanism_ids": [],
  "evidence_direction": "supporting",
  "research_methodology": "official statistical methodology",
  "limitations": [
    "Curve methodology may be revised",
    "The interpolated point is not a transaction yield for one security"
  ],
  "verification_status": "verified"
}
```

### 11.4 Evidence handling rules

- Preserve contradictory evidence.
- Link every material causal claim to evidence and methodology.
- Distinguish official observations from model estimates and analyst interpretation.
- Record publication time, retrieval time and the data vintage used.
- Do not use a later revision to describe what was knowable at an earlier investment decision date.
- Do not claim a document was downloaded unless the file is actually present.
- A source that describes a plausible channel is not sufficient to label the channel an empirically identified causal effect.

---

## 12. Temporality and point-in-time integrity

For every observation, event, relationship, mechanism, forecast and decision, preserve the relevant time dimensions:

- `observation_start` / `observation_end`: period represented by the data.
- `published_at`: when the information became public.
- `first_known_at`: earliest verified public availability.
- `valid_from` / `valid_to`: period during which a relationship or state applied.
- `ingested_at`: when the research system acquired the information.
- `revised_at`: when the record or source observation was revised.
- `supersedes_record_id`: prior record replaced by a revision.
- `decision_time`: when the investment hypothesis was formulated.

For daily DGS10, distinguish the observation date from the release / retrieval timestamp. Preserve missing observations (weekends and market holidays) as missing, not zero. Keep original values and data vintages if the source revises them.

### 12.1 Event record template

```json
{
  "event_id": "evt_ust10y_0001",
  "event_name": "Treasury quarterly refunding announcement",
  "event_type": "fiscal_debt_management",
  "event_time": null,
  "publication_time": null,
  "description": "Announcement of financing estimates and coupon auction sizes.",
  "affected_series_ids": ["UST10Y"],
  "affected_entity_ids": [
    "ent_treasury",
    "ent_duration_supply",
    "ent_ust10y_series"
  ],
  "proposed_causes": ["expected_change_in_net_duration_supply"],
  "observed_effects": [],
  "causal_mechanism_ids": ["M05"],
  "evidence_ids": ["ev_treasury_financing"],
  "verification_status": "pending_event_study"
}
```

---

## 13. Data acquisition plan

### 13.1 Core datasets

| Dataset | Provider | Frequency | Use |
|---|---|---|---|
| DGS10 | Federal Reserve / FRED | Daily | Target series |
| DGS2, DGS5, DGS30 | Federal Reserve / FRED | Daily | Curve shape |
| DFII10 | Federal Reserve / FRED | Daily | Real yield |
| T10YIE | Federal Reserve / FRED | Daily | Breakeven inflation proxy |
| EFFR | NY Fed / FRED | Daily | Overnight rate |
| Federal funds target range | Federal Reserve | Event-based | Policy stance |
| ACM term premium | NY Fed | Daily / monthly | Model decomposition |
| Kim-Wright estimates | Federal Reserve | Model frequency | Alternative decomposition |
| Treasury auction results | Treasury Fiscal Data | Auction-based | Supply and demand |
| Treasury borrowing estimates / refunding | U.S. Treasury | Quarterly / event-based | Issuance expectations |
| TIC holdings / flows | U.S. Treasury | Monthly | Foreign demand context |
| CPI / employment | BLS | Monthly | Inflation / labor shocks |
| PCE / GDP | BEA | Monthly / quarterly | Inflation / growth |
| Survey expectations | Survey providers / NY Fed | Monthly / quarterly | Expected rates and inflation |
| MOVE / Treasury liquidity metrics | Market data / NY Fed research | Daily / varying | Volatility and market functioning |
| Mortgage rates | Freddie Mac / market sources | Weekly | Housing transmission |
| Corporate spreads | ICE BofA / FRED where licensed | Daily | Credit conditions |

### 13.2 Real-time surprise construction

For each release:

`surprise = released_value - consensus_expected_value`

Store:
- Actual value and unit.
- Consensus median, dispersion and source.
- Prior value as known immediately before release.
- Revision to prior value.
- Publication timestamp and timezone.
- Release-specific transformation (level, m/m, y/y, annualized).
- Yield change windows (e.g. 5-minute, 30-minute, close-to-close where available).
- Concurrent announcements and confounders.

Do not mix consensus sources or compare surprise magnitudes across incompatible units.

---

## 14. Excel / normalized database mapping

If the master ontology workbook is later supplied, populate it without overwriting existing records. Suggested sheet mapping:

| Worksheet | UST10Y content |
|---|---|
| `Series` | UST10Y / DGS10 metadata and measurement method |
| `Entities` | Curve, securities, institutions, macro variables, markets and investors |
| `Observations` | Raw DGS10 and related market / macro observations |
| `Events` | FOMC, CPI, payrolls, refunding, auction and market stress events |
| `Relationships` | Typed, time-bounded relationships |
| `Conditions` | Persistence, regime, supply, liquidity and demand conditions |
| `Mechanisms` | M01–M13 causal mechanisms |
| `Mechanism_Conditions` | Links from mechanisms to conditions |
| `Causal_Paths` | Transmission paths in Section 7 |
| `Path_Steps` | Ordered mechanism membership |
| `Temporal_History` | Vintages, revisions and validity periods |
| `Models` | ACM, KW, CR, GSW, event studies and macro-finance models |
| `Regimes` | Inflation, policy, fiscal and market-functioning regimes |
| `Scenarios` | Conditional scenarios in Section 9 |
| `Financial_Metrics` | Duration, interest expense, discount rates, margins, FCF and credit |
| `Exposures` | Industry / company-specific sensitivities |
| `Investment_Hypotheses` | Conditional hypotheses in Section 10 |
| `Documents` | Source metadata and URLs |
| `Evidence` | Claims, methods, limitations and direction |
| `Evidence_Links` | Many-to-many links from evidence to ontology objects |
| `Research_Tasks` | Unresolved causal / exposure / forecasting questions |
| `Data_Dictionary` | Field definitions and controlled vocabulary |
| `Change_Log` | Record-level changes and provenance |
| `Validation` | Integrity and evidence checks |

Normalize multi-valued fields using association tables. Use stable IDs and foreign keys. Keep source URLs as hyperlinks. Do not insert multiple entity IDs into a single cell where a bridge table is appropriate.

---

## 15. Autonomous research backlog

| Task ID | Research question | Required data / method | Priority |
|---|---|---|---|
| `task_ust10y_001` | What share of recent UST10Y changes is associated with expected short-rate repricing versus term premium? | DGS10, ACM, KW, CR, surveys; compare model vintages | High |
| `task_ust10y_002` | How robust are term-premium conclusions across models and sample periods? | ACM / KW / CR; rolling and regime-split comparisons | High |
| `task_ust10y_003` | How does net duration supply, rather than gross issuance, relate to the 10Y term premium? | Treasury issuance, SOMA holdings, duration-equivalent supply, auction data | High |
| `task_ust10y_004` | Under what conditions do auction tails predict persistent secondary-market yield changes? | Auction-level data, intraday yield moves, controls for macro news | Medium |
| `task_ust10y_005` | How do foreign holdings and FX-hedging costs affect marginal Treasury demand? | TIC, FX basis, foreign yield curves, investor data | Medium |
| `task_ust10y_006` | Does the sensitivity of 10Y yields to CPI and payroll surprises vary by inflation / policy regime? | Real-time consensus and release timestamps; rolling event studies | High |
| `task_ust10y_007` | How does QT affect term premium after controlling for expected policy rates and issuance? | SOMA runoff, duration supply, ACM / KW, event studies | High |
| `task_ust10y_008` | What are the nonlinear effects of Treasury market liquidity and dealer capacity? | Market depth, bid-ask, dealer inventories, repo, volatility | Medium |
| `task_ust10y_009` | How does a 10Y yield shock pass through to mortgage rates and housing activity? | Treasury, MBS / mortgage spreads, mortgage rates, housing starts and sales | Medium |
| `task_ust10y_010` | Which company sectors show the greatest verified sensitivity to long-term yields? | Financial statements, debt maturity schedules, capex and valuation data | Medium |
| `task_ust10y_011` | How should the nominal-real-breakeven decomposition account for TIPS liquidity and inflation risk? | TIPS liquidity proxies, inflation swaps, surveys, model estimates | High |
| `task_ust10y_012` | Are fiscal feedback loops observable in interest expense, issuance and term premium? | Debt maturity profile, interest expense, deficit, issuance and term premium | Medium |

---

## 16. Validation checklist

Before marking the ontology complete:

- [ ] DGS10 series identity, units, frequency and source are verified against H.15 / FRED.
- [ ] Constant-maturity yield is not mislabeled as a specific bond's transaction yield.
- [ ] Concept, curve point, series and individual securities have distinct entity IDs.
- [ ] Nominal yield, real yield, breakeven, expected short rates and term premium are distinct objects.
- [ ] Term-premium estimates include model names and vintages.
- [ ] Every causal mechanism has an epistemic classification.
- [ ] Correlation, prediction and causation are not conflated.
- [ ] Conditions, moderators, confounders and invalidation conditions are explicit.
- [ ] Every material relationship has temporal validity and evidence.
- [ ] Observations preserve publication, ingestion and revision timestamps.
- [ ] Macro surprises use timestamped consensus data and release vintages.
- [ ] Supply is measured as net duration supply where possible, not only gross deficit / issuance.
- [ ] TIPS breakeven is not treated as a pure inflation expectation.
- [ ] Financial exposures distinguish benchmark-rate effects from credit-spread effects.
- [ ] Company-specific claims are not inferred from sector-level mechanisms.
- [ ] Scenario probabilities and sensitivities are not fabricated.
- [ ] Contradictory evidence and model disagreement are preserved.
- [ ] All source links are functional and provenance is recorded.
- [ ] No unsupported causal estimates have been introduced.

---

## 17. Research limitations and interpretation

1. This is an initial macro ontology built from public source documentation and research references. It is not a completed ingestion of the full DGS10 history, historical data vintages, intraday release surprises, auction-level events or company-level exposures.
2. No master `Macro_Ontology.xlsx`, existing numerical dataset or supporting-document directory was supplied with this request. Therefore no existing workbook has been modified and no historical database has been consolidated.
3. Term premiums, expected short rates and inflation-risk premiums are not directly observable. Different models can disagree materially, especially across regimes.
4. The nominal yield is jointly determined by macro expectations, policy, risk premia, supply, demand, liquidity and global allocation. A single-driver explanation is usually incomplete.
5. The direction of a nominal yield response to a shock can be ambiguous. For example, an energy shock can raise inflation compensation while lowering expected real rates.
6. Financial-market transmission is conditional. Higher UST10Y can reflect stronger growth (potentially positive for earnings) or higher risk compensation / fiscal concern (potentially negative for risk assets).
7. No investment action or transaction is recommended or executed.

---

## 18. Core references

1. Federal Reserve Board, H.15 Selected Interest Rates — https://www.federalreserve.gov/releases/h15/
2. FRED, Market Yield on U.S. Treasury Securities at 10-Year Constant Maturity (DGS10) — https://fred.stlouisfed.org/series/DGS10
3. U.S. Treasury, Treasury Yield Curve Methodology — https://home.treasury.gov/resource-center/data-chart-center/interest-rates/pages/textview?type=daily_treasury_yield_curve
4. U.S. Treasury, Financing the Government — https://home.treasury.gov/policy-issues/financing-the-government
5. TreasuryDirect, Treasury Notes — https://www.treasurydirect.gov/marketable-securities/treasury-notes/
6. U.S. Treasury Fiscal Data, Treasury Securities Auctions Data — https://fiscaldata.treasury.gov/datasets/treasury-securities-auctions-data/
7. NY Fed, Treasury Term Premia — https://www.newyorkfed.org/research/data-indicators/term-premia-tabs
8. Federal Reserve Board, Yield Curve Models and Data — https://www.federalreserve.gov/data/yield-curve-models.htm
9. Federal Reserve Board, Three-Factor Nominal Term Structure Model — https://www.federalreserve.gov/data/three-factor-nominal-term-structure-model.htm
10. Federal Reserve Board, The Treasury Tantrum of 2023 — https://www.federalreserve.gov/econres/notes/feds-notes/the-treasury-tantrum-of-2023-20240903.html
11. NY Fed Staff Report 775, The Term Structure of Expectations and Bond Yields — https://www.newyorkfed.org/research/staff_reports/sr775
12. Federal Reserve Board, Robustness of Long-Maturity Term Premium Estimates — https://www.federalreserve.gov/econres/notes/feds-notes/robustness-of-long-maturity-term-premium-estimates-20170403.html
13. U.S. Treasury, Treasury International Capital (TIC) System — https://home.treasury.gov/data/treasury-international-capital-tic-system
14. NY Fed Staff Report 1070, Dealer Capacity and U.S. Treasury Market Functionality — https://www.newyorkfed.org/research/staff_reports/sr1070
15. Federal Reserve Board, Speech on Monetary Policy Transmission — https://www.federalreserve.gov/newsevents/speech/jefferson20231009a.htm
16. St. Louis Fed, Beyond Fed Expectations: What Drives Treasury Yields? — https://www.stlouisfed.org/on-the-economy/2026/dec/what-drives-treasury-yields

---

**End of UST10Y Macro Ontology**
