# The Hub Bias Files 🚚📊

**Live:** [piku020505.github.io/The-Hub-Bias-Files](https://piku020505.github.io/The-Hub-Bias-Files/) replays all 269 shipments on a 3D blueprint map, then reruns the chi-squared test, a permutation test you can trigger, the quarterly trend and the confounder filters in your browser. The earlier explorer (with the p-chart) is at [/explorer.html](https://piku020505.github.io/The-Hub-Bias-Files/explorer.html). Rebuild with `python page/build.py`.
*Advanced Statistical Analysis & Full DMAIC Operational Framework for Transportation Networks*

<p align="center">
  <img
    align="center"
    src="framework_1.png"
    alt="Framework Overview"
    style="max-width: 100%; height: auto;"
  >
</p>

## Executive Summary
Lean Six Sigma (LSS) provides a structured methodology (**Define, Measure, Analyse, Improve, Control**) to eliminate operational defects and process variability. In inbound transportation logistics, understanding driver route allocation bias is critical to ensuring key performance metrics (such as lead times and fleet capacity utilization) are met sustainably.

This project enhances a static Pearson's Chi-Squared test into an advanced, statistically mature **DMAIC Decision & Control Framework** by incorporating effect size measures, temporal trend monitoring, operational confounder checks, Monte Carlo robustness tests, unit test coverage, and data-driven operational decision branching.

---

<p align="center">
  <img
    align="center"
    src="framework_2.png"
    alt="Network Scenario Framework"
    style="max-width: 100%; height: auto;"
  >
</p>

### Logistics Scenario
- **Network**: Inbound transportation connecting a central manufacturing facility to two regional logistics hubs:
  - **NORTH Hub**: Difficult road conditions, heavy traffic congestion, lead times 35% higher.
  - **SOUTH Hub**: Modern highway infrastructure, smooth traffic flow, low lead times.
- **Fleet**: Third-party logistics provider operating $N$ trucks with dedicated drivers (D1, D2, D3, ... $D_N$).
- **Dataset**: **269 shipment records** collected over an **18-month timeframe** (Quarters $Q1$ to $Q6$).

---

## Complete DMAIC Cycle Implementation

```
  +------------------+     +------------------+     +------------------+
  |    1. DEFINE     | --> |    2. MEASURE    | --> |    3. ANALYSE    |
  |  North lead time |     |   269 shipments  |     | Chi2, Cramér's V |
  |  35% higher      |     |   over 18 months |     | Confounder Logit |
  +------------------+     +------------------+     +------------------+
                                                             |
  +------------------+     +------------------+              |
  |    5. CONTROL    | <-- |    4. IMPROVE    | <------------+
  | SPC p-Chart, V   |     | Decision Branch: |
  | Trigger (V>0.15) |     |  Data-Driven     |
  +------------------+     +------------------+
```

### Phase 1: Define
- **Problem Statement**: Lead time for shipments allocated to the Northern regional hub is 35% higher than the Southern hub due to road friction and traffic congestion.
- **Key Question**: Are specific drivers actively avoiding Northern route assignments, or is allocation driven by random operational chance?

### Phase 2: Measure
- **Data Collection**: 269 shipment records spanning 18 months, enriched with operational attributes:
  - `Date` & `Quarter` ($2025Q1$ to $2026Q2$)
  - `Driver` (D1, D2, D3)
  - `HUB` (NORTH vs. SOUTH)
  - `Shift` (Day vs. Night)
  - `Weather_Condition` (Clear vs. Adverse Rain/Snow)
  - `Vehicle_Type` (Standard Truck vs. Heavy Fleet)

---

### Phase 3: Analyse (Advanced Statistical Engine)

#### 1. Statistical Significance & Cramér's V Effect Size
While Pearson's Chi-Squared test evaluates whether an observed pattern differs from chance ($p < 0.05$), **Cramér's V** measures the *operational severity* of the bias strength ($V \in [0, 1]$):

$$\text{Cramér's } V = \sqrt{\frac{\chi^2}{N \cdot \min(r-1, k-1)}}$$

| Cramér's V Range | Qualitative Bias Strength | Operational Assessment |
| :--- | :--- | :--- |
| **$V < 0.10$** | **Negligible** | Operational noise; no action required. |
| **$0.10 \le V < 0.30$** | **Small Effect** | Minor preference; monitor quarterly trends. |
| **$0.30 \le V < 0.50$** | **Moderate Effect** | Notable disparity; adjust dispatch rules. |
| **$V \ge 0.50$** | **Strong Effect** | Severe route avoidance; immediate intervention. |

#### 2. Temporal Trend Analysis across 18 Months
Evaluates quarterly Chi-Squared statistics, $p$-values, and Cramér's V across 6 quarters ($Q1-Q6$) to test whether bias is static or emerging/worsening over time.
- Generates dual-axis trend monitoring plot: `temporal_bias_trend.png`.
- Exports quarterly metrics to `data/df_temporal_analysis.csv`.

#### 3. Operational Confounder Check (Multivariable Logistic Regression)
Tests whether driver "bias" is actually driven by correlated variables (`Shift`, `Weather_Condition`, `Vehicle_Type`) using a multivariable logit model:

$$\log\left(\frac{P(\text{NORTH})}{1 - P(\text{NORTH})}\right) = \beta_0 + \sum_{i=2}^N \beta_{D_i} \text{Driver}_i + \beta_{\text{Shift}} \text{Shift} + \beta_{\text{Weather}} \text{Weather} + \beta_{\text{Vehicle}} \text{Vehicle}$$

- Calculates Odds Ratios ($\text{OR} = e^\beta$), 95% Confidence Intervals, z-statistics, and $p$-values.
- **Decision Rule**: If driver dummy variables remain statistically non-significant ($p > 0.05$) after controlling for shift/weather/vehicle, the apparent driver preference is explained by operational confounders rather than individual route avoidance.

#### 4. Robustness Checks (Permutation & Bootstrap Tests)
- **10,000 Monte Carlo Label Permutations**: Calculates an exact empirical $p$-value to validate asymptotic Chi-Squared assumptions on small sample size ($N=269$).
- **10,000 Bootstrap Resamples**: Computes 95% Percentile Confidence Intervals $[V_{2.5\%}, V_{97.5\%}]$ for Cramér's V.

---

### Phase 4: Improve (Data-Driven Decision Branching)
In Lean Six Sigma, process interventions must follow empirical data to prevent over-controlling stable processes:

- **If $p < 0.05$ or $V \ge 0.10$ (Statistically Significant Bias Detected)**:
  1. *Algorithmic Fair-Share Dispatch Rotation*: Enforce $25\% \le \text{Driver North \%} \le 35\%$.
  2. *Route Disparity Incentive Pay*: Introduce a 15% shift credit allowance for Northern hub dispatches.
  3. *Fleet Maintenance*: Mandate suspension maintenance schedules for Northern fleet trucks.
- **If $p \ge 0.05$ and $V < 0.10$ (No Significant Bias Detected)**:
  - **NO OPERATIONAL INTERVENTION REQUIRED**: Statistical test ($p = 0.4100$) and Cramér's V ($0.0814$) confirm driver allocation is balanced within natural variation. Capital expenditure and dispatch re-engineering are omitted.

---

### Phase 5: Control (Continuous Monitoring Framework)
1. **Statistical Process Control (SPC) $p$-Chart**:
   - Monitor monthly proportion of Northern route shipments per driver ($\bar{p}$) with 3-sigma Upper/Lower Control Limits:
     $$\text{UCL} / \text{LCL} = \bar{p} \pm 3 \sqrt{\frac{\bar{p}(1 - \bar{p})}{n_{\text{monthly}}}}$$
2. **Automated Warning Trigger Thresholds**:
   - Automated alert triggers if quarterly Cramér's $V > 0.15$ or monthly Chi-Squared $p < 0.05$.
3. **Executive Dashboard Metric**:
   - Track monthly **Driver Allocation Disparity Index** ($\text{DADI} = \max(\text{North } \%) - \min(\text{North } \%)$). Target $\text{DADI} \le 5.0\%$.

---

## Code & Repository Structure

### Key Files
- `chi_squared_test.py`: Standalone Python script executing the complete statistical engine & DMAIC output.
- `Chi-Squared Test.ipynb`: Interactive Jupyter Notebook with step-by-step visualizations and LaTeX formulations.
- `test_chi_squared.py`: Pytest suite containing 7 unit tests.
- `data/df_hub.xlsx`: Input dataset containing 269 enriched shipment records.

### Pre-Rendered Sample Outputs
> **Note**: The following generated output files are automatically re-created whenever `chi_squared_test.py` or `Chi-Squared Test.ipynb` is executed. Pre-rendered sample outputs are committed to the repository for instant visual reference:
- `data/df_cross_tab.csv` & `data/df_hubperc.csv`: Generated cross-tabulation summary tables.
- `data/df_temporal_analysis.csv`: Generated quarterly temporal trend metrics.
- `shipments_by_driver_hub.png`: Generated bar chart of shipment counts by driver and hub.
- `temporal_bias_trend.png`: Generated quarterly trend monitoring chart of Cramér's V and Northern allocation %.

### Getting Started

```bash
# Install dependencies (minimum version bounds specified in requirements.txt)
pip install -r requirements.txt

# Run complete analysis script
python chi_squared_test.py

# Run unit test suite
pytest test_chi_squared.py
```

### Dependencies
Dependencies are listed in `requirements.txt` with minimum version bounds (`>=`):
- `pandas>=2.0.0`
- `numpy>=1.26.0`
- `scipy>=1.10.0`
- `scikit-learn>=1.2.0`
- `matplotlib>=3.5.0`
- `openpyxl>=3.0.0`
- `pytest>=7.0.0`

---

## Author & License
- Created and developed by [piku020505](https://github.com/piku020505).
- Distributed under the [MIT License](LICENSE).

