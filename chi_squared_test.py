"""
The Hub Bias Files - Chi-Squared Test

Created and developed by piku020505 (https://github.com/piku020505).

This script performs a Chi-Squared test to analyze whether there is a
relationship between drivers and hub allocation in a transportation network.
"""

import pandas as pd
import matplotlib.pyplot as plt
from scipy.stats import chi2_contingency


def load_data():
    """Load shipment data from Excel file."""
    df = pd.read_excel('data/df_hub.xlsx')
    return df


def create_sample_data():
    """Create sample data for demonstration."""
    import numpy as np
    np.random.seed(42)

    drivers = ['D1', 'D2', 'D3']
    hubs = ['NORTH', 'SOUTH']

    data = []
    for i in range(269):
        driver = np.random.choice(drivers, p=[0.36, 0.25, 0.39])
        # Slightly different hub allocation per driver
        if driver == 'D1':
            hub = np.random.choice(hubs, p=[0.17, 0.83])
        elif driver == 'D2':
            hub = np.random.choice(hubs, p=[0.22, 0.78])
        else:
            hub = np.random.choice(hubs, p=[0.25, 0.75])
        data.append({'Shipment': i+1, 'Driver': driver, 'HUB': hub})

    return pd.DataFrame(data)


def plot_stacked_bar(df):
    """Create and save stacked bar chart of shipments by driver and hub."""
    # Set font sizes
    plt.rc('font', size=8)
    plt.rc('axes', titlesize=24)
    plt.rc('axes', labelsize=24)
    plt.rc('xtick', labelsize=24)
    plt.rc('ytick', labelsize=24)
    plt.rc('legend', fontsize=18)
    plt.rc('figure', titlesize=24)

    df_count = df.groupby(['Driver', 'HUB'])['Shipment'].count().unstack().fillna(0)

    fig, ax = plt.subplots(figsize=(10, 7))
    df_count.plot(kind="bar", stacked=True, ax=ax)
    plt.ylabel('Shipments')
    plt.title('Shipments by Driver and Hub')
    plt.tight_layout()
    plt.savefig('shipments_by_driver_hub.png', dpi=150, bbox_inches='tight')
    plt.close()
    print("Saved: shipments_by_driver_hub.png")


def perform_crosstab_analysis(df):
    """Perform cross-tabulation analysis."""
    # Cross Tab
    df_xtab = pd.crosstab(df.HUB, df.Driver, rownames=['index'], colnames=['Driver'])
    df_xtab['All'] = df_xtab.sum(axis=1)

    # Percentage by HUB
    df_hubperc = (100 * df_xtab / df_xtab.sum(axis=0)).round(2).reset_index()

    # Save results
    df_xtab.to_csv('data/df_cross_tab.csv')
    df_hubperc.to_csv('data/df_hubperc.csv')

    return df_xtab, df_hubperc


def perform_chi_squared_test(df_xtab):
    """Perform Pearson's Chi-Squared test."""
    # Create contingency table (exclude 'All' column)
    cols = [c for c in df_xtab.columns if c != 'All']
    data = [df_xtab[col].values for col in cols]

    stat, p, dof, expected = chi2_contingency(data)

    return stat, p, dof, expected


def display_results(df, df_xtab, df_hubperc, stat, p, dof):
    """Display analysis results."""
    print("=" * 60)
    print("THE HUB BIAS FILES - DRIVER HUB ALLOCATION ANALYSIS")
    print("=" * 60)

    print(f"\n--- DATA SUMMARY ---")
    print(f"Total Shipments: {len(df):,}")
    print(f"Drivers: {df['Driver'].nunique()}")
    print(f"Hubs: {df['HUB'].nunique()}")

    print(f"\n--- CROSS TABULATION ---")
    print(df_xtab)

    print(f"\n--- PERCENTAGE BY HUB ---")
    print(df_hubperc.to_string(index=False))

    print(f"\n--- CHI-SQUARED TEST RESULTS ---")
    print(f"Chi-squared statistic: {stat:.4f}")
    print(f"Degrees of freedom: {dof}")
    print(f"p-value: {p:.6f}")

    alpha = 0.05
    print(f"\n--- CONCLUSION (alpha = {alpha}) ---")
    if p < alpha:
        print("REJECT the null hypothesis.")
        print("There IS a statistically significant relationship between")
        print("drivers and hub allocation.")
    else:
        print("FAIL TO REJECT the null hypothesis.")
        print("There is NO statistically significant relationship between")
        print("drivers and hub allocation.")
        print("The differences in allocation appear to be due to chance.")


def main():
    """Main function for Chi-Squared analysis."""
    # Load or create data
    try:
        df = load_data()
        print("Data loaded from file.")
    except FileNotFoundError:
        print("Data file not found. Using sample data.")
        df = create_sample_data()

    # Create visualization
    plot_stacked_bar(df)

    # Perform cross-tabulation
    df_xtab, df_hubperc = perform_crosstab_analysis(df)

    # Perform Chi-Squared test
    stat, p, dof, expected = perform_chi_squared_test(df_xtab)

    # Display results
    display_results(df, df_xtab, df_hubperc, stat, p, dof)


if __name__ == "__main__":
    main()
