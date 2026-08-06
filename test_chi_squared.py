"""
Unit Test Suite for The Hub Bias Files - Chi-Squared Analysis & DMAIC Framework

Tests cover:
1. Cramér's V formula and qualitative thresholds
2. Pearson Chi-Squared test outputs
3. Permutation test empirical p-values & Bootstrap 95% CIs
4. Multivariable Logistic Regression model schema & odds ratios
5. Temporal trend analysis quarterly aggregations
6. Dynamic N-driver scaling (N=5 drivers)
7. Conditional DMAIC Improve/Control decision branching
"""

import pytest
import numpy as np
import pandas as pd
from scipy.stats import chi2_contingency
from chi_squared_test import (
    calculate_cramers_v,
    perform_chi_squared_test,
    perform_crosstab_analysis,
    analyze_temporal_trends,
    perform_confounder_check,
    perform_robustness_checks,
    create_sample_data,
    display_dmaic_improve_control
)


def test_cramers_v_calculation():
    """Test Cramér's V calculation and qualitative threshold labels."""
    # Case 1: Perfect independence (Chi2 = 0, V = 0)
    v_zero, qual_zero = calculate_cramers_v(0.0, 100, (2, 3))
    assert pytest.approx(v_zero, abs=1e-5) == 0.0
    assert "Negligible" in qual_zero

    # Case 2: Strong association (Chi2 = 40, N = 100, r=2, k=2 -> V = sqrt(40/100) = 0.6325)
    v_strong, qual_strong = calculate_cramers_v(40.0, 100, (2, 2))
    assert pytest.approx(v_strong, abs=1e-3) == 0.6325
    assert "Strong" in qual_strong

    # Case 3: Edge case N=0 or min_dim=0
    v_edge, qual_edge = calculate_cramers_v(5.0, 0, (2, 2))
    assert v_edge == 0.0
    assert qual_edge == "N/A"


def test_chi_squared_test_output():
    """Test Pearson's Chi-Squared test cross-tabulation and stat calculation."""
    df_sample = pd.DataFrame({
        'Driver': ['D1', 'D1', 'D2', 'D2', 'D3', 'D3'],
        'HUB': ['NORTH', 'SOUTH', 'NORTH', 'SOUTH', 'SOUTH', 'SOUTH']
    })
    df_xtab, df_hubperc = perform_crosstab_analysis(df_sample)
    stat, p, dof, expected = perform_chi_squared_test(df_xtab)

    assert stat >= 0.0
    assert 0.0 <= p <= 1.0
    assert dof == 2
    assert 'All' in df_xtab.columns


def test_permutation_and_bootstrap_robustness():
    """Test permutation empirical p-value and bootstrap confidence interval bounds."""
    df_sample = create_sample_data(n_records=100, n_drivers=3)
    emp_p, ci_l, ci_u = perform_robustness_checks(df_sample, n_iterations=200)

    assert 0.0 <= emp_p <= 1.0
    assert 0.0 <= ci_l <= ci_u <= 1.0


def test_confounder_logistic_regression():
    """Test multivariable logistic regression model output schema and coefficients."""
    df_sample = create_sample_data(n_records=150, n_drivers=3)
    logit_res = perform_confounder_check(df_sample)

    expected_cols = ['Feature', 'Coef', 'Std_Error', 'Odds_Ratio', 'z_stat', 'p_value', '95%_CI_Lower', '95%_CI_Upper']
    for col in expected_cols:
        assert col in logit_res.columns

    assert 'Intercept' in logit_res['Feature'].values
    assert not logit_res['Odds_Ratio'].isnull().any()


def test_temporal_trends_structure(tmp_path):
    """Test quarterly temporal trend aggregation and CSV export."""
    df_sample = create_sample_data(n_records=180, n_drivers=3)
    df_temp = analyze_temporal_trends(df_sample)

    assert df_temp is not None
    assert 'Quarter' in df_temp.columns
    assert 'Cramers_V' in df_temp.columns
    assert len(df_temp) >= 4  # At least 4 quarters across 18 months


def test_n_drivers_scaling():
    """Test dynamic scalability for N=5 drivers."""
    df_n5 = create_sample_data(n_records=300, n_drivers=5)
    assert df_n5['Driver'].nunique() == 5

    df_xtab, _ = perform_crosstab_analysis(df_n5)
    stat, p, dof, expected = perform_chi_squared_test(df_xtab)

    assert dof == 4  # (2-1) * (5-1) = 4 degrees of freedom
    assert stat >= 0.0


def test_dmaic_improve_conditional_branching(capsys):
    """Test conditional branching of display_dmaic_improve_control for bias vs no-bias scenarios."""
    # Case A: No bias (p=0.41, V=0.08)
    display_dmaic_improve_control(p_val=0.41, cramers_v=0.08)
    captured_no_bias = capsys.readouterr().out
    assert "NO OPERATIONAL INTERVENTION NEEDED" in captured_no_bias
    assert "operating within expected natural variation" in captured_no_bias

    # Case B: Bias present (p=0.01, V=0.35)
    display_dmaic_improve_control(p_val=0.01, cramers_v=0.35)
    captured_bias = capsys.readouterr().out
    assert "Action Required: Implement active process improvements" in captured_bias
    assert "Algorithmic Dispatch Rotation" in captured_bias
