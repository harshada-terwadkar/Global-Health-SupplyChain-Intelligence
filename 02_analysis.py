import pandas as pd
import numpy as np
import warnings
warnings.filterwarnings('ignore')

USAID_Shipments = pd.read_excel('/Users/harshadaterwadkar/Desktop/Project/HIV_SupplyChain_Project/cleaned/USAID_Shipments_cleaned.xlsx')
USAID_Estimates = pd.read_excel('/Users/harshadaterwadkar/Desktop/Project/HIV_SupplyChain_Project/cleaned/USAID_Estimates_cleaned.xlsx')
WorldBank_GDP = pd.read_excel('/Users/harshadaterwadkar/Desktop/Project/HIV_SupplyChain_Project/cleaned/WorldBank_GDP_cleaned.xlsx')
WorldBank_Health_Spend = pd.read_excel('/Users/harshadaterwadkar/Desktop/Project/HIV_SupplyChain_Project/cleaned/WorldBank_Health_Spend_cleaned.xlsx')
# Fix all numeric columns immediately after loading
merged_cols = ['Freight Cost (USD)', 'Weight (Kilograms)',
               'Line Item Value', 'Unit Price',
               'Line Item Quantity', 'Delivery Delay (Days)']

for col in merged_cols:
    if col in USAID_Shipments.columns:
        USAID_Shipments[col] = pd.to_numeric(USAID_Shipments[col], errors='coerce')

print("All numeric columns fixed")
print(USAID_Shipments.dtypes)
print(USAID_Shipments.shape)
print(USAID_Estimates.shape)
print(WorldBank_GDP.shape)
print(WorldBank_Health_Spend.shape)

USAID_Shipments['Year'] = USAID_Shipments['Delivered to Client Date'].dt.year
print(USAID_Shipments['Year'].value_counts().sort_index())

merged = USAID_Shipments.merge(
    USAID_Estimates,
    on=['Country', 'Year'],
    how='left'
)

print(merged.shape)
print(merged.columns.tolist())

merged = merged.merge(
    WorldBank_GDP,
    left_on=['Country', 'Year'],
    right_on=['Country Name', 'Year'],
    how='left'
)

merged = merged.drop(columns=['Country Name', 'Country Code'])

print(merged.shape)
print(merged.columns.tolist())
merged = merged.merge(
    WorldBank_Health_Spend,
    left_on=['Country', 'Year'],
    right_on=['Country Name', 'Year'],
    how='left'
)

merged = merged.drop(columns=['Country Name', 'Country Code'])

print(merged.shape)
print(merged.columns.tolist())
merged.to_excel('/Users/harshadaterwadkar/Desktop/Project/HIV_SupplyChain_Project/cleaned/master_table.xlsx', index=False)
print("Master table saved successfully")
print(f"Total rows: {len(merged):,}")
print(f"Total columns: {len(merged.columns)}")


print(merged['PLHIV'].isna().sum())
print(merged['ART_Coverage'].isna().sum())
print(merged['New_Infections'].isna().sum())
print(merged['GDP_Per_Capita'].isna().sum())
print(merged['Health_Spend_PCT_GDP'].isna().sum())
# Fix missing values using interpolation per country
cols_to_interpolate = [
    'PLHIV',
    'ART_Coverage',
    'New_Infections',
    'GDP_Per_Capita',
    'Health_Spend_PCT_GDP'
]

merged = merged.sort_values(['Country', 'Year'])

for col in cols_to_interpolate:
    merged[col] = merged.groupby('Country')[col].transform(
        lambda x: x.interpolate(method='linear', limit_direction='both')
    )

print(merged['PLHIV'].isna().sum())
print(merged['ART_Coverage'].isna().sum())
print(merged['New_Infections'].isna().sum())
print(merged['GDP_Per_Capita'].isna().sum())
print(merged['Health_Spend_PCT_GDP'].isna().sum())

missing_countries = merged[merged['PLHIV'].isna()]['Country'].unique()
print(f"Countries with no PLHIV data: {len(missing_countries)}")
print(missing_countries)

print(USAID_Estimates[USAID_Estimates['Country'].str.contains('Ivoire|Ivory|Cote', case=False)]['Country'].unique())
print(USAID_Estimates[USAID_Estimates['Country'].str.contains('Viet|Vietnam', case=False)]['Country'].unique())
# Fix country name mismatches
USAID_Estimates['Country'] = USAID_Estimates['Country'].replace({
    "Côte d'Ivoire" : "Ivory Coast",
    "Viet Nam"      : "Vietnam"
})

# Redo the merge with fixed names
merged = USAID_Shipments.merge(
    USAID_Estimates,
    on=['Country', 'Year'],
    how='left'
)

merged = merged.merge(
    WorldBank_GDP,
    left_on=['Country', 'Year'],
    right_on=['Country Name', 'Year'],
    how='left'
)
merged = merged.drop(columns=['Country Name', 'Country Code'])

merged = merged.merge(
    WorldBank_Health_Spend,
    left_on=['Country', 'Year'],
    right_on=['Country Name', 'Year'],
    how='left'
)
merged = merged.drop(columns=['Country Name', 'Country Code'])

# Check missing values now
print(merged['PLHIV'].isna().sum())
print(merged['ART_Coverage'].isna().sum())
print(merged['New_Infections'].isna().sum())
print(merged['GDP_Per_Capita'].isna().sum())
print(merged['Health_Spend_PCT_GDP'].isna().sum())

# Fix remaining New_Infections missing values
merged['New_Infections'] = merged.groupby('Country')['New_Infections'].transform(
    lambda x: x.interpolate(method='linear', limit_direction='both')
)

# For GDP and Health Spend — fill with country median
merged['GDP_Per_Capita'] = merged.groupby('Country')['GDP_Per_Capita'].transform(
    lambda x: x.fillna(x.median())
)

merged['Health_Spend_PCT_GDP'] = merged.groupby('Country')['Health_Spend_PCT_GDP'].transform(
    lambda x: x.fillna(x.median())
)

# Check remaining missing
print(merged['PLHIV'].isna().sum())
print(merged['ART_Coverage'].isna().sum())
print(merged['New_Infections'].isna().sum())
print(merged['GDP_Per_Capita'].isna().sum())
print(merged['Health_Spend_PCT_GDP'].isna().sum())

print("Missing New_Infections countries:")
print(merged[merged['New_Infections'].isna()]['Country'].unique())

print("\nMissing GDP countries:")
print(merged[merged['GDP_Per_Capita'].isna()]['Country'].unique())
print(WorldBank_GDP[WorldBank_GDP['Country Name'].str.contains('Ivoire|Ivory', case=False)]['Country Name'].unique())
print(WorldBank_GDP[WorldBank_GDP['Country Name'].str.contains('Viet', case=False)]['Country Name'].unique())
print(WorldBank_GDP[WorldBank_GDP['Country Name'].str.contains('Tanzania', case=False)]['Country Name'].unique())
print(WorldBank_GDP[WorldBank_GDP['Country Name'].str.contains('Kyrg', case=False)]['Country Name'].unique())
print(WorldBank_GDP[WorldBank_GDP['Country Name'].str.contains('Congo', case=False)]['Country Name'].unique())
# Fix World Bank country names to match our master table
WorldBank_GDP['Country Name'] = WorldBank_GDP['Country Name'].replace({
    "Cote d'Ivoire"  : "Ivory Coast",
    "Viet Nam"       : "Vietnam",
    "Tanzania"       : "United Republic of Tanzania",
    "Kyrgyz Republic": "Kyrgyzstan",
    "Congo, Dem. Rep.": "Democratic Republic of the Congo"
})

WorldBank_Health_Spend['Country Name'] = WorldBank_Health_Spend['Country Name'].replace({
    "Cote d'Ivoire"  : "Ivory Coast",
    "Viet Nam"       : "Vietnam",
    "Tanzania"       : "United Republic of Tanzania",
    "Kyrgyz Republic": "Kyrgyzstan",
    "Congo, Dem. Rep.": "Democratic Republic of the Congo"
})

# Redo all 3 merges again with fixed names
merged = USAID_Shipments.merge(
    USAID_Estimates,
    on=['Country', 'Year'],
    how='left'
)

merged = merged.merge(
    WorldBank_GDP,
    left_on=['Country', 'Year'],
    right_on=['Country Name', 'Year'],
    how='left'
)
merged = merged.drop(columns=['Country Name', 'Country Code'])

merged = merged.merge(
    WorldBank_Health_Spend,
    left_on=['Country', 'Year'],
    right_on=['Country Name', 'Year'],
    how='left'
)
merged = merged.drop(columns=['Country Name', 'Country Code'])

# Check missing values
print(merged['PLHIV'].isna().sum())
print(merged['ART_Coverage'].isna().sum())
print(merged['New_Infections'].isna().sum())
print(merged['GDP_Per_Capita'].isna().sum())
print(merged['Health_Spend_PCT_GDP'].isna().sum())
# Fix 29 missing New_Infections
# Pakistan, Lebanon, Liberia have no UNAIDS data
# Fill with 0 — these are genuinely suppressed/unreported values
merged['New_Infections'] = merged['New_Infections'].fillna(0)

# Fix 278 missing Health_Spend
# Fill with global median — best estimate for unknown values
global_median = merged['Health_Spend_PCT_GDP'].median()
merged['Health_Spend_PCT_GDP'] = merged['Health_Spend_PCT_GDP'].fillna(global_median)

# Final check
print(merged['PLHIV'].isna().sum())
print(merged['ART_Coverage'].isna().sum())
print(merged['New_Infections'].isna().sum())
print(merged['GDP_Per_Capita'].isna().sum())
print(merged['Health_Spend_PCT_GDP'].isna().sum())
merged.to_excel('/Users/harshadaterwadkar/Desktop/Project/HIV_SupplyChain_Project/cleaned/master_table.xlsx', index=False)
print("Master table updated and saved")
print(f"Shape: {merged.shape}")

delivery_performance = merged.groupby('Country').agg(
    Total_Shipments=('ID', 'count'),
    Late_Shipments=('Delivery Delay (Days)', lambda x: (x > 0).sum()),
    Avg_Delay=('Delivery Delay (Days)', 'mean'),
    Max_Delay=('Delivery Delay (Days)', 'max')
).reset_index()

delivery_performance['OnTime_Rate_%'] = round(
    100 - (delivery_performance['Late_Shipments'] / delivery_performance['Total_Shipments'] * 100), 2
)

delivery_performance = delivery_performance.sort_values('OnTime_Rate_%', ascending=True)

print(delivery_performance.head(10))

# Save delivery performance
delivery_performance.to_excel('/Users/harshadaterwadkar/Desktop/Project/HIV_SupplyChain_Project/cleaned/delivery_performance.xlsx', index=False)
print("Delivery performance saved")

# Analysis by shipment mode
mode_performance = merged.groupby('Shipment Mode').agg(
    Total_Shipments=('ID', 'count'),
    Late_Shipments=('Delivery Delay (Days)', lambda x: (x > 0).sum()),
    Avg_Delay=('Delivery Delay (Days)', 'mean'),
    Avg_Freight_Cost=('Freight Cost (USD)', 'mean'),
    Avg_Weight=('Weight (Kilograms)', 'mean')
).reset_index()

mode_performance['OnTime_Rate_%'] = round(
    100 - (mode_performance['Late_Shipments'] / mode_performance['Total_Shipments'] * 100), 2
)

mode_performance['Cost_Per_KG'] = round(
    mode_performance['Avg_Freight_Cost'] / mode_performance['Avg_Weight'], 2
)

mode_performance = mode_performance.sort_values('OnTime_Rate_%', ascending=False)
print(mode_performance)

merged['Freight Cost (USD)'] = pd.to_numeric(merged['Freight Cost (USD)'], errors='coerce')
merged['Weight (Kilograms)'] = pd.to_numeric(merged['Weight (Kilograms)'], errors='coerce')
merged['Line Item Value'] = pd.to_numeric(merged['Line Item Value'], errors='coerce')
merged['Unit Price'] = pd.to_numeric(merged['Unit Price'], errors='coerce')
merged['Line Item Quantity'] = pd.to_numeric(merged['Line Item Quantity'], errors='coerce')
merged['Delivery Delay (Days)'] = pd.to_numeric(merged['Delivery Delay (Days)'], errors='coerce')

print("All numeric columns fixed")

# Analysis 3 — Treatment Gap
treatment_gap = merged.groupby(['Country', 'Year']).agg(
    Units_Shipped=('Line Item Quantity', 'sum'),
    PLHIV=('PLHIV', 'mean'),
    ART_Coverage=('ART_Coverage', 'mean')
).reset_index()

treatment_gap['Coverage_Rate_%'] = round(
    (treatment_gap['ART_Coverage'] / treatment_gap['PLHIV']) * 100, 2
)

treatment_gap['Treatment_Gap'] = round(
    treatment_gap['PLHIV'] - treatment_gap['ART_Coverage'], 0
)

treatment_gap = treatment_gap.sort_values('Coverage_Rate_%', ascending=True)

print(treatment_gap.head(10))

# Save treatment gap
treatment_gap.to_excel('/Users/harshadaterwadkar/Desktop/Project/HIV_SupplyChain_Project/cleaned/treatment_gap.xlsx', index=False)
print("Treatment gap saved")

# Analysis 4 — Vendor Scorecard
vendor_scorecard = merged.groupby('Vendor').agg(
    Total_Shipments=('ID', 'count'),
    Late_Shipments=('Delivery Delay (Days)', lambda x: (x > 0).sum()),
    Avg_Delay=('Delivery Delay (Days)', 'mean'),
    Avg_Freight_Cost=('Freight Cost (USD)', 'mean'),
    Total_Value=('Line Item Value', 'sum'),
    Avg_Cost_Per_Unit=('Unit Price', 'mean')
).reset_index()

vendor_scorecard['OnTime_Rate_%'] = round(
    100 - (vendor_scorecard['Late_Shipments'] / vendor_scorecard['Total_Shipments'] * 100), 2
)

vendor_scorecard = vendor_scorecard.sort_values('OnTime_Rate_%', ascending=True)

print(vendor_scorecard.head(10))

# Save vendor scorecard
vendor_scorecard.to_excel('/Users/harshadaterwadkar/Desktop/Project/HIV_SupplyChain_Project/cleaned/vendor_scorecard.xlsx', index=False)
print("Vendor scorecard saved")

# Analysis 5 — Freight Cost Anomaly Detection
merged['Cost_Per_KG'] = merged['Freight Cost (USD)'] / merged['Weight (Kilograms)']

# Calculate average cost per kg by shipment mode
mode_avg = merged.groupby('Shipment Mode')['Cost_Per_KG'].mean()

# Flag anomalies — shipments costing more than 3x the mode average
merged['Expected_Cost_Per_KG'] = merged['Shipment Mode'].map(mode_avg)
merged['Anomaly_Score'] = merged['Cost_Per_KG'] / merged['Expected_Cost_Per_KG']
merged['Is_Anomaly'] = merged['Anomaly_Score'] > 3

anomalies = merged[merged['Is_Anomaly'] == True][[
    'Country', 'Vendor', 'Shipment Mode',
    'Item Description', 'Freight Cost (USD)',
    'Weight (Kilograms)', 'Cost_Per_KG',
    'Expected_Cost_Per_KG', 'Anomaly_Score'
]].sort_values('Anomaly_Score', ascending=False)

print(f"Total anomalous shipments: {len(anomalies)}")
print(f"Total overspend estimate: ${anomalies['Freight Cost (USD)'].sum():,.0f}")
print(anomalies.head(5))

# Save anomalies
anomalies.to_excel('/Users/harshadaterwadkar/Desktop/Project/HIV_SupplyChain_Project/cleaned/freight_anomalies.xlsx', index=False)
print("Freight anomalies saved")

# Save final master table with all calculated columns
merged.to_excel('/Users/harshadaterwadkar/Desktop/Project/HIV_SupplyChain_Project/cleaned/master_table.xlsx', index=False)
print("Final master table saved")

# Save mode performance
mode_performance.to_excel('/Users/harshadaterwadkar/Desktop/Project/HIV_SupplyChain_Project/cleaned/mode_performance.xlsx', index=False)
print("Mode performance saved")

print("\n" + "=" * 50)
print("ALL ANALYSIS FILES SAVED")
print("=" * 50)
print(f"master_table.xlsx        — {len(merged):,} rows")
print(f"delivery_performance.xlsx — {len(delivery_performance)} countries")
print(f"treatment_gap.xlsx        — {len(treatment_gap)} country-year rows")
print(f"vendor_scorecard.xlsx     — {len(vendor_scorecard)} vendors")
print(f"freight_anomalies.xlsx    — {len(anomalies)} anomalous shipments")
print(f"mode_performance.xlsx     — {len(mode_performance)} shipment modes")
print("\nAnalysis complete. Ready for forecasting and Power BI.")
