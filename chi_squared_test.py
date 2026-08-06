"""
The Hub Bias Files - Chi-Squared Test & DMAIC Framework

Created and developed by piku020505 (https://github.com/piku020505).

This script performs an advanced statistical analysis to detect, quantify, and explain
driver hub allocation bias in transportation networks.

Key Analysis Modules:
1. Chi-Squared Independence Test & Cramér's V Effect Size
2. N-Driver Scalability & 18-Month Temporal Bias Trend Analysis
3. Operational Confounder Checks (Stratified Analysis & Multivariable Logistic Regression)
4. Bootstrap Resampling & Permutation Robustness Tests (10,000 iterations)
5. DMAIC Cycle Completion: Conditional Improve & Control Monitoring Framework
"""

import os
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from scipy.stats import chi2_contingency, norm
from sklearn.linear_model import LogisticRegression


def load_data(file_path='data/df_hub.xlsx'):
    """Load shipment data from Excel file."""
    df = pd.read_excel(file_path)
    return df


def create_sample_data(n_records=269, n_drivers=3):
    """
    Create rich sample data for demonstration supporting N drivers across 18 months.

    NOTE: This fallback generator deliberately simulates driver route selection bias
    (D1: 17% North, D2: 22% North, D3: 25% North) for demonstration purposes when df_hub.xlsx
    is absent, allowing users to test how the script detects and responds to true operational bias.
    """
    np.random.seed(42)

    drivers = [f'D{i+1}' for i in range(n_drivers)]
    hubs = ['NORTH', 'SOUTH']

    dates = pd.date_range(start='2025-01-01', end='2026-06-30', periods=n_records)
    quarters = dates.to_period('Q').astype(str)

    data = []
    driver_p = [1.0 / n_drivers] * n_drivers

    for i in range(n_records):
        driver = np.random.choice(drivers, p=driver_p)

        # Intentionally encode route probability differences for synthetic demonstration path
        if driver == 'D1':
            p_north = 0.17
        elif driver == 'D2':
            p_north = 0.22
        else:
            p_north = 0.25

        hub = 'NORTH' if np.random.rand() < p_north else 'SOUTH'

        shift = np.random.choice(['Day', 'Night'], p=[0.58, 0.42])

        q = quarters[i]
        w_prob = {'2025Q1': 0.40, '2025Q2': 0.15, '2025Q3': 0.10,
                  '2025Q4': 0.35, '2026Q1': 0.45, '2026Q2': 0.15}.get(q, 0.25)
        weather = 'Adverse' if np.random.rand() < w_prob else 'Clear'
        vehicle = np.random.choice(['Standard', 'Heavy Fleet'], p=[0.68, 0.32])

        data.append({
            'Shipment': i + 1,
            'Date': dates[i].strftime('%Y-%m-%d'),
            'Quarter': q,
            'Driver': driver,
            'HUB': hub,
            'Shift': shift,
            'Weather_Condition': weather,
            'Vehicle_Type': vehicle
        })

    return pd.DataFrame(data)


def calculate_cramers_v(stat, n, shape):
    """
    Calculate Cramér's V effect size to quantify bias strength.

    Formula: V = sqrt( chi2 / (N * min(r-1, k-1)) )

    Interpretation Scale:
    - V < 0.10: Negligible bias (operational noise)
    - 0.10 <= V < 0.30: Small bias (minor operational preference)
    - 0.30 <= V < 0.50: Moderate bias (notable operational disparity)
    - V >= 0.50: Strong bias (severe operational route avoidance)
    """
    r, k = shape
    min_dim = min(r - 1, k - 1)
    if min_dim == 0 or n == 0:
        return 0.0, "N/A"

    v = np.sqrt(stat / (n * min_dim))

    if v < 0.10:
        qual = "Negligible (Operational Noise)"
    elif v < 0.30:
        qual = "Small (Minor Operational Preference)"
    elif v < 0.50:
        qual = "Moderate (Notable Operational Disparity)"
    else:
        qual = "Strong (Severe Operational Route Avoidance)"

    return v, qual


def plot_stacked_bar(df):
    """Create and save stacked bar chart of shipments by driver and hub."""
    plt.rc('font', size=10)
    plt.rc('axes', titlesize=16)
    plt.rc('axes', labelsize=14)
    plt.rc('xtick', labelsize=12)
    plt.rc('ytick', labelsize=12)
    plt.rc('legend', fontsize=12)
    plt.rc('figure', titlesize=18)

    df_count = df.groupby(['Driver', 'HUB'])['Shipment'].count().unstack().fillna(0)

    fig, ax = plt.subplots(figsize=(10, 6))
    df_count.plot(kind="bar", stacked=True, ax=ax, color=['#2b5c8f', '#d95f02'])
    plt.ylabel('Number of Shipments')
    plt.xlabel('Driver ID')
    plt.title('Shipment Volume Allocation by Driver and Hub')
    plt.xticks(rotation=0)
    plt.legend(title='Hub Route', frameon=True)
    plt.tight_layout()
    plt.savefig('shipments_by_driver_hub.png', dpi=200, bbox_inches='tight')
    plt.close()
    print("Saved visualization: shipments_by_driver_hub.png")


def analyze_temporal_trends(df):
    """
    Test whether bias is constant over 18 months or emerging/worsening over time.
    Calculates quarterly Chi-Squared, p-values, and Cramér's V.
    """
    if 'Quarter' not in df.columns:
        print("\n[Temporal Analysis] 'Quarter' column missing. Skipping temporal trend.")
        return None

    quarters = sorted(df['Quarter'].unique())
    results = []

    for q in quarters:
        q_df = df[df['Quarter'] == q]
        q_n = len(q_df)
        q_xtab = pd.crosstab(q_df['HUB'], q_df['Driver'])

        if q_xtab.shape[0] > 1 and q_xtab.shape[1] > 1:
            stat, p, dof, _ = chi2_contingency(q_xtab)
            v, qual = calculate_cramers_v(stat, q_n, q_xtab.shape)
        else:
            stat, p, dof, v, qual = 0.0, 1.0, 0, 0.0, "Insufficient Data"

        north_pct = (q_df['HUB'] == 'NORTH').mean() * 100

        results.append({
            'Quarter': q,
            'Total_Shipments': q_n,
            'North_Route_Pct': round(north_pct, 2),
            'Chi2_Stat': round(stat, 4),
            'p_value': round(p, 6),
            'Cramers_V': round(v, 4),
            'Bias_Strength': qual.split()[0]
        })

    df_temp = pd.DataFrame(results)

    os.makedirs('data', exist_ok=True)
    df_temp.to_csv('data/df_temporal_analysis.csv', index=False)

    fig, ax1 = plt.subplots(figsize=(10, 5))
    ax2 = ax1.twinx()

    quarters_list = df_temp['Quarter'].tolist()
    x = np.arange(len(quarters_list))

    l1 = ax1.plot(x, df_temp['Cramers_V'], color='#d95f02', marker='o', linewidth=2.5, label="Cramér's V (Bias Strength)")
    l2 = ax2.plot(x, df_temp['North_Route_Pct'], color='#2b5c8f', marker='s', linestyle='--', linewidth=2, label="North Route %")

    ax1.set_xlabel('Quarter (18-Month Timeline)')
    ax1.set_ylabel("Cramér's V Effect Size", color='#d95f02')
    ax2.set_ylabel('North Route Allocation %', color='#2b5c8f')
    ax1.set_xticks(x)
    ax1.set_xticklabels(quarters_list)
    ax1.set_ylim(0, max(0.5, df_temp['Cramers_V'].max() * 1.25))
    ax2.set_ylim(0, 50)

    lines = l1 + l2
    labels = [l.get_label() for l in lines]
    ax1.legend(lines, labels, loc='upper left', frameon=True)

    plt.title('Temporal Bias Monitoring: Quarterly Cramér\'s V & North Allocation Trend')
    plt.tight_layout()
    plt.savefig('temporal_bias_trend.png', dpi=200, bbox_inches='tight')
    plt.close()
    print("Saved visualization: temporal_bias_trend.png")

    return df_temp


def perform_confounder_check(df):
    """
    Run stratified analysis and multivariable logistic regression to test
    if driver identity predicts route avoidance after controlling for operational confounders
    (Shift, Weather, Vehicle Type).
    """
    print("\n" + "=" * 60)
    print("CONFOUNDER ANALYSIS & MULTIVARIABLE LOGISTIC REGRESSION")
    print("=" * 60)

    y = (df['HUB'] == 'NORTH').astype(int).values

    drivers_dummies = pd.get_dummies(df['Driver'], prefix='Driver', drop_first=True)

    X_parts = [drivers_dummies]

    if 'Shift' in df.columns:
        shift_dummies = pd.get_dummies(df['Shift'], prefix='Shift', drop_first=True)
        X_parts.append(shift_dummies)

    if 'Weather_Condition' in df.columns:
        weather_dummies = pd.get_dummies(df['Weather_Condition'], prefix='Weather', drop_first=True)
        X_parts.append(weather_dummies)

    if 'Vehicle_Type' in df.columns:
        vehicle_dummies = pd.get_dummies(df['Vehicle_Type'], prefix='Vehicle', drop_first=True)
        X_parts.append(vehicle_dummies)

    X_df = pd.concat(X_parts, axis=1)
    feature_names = list(X_df.columns)
    X = X_df.values

    X_design = np.column_stack([np.ones(X.shape[0]), X])
    all_names = ['Intercept'] + feature_names

    clf = LogisticRegression(C=1e9, solver='lbfgs', max_iter=1000)
    clf.fit(X, y)

    beta = np.concatenate([clf.intercept_, clf.coef_[0]])

    p_hat = 1.0 / (1.0 + np.exp(- X_design @ beta))
    p_hat = np.clip(p_hat, 1e-15, 1 - 1e-15)
    W = np.diag(p_hat * (1.0 - p_hat))
    H = X_design.T @ W @ X_design

    try:
        cov = np.linalg.inv(H)
        se = np.sqrt(np.diag(cov))
    except np.linalg.LinAlgError:
        se = np.zeros_like(beta)

    z_stats = np.where(se > 0, beta / se, 0.0)
    p_values = np.where(se > 0, 2.0 * (1.0 - norm.cdf(np.abs(z_stats))), 1.0)
    odds_ratios = np.exp(beta)
    ci_lower = np.exp(beta - 1.96 * se)
    ci_upper = np.exp(beta + 1.96 * se)

    logit_res = pd.DataFrame({
        'Feature': all_names,
        'Coef': beta.round(4),
        'Std_Error': se.round(4),
        'Odds_Ratio': odds_ratios.round(4),
        'z_stat': z_stats.round(4),
        'p_value': p_values.round(6),
        '95%_CI_Lower': ci_lower.round(4),
        '95%_CI_Upper': ci_upper.round(4)
    })

    print("\n--- Logistic Regression Model Output ---")
    print("Dependent Variable: HUB (1 = NORTH, 0 = SOUTH)")
    print(logit_res.to_string(index=False))

    print("\n--- Stratified Analysis by Operational Features ---")
    if 'Shift' in df.columns:
        print("\n1. Stratified by Shift:")
        for s_val, s_group in df.groupby('Shift'):
            s_tab = pd.crosstab(s_group['HUB'], s_group['Driver'])
            s_stat, s_p, _, _ = chi2_contingency(s_tab)
            print(f"   - Shift [{s_val}]: N={len(s_group)}, Chi2={s_stat:.4f}, p-value={s_p:.4f}")

    if 'Weather_Condition' in df.columns:
        print("\n2. Stratified by Weather Condition:")
        for w_val, w_group in df.groupby('Weather_Condition'):
            w_tab = pd.crosstab(w_group['HUB'], w_group['Driver'])
            w_stat, w_p, _, _ = chi2_contingency(w_tab)
            print(f"   - Weather [{w_val}]: N={len(w_group)}, Chi2={w_stat:.4f}, p-value={w_p:.4f}")

    driver_p_vals = logit_res[logit_res['Feature'].str.startswith('Driver')]['p_value'].values
    driver_sig = any(p_val < 0.05 for p_val in driver_p_vals)

    print("\n--- CONFOUNDER CHECK CONCLUSION ---")
    if driver_sig:
        print("Driver identity REMAINS a statistically significant predictor of hub allocation")
        print("even after controlling for Shift, Weather, and Vehicle Type.")
        print("Conclusion: Route avoidance is a genuine driver-level behavior.")
    else:
        print("Driver identity IS NOT a statistically significant predictor after controlling")
        print("for operational confounders (p > 0.05 for driver coefficients).")
        print("Conclusion: Route allocation differences are explained by shift/weather assignments,")
        print("not individual driver route avoidance.")

    return logit_res


def perform_robustness_checks(df, n_iterations=10000):
    """
    Perform Permutation Test and Bootstrap Resampling as robustness checks for N=269.
    """
    print("\n" + "=" * 60)
    print("ROBUSTNESS CHECKS: PERMUTATION TEST & BOOTSTRAP RESAMPLING")
    print("=" * 60)

    hubs_bin = (df['HUB'] == 'NORTH').astype(int).values
    drivers_mat = pd.get_dummies(df['Driver']).values.astype(int)
    n = len(df)

    obs_xtab = pd.crosstab(df['HUB'], df['Driver'])
    obs_stat, obs_p, _, _ = chi2_contingency(obs_xtab)
    obs_v, _ = calculate_cramers_v(obs_stat, n, obs_xtab.shape)

    def fast_stat(h_bin, d_mat):
        n_tot = len(h_bin)
        n_north = h_bin @ d_mat
        n_tot_driver = d_mat.sum(axis=0)
        n_south = n_tot_driver - n_north

        obs = np.array([n_north, n_south])
        row_sums = obs.sum(axis=1, keepdims=True)
        col_sums = obs.sum(axis=0, keepdims=True)
        exp = (row_sums @ col_sums) / n_tot

        with np.errstate(divide='ignore', invalid='ignore'):
            chi2 = np.sum(np.nan_to_num((obs - exp) ** 2 / exp))
        return chi2

    np.random.seed(42)
    perm_chi2 = np.zeros(n_iterations)
    for i in range(n_iterations):
        shuffled_hubs = np.random.permutation(hubs_bin)
        perm_chi2[i] = fast_stat(shuffled_hubs, drivers_mat)

    empirical_p = np.mean(perm_chi2 >= obs_stat)

    min_dim = min(obs_xtab.shape) - 1
    boot_v = np.zeros(n_iterations)
    for i in range(n_iterations):
        idx = np.random.choice(n, size=n, replace=True)
        b_chi2 = fast_stat(hubs_bin[idx], drivers_mat[idx])
        boot_v[i] = np.sqrt(b_chi2 / (n * min_dim)) if min_dim > 0 else 0.0

    ci_lower, ci_upper = np.percentile(boot_v, [2.5, 97.5])
    boot_mean = np.mean(boot_v)

    print(f"\n1. Permutation Test ({n_iterations:,} iterations):")
    print(f"   - Observed Chi2 Statistic: {obs_stat:.4f}")
    print(f"   - Theoretical Chi2 p-value: {obs_p:.6f}")
    print(f"   - Empirical Monte Carlo p-value: {empirical_p:.6f}")

    print(f"\n2. Bootstrap Resampling ({n_iterations:,} iterations):")
    print(f"   - Observed Cramér's V: {obs_v:.4f}")
    print(f"   - Bootstrap Mean Cramér's V: {boot_mean:.4f}")
    print(f"   - 95% Percentile Confidence Interval: [{ci_lower:.4f}, {ci_upper:.4f}]")

    print("\n--- ROBUSTNESS CONCLUSION ---")
    if abs(obs_p - empirical_p) < 0.02:
        print("Empirical permutation p-value confirms the theoretical Chi-Squared result.")
        print("The test is statistically robust despite the small sample size (N=269).")
    else:
        print("Empirical permutation p-value deviates slightly from asymptotic Chi-Squared.")
        print("Empirical p-value should be preferred for operational decision-making.")

    return empirical_p, ci_lower, ci_upper


def display_dmaic_improve_control(p_val, cramers_v, alpha=0.05):
    """
    Display operational recommendations for DMAIC Improve and Control phases.
    Conditionally branches based on whether statistical bias or notable effect size is present.
    """
    print("\n" + "=" * 60)
    print("DMAIC CYCLE COMPLETION: IMPROVE & CONTROL PHASES")
    print("=" * 60)

    has_bias = (p_val < alpha) or (cramers_v >= 0.10)

    print("\n--- PHASE 4: IMPROVE (Operational Decision) ---")
    if has_bias:
        print("STATUS: Statistically Significant / Operational Bias Detected.")
        print("Action Required: Implement active process improvements to eliminate route selection bias.\n")
        print("1. Algorithmic Dispatch Rotation (Fair-Share System):")
        print("   - Replace manual driver route selection with an automated round-robin dispatch engine.")
        print("   - Enforce an upper bound constraint: No driver may be assigned >35% or <25% North route shipments in a month.")
        print("2. Route Disparity Pay / Shift Allowance:")
        print("   - Introduce a 15% incentive credit for Northern regional hub dispatches to offset road condition friction.")
        print("3. Fleet & Route Infrastructure Upgrade:")
        print("   - Mandate vehicle suspension maintenance for trucks assigned to Northern routes and equip drivers with real-time navigation.")
    else:
        print("STATUS: No Statistically Significant Bias Detected.")
        print(f"Analysis Summary: p-value = {p_val:.4f} (>= {alpha}), Cramér's V = {cramers_v:.4f} (< 0.10).")
        print("Action Required: NO OPERATIONAL INTERVENTION NEEDED.")
        print("Operational Decision: Driver hub allocation is operating within expected natural variation.")
        print("Capital expenditure (incentive pay, dispatch re-engineering) is omitted to avoid over-controlling a stable process.")

    print("\n--- PHASE 5: CONTROL (Continuous Monitoring Framework) ---")
    print("Goal: Ensure allocation key metrics remain balanced sustainably over time.")
    if has_bias:
        print("Control Plan: Monitor post-intervention rotation compliance.")
    else:
        print("Control Plan: Monitor ongoing process performance for emerging trends without active intervention.")

    print("1. Statistical Process Control (SPC) p-Chart:")
    print("   - Track monthly driver Northern route proportion (p-chart) with control limits:")
    print("     UCL / LCL = p_bar +/- 3 * sqrt( p_bar * (1 - p_bar) / n_monthly )")
    print("2. Automated Quarterly Chi-Squared & Cramér's V Trigger:")
    print("   - Action Limit: Alarm triggers if quarterly Cramér's V exceeds 0.15 or monthly p-value < 0.05.")
    print("3. Executive Dashboard Metric:")
    print("   - Report monthly Driver Allocation Disparity Index (DADI = Max Driver % North - Min Driver % North).")
    print("   - Target DADI <= 5.0%.")


def perform_crosstab_analysis(df):
    """Perform cross-tabulation analysis."""
    df_xtab = pd.crosstab(df.HUB, df.Driver, rownames=['index'], colnames=['Driver'])
    df_xtab['All'] = df_xtab.sum(axis=1)

    df_hubperc = (100 * df_xtab / df_xtab.sum(axis=0)).round(2).reset_index()

    os.makedirs('data', exist_ok=True)
    df_xtab.to_csv('data/df_cross_tab.csv')
    df_hubperc.to_csv('data/df_hubperc.csv')

    return df_xtab, df_hubperc


def perform_chi_squared_test(df_xtab):
    """Perform Pearson's Chi-Squared test."""
    cols = [c for c in df_xtab.columns if c != 'All']
    data = [df_xtab[col].values for col in cols]
    stat, p, dof, expected = chi2_contingency(data)
    return stat, p, dof, expected


def display_results(df, df_xtab, df_hubperc, stat, p, dof, v, qual):
    """Display overall analysis results."""
    print("=" * 60)
    print("THE HUB BIAS FILES - DRIVER HUB ALLOCATION ANALYSIS")
    print("=" * 60)

    print(f"\n--- DATA SUMMARY ---")
    print(f"Total Shipments: {len(df):,}")
    print(f"Drivers (N): {df['Driver'].nunique()} ({', '.join(sorted(df['Driver'].unique()))})")
    print(f"Hubs: {df['HUB'].nunique()} ({', '.join(sorted(df['HUB'].unique()))})")
    if 'Date' in df.columns:
        print(f"Date Range: {df['Date'].min()} to {df['Date'].max()} (18 Months)")

    print(f"\n--- CROSS TABULATION ---")
    print(df_xtab)

    print(f"\n--- PERCENTAGE BY HUB ---")
    print(df_hubperc.to_string(index=False))

    print(f"\n--- STATISTICAL SIGNIFICANCE & EFFECT SIZE ---")
    print(f"Chi-squared statistic: {stat:.4f}")
    print(f"Degrees of freedom: {dof}")
    print(f"p-value: {p:.6f}")
    print(f"Cramér's V (Effect Size): {v:.4f}")
    print(f"Bias Strength Qualitative: {qual}")

    alpha = 0.05
    print(f"\n--- HYPOTHESIS CONCLUSION (alpha = {alpha}) ---")
    if p < alpha:
        print("REJECT the null hypothesis.")
        print("There IS a statistically significant relationship between drivers and hub allocation.")
        print(f"Operational Assessment: The bias strength is '{qual}'.")
    else:
        print("FAIL TO REJECT the null hypothesis.")
        print("There is NO statistically significant relationship between drivers and hub allocation.")
        print(f"Operational Assessment: Any allocation difference is '{qual}'.")


def main():
    """Main execution function."""
    try:
        df = load_data()
        print("Data loaded successfully from file.")
    except Exception as e:
        print(f"Data file load error ({e}). Generating enriched sample data.")
        df = create_sample_data()

    plot_stacked_bar(df)
    df_xtab, df_hubperc = perform_crosstab_analysis(df)

    stat, p, dof, expected = perform_chi_squared_test(df_xtab)
    v, qual = calculate_cramers_v(stat, len(df), (df['HUB'].nunique(), df['Driver'].nunique()))
    display_results(df, df_xtab, df_hubperc, stat, p, dof, v, qual)

    analyze_temporal_trends(df)

    perform_confounder_check(df)

    perform_robustness_checks(df, n_iterations=10000)

    # Pass p and v to display_dmaic_improve_control for conditional narrative branching
    display_dmaic_improve_control(p, v)


if __name__ == "__main__":
    main()
