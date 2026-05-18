import pandas as pd
import numpy as np
import warnings
warnings.filterwarnings('ignore')
USAID_Shipments_raw = pd.read_excel('/Users/harshadaterwadkar/Desktop/Project/HIV_SupplyChain_Project/raw/USAID_Shipments.xlsx')
USAID_Estimates_raw = pd.read_csv('/Users/harshadaterwadkar/Desktop/Project/HIV_SupplyChain_Project/raw/USAID_Estimates_CSV.csv')
WorldBank_Health_Spend_raw = pd.read_excel('/Users/harshadaterwadkar/Desktop/Project/HIV_SupplyChain_Project/raw/WorldBank_GDP.xlsx')
WorldBank_GDP_raw = pd.read_excel('/Users/harshadaterwadkar/Desktop/Project/HIV_SupplyChain_Project/raw/WorldBank_Health_Spend.xlsx')
print(USAID_Shipments_raw.shape)
print(USAID_Estimates_raw.shape)
print(WorldBank_GDP_raw.shape)
print(WorldBank_Health_Spend_raw.shape)
cols_to_keep = [
    'ID',
    'Country',
    'Shipment Mode',
    'Scheduled Delivery Date',
    'Delivered to Client Date',
    'Product Group',
    'Sub Classification',
    'Vendor',
    'Item Description',
    'Unit of Measure (Per Pack)',
    'Line Item Quantity',
    'Line Item Value',
    'Unit Price',
    'Weight (Kilograms)',
    'Freight Cost (USD)'
]

USAID_Shipments = USAID_Shipments_raw[cols_to_keep].copy()
print(USAID_Shipments.shape)
USAID_Shipments['Scheduled Delivery Date'] = pd.to_datetime(USAID_Shipments['Scheduled Delivery Date'], errors='coerce')
USAID_Shipments['Delivered to Client Date'] = pd.to_datetime(USAID_Shipments['Delivered to Client Date'], errors='coerce')

print(USAID_Shipments['Scheduled Delivery Date'].isna().sum())
print(USAID_Shipments['Delivered to Client Date'].isna().sum())
USAID_Shipments['Delivery Delay (Days)'] = (
    USAID_Shipments['Delivered to Client Date'] - USAID_Shipments['Scheduled Delivery Date']
).dt.days

print(USAID_Shipments['Delivery Delay (Days)'].describe())
USAID_Shipments['Freight Cost (USD)'] = pd.to_numeric(USAID_Shipments['Freight Cost (USD)'], errors='coerce')
USAID_Shipments['Line Item Value']    = pd.to_numeric(USAID_Shipments['Line Item Value'],     errors='coerce')
USAID_Shipments['Unit Price']         = pd.to_numeric(USAID_Shipments['Unit Price'],          errors='coerce')
USAID_Shipments['Line Item Quantity'] = pd.to_numeric(USAID_Shipments['Line Item Quantity'],  errors='coerce')

print(USAID_Shipments['Freight Cost (USD)'].isna().sum())
print(USAID_Shipments['Unit Price'].isna().sum())
country_fixes = {
    "Cote d'Ivoire"   : "Ivory Coast",
    "Côte d'Ivoire"   : "Ivory Coast",
    "Congo, DRC"      : "Democratic Republic of the Congo",
    "Congo, Republic" : "Republic of the Congo",
    "Tanzania"        : "United Republic of Tanzania",
    "Swaziland"       : "Eswatini",
    "Burma"           : "Myanmar",
    "Cape Verde"      : "Cabo Verde",
}

USAID_Shipments['Country'] = USAID_Shipments['Country'].str.strip()
USAID_Shipments['Country'] = USAID_Shipments['Country'].replace(country_fixes)

print(USAID_Shipments['Country'].nunique())
print(USAID_Shipments['Country'].unique())

before = len(USAID_Shipments)

USAID_Shipments = USAID_Shipments.dropna(subset=['Country', 'Line Item Quantity'])
USAID_Shipments = USAID_Shipments[USAID_Shipments['Line Item Quantity'] > 0]
USAID_Shipments = USAID_Shipments[
    (USAID_Shipments['Delivery Delay (Days)'].isna()) |
    (USAID_Shipments['Delivery Delay (Days)'].between(-30, 365))
]

after = len(USAID_Shipments)
print(f"Rows removed: {before - after}")
print(f"Rows remaining: {after}")

indicators_needed = [
    'People living with HIV',
    'People receiving antiretroviral therapy',
    'New HIV Infections'
]

USAID_Estimates = USAID_Estimates_raw[
    (USAID_Estimates_raw['Area Level'] == 2) &
    (USAID_Estimates_raw['Subgroup'].isin(['All ages estimate', 'All ages'])) &
    (USAID_Estimates_raw['Indicator'].isin(indicators_needed))
].copy()

print(USAID_Estimates.shape)
print(USAID_Estimates['Indicator'].unique())
print(USAID_Estimates['Area'].nunique())

print(USAID_Estimates_raw['Indicator'].unique())
print([x for x in USAID_Estimates_raw['Indicator'].unique() if 'antiretroviral' in x.lower()])
print(USAID_Estimates_raw[
    USAID_Estimates_raw['Indicator'] == 'People receiving antiretroviral therapy'
]['Subgroup'].unique())
USAID_Estimates = USAID_Estimates[['Indicator', 'Area', 'Time Period', 'Data value']].copy()

USAID_Estimates = USAID_Estimates.rename(columns={
    'Area'        : 'Country',
    'Time Period' : 'Year',
    'Data value'  : 'Value'
})

print(USAID_Estimates.shape)
print(USAID_Estimates.head())
USAID_Estimates_pivot = USAID_Estimates.pivot_table(
    index=['Country', 'Year'],
    columns='Indicator',
    values='Value'
).reset_index()

USAID_Estimates_pivot.columns.name = None

USAID_Estimates_pivot = USAID_Estimates_pivot.rename(columns={
    'People living with HIV'                  : 'PLHIV',
    'People receiving antiretroviral therapy' : 'ART_Coverage',
    'New HIV Infections'                      : 'New_Infections'
})

print(USAID_Estimates_pivot.shape)
print(USAID_Estimates_pivot.head())
USAID_Estimates_pivot = USAID_Estimates_pivot[
    USAID_Estimates_pivot['Year'].between(2006, 2015)
]
year_cols = list(range(2006, 2016))
available_years_gdp = [c for c in year_cols if c in WorldBank_GDP_raw.columns]

WorldBank_GDP = WorldBank_GDP_raw[['Country Name', 'Country Code'] + available_years_gdp].copy()
WorldBank_GDP = WorldBank_GDP[WorldBank_GDP['Country Code'].str.len() == 3]

WorldBank_GDP = WorldBank_GDP.melt(
    id_vars=['Country Name', 'Country Code'],
    value_vars=available_years_gdp,
    var_name='Year',
    value_name='GDP_Per_Capita'
)

WorldBank_GDP['Year'] = WorldBank_GDP['Year'].astype(int)
WorldBank_GDP = WorldBank_GDP.dropna(subset=['GDP_Per_Capita'])

print(WorldBank_GDP.shape)
print(WorldBank_GDP.head())
print(USAID_Estimates_pivot.shape)
print(USAID_Estimates_pivot['Year'].unique())
available_years_h = [c for c in year_cols if c in WorldBank_Health_Spend_raw.columns]

WorldBank_Health_Spend = WorldBank_Health_Spend_raw[['Country Name', 'Country Code'] + available_years_h].copy()
WorldBank_Health_Spend = WorldBank_Health_Spend[WorldBank_Health_Spend['Country Code'].str.len() == 3]

WorldBank_Health_Spend = WorldBank_Health_Spend.melt(
    id_vars=['Country Name', 'Country Code'],
    value_vars=available_years_h,
    var_name='Year',
    value_name='Health_Spend_PCT_GDP'
)

WorldBank_Health_Spend['Year'] = WorldBank_Health_Spend['Year'].astype(int)
WorldBank_Health_Spend = WorldBank_Health_Spend.dropna(subset=['Health_Spend_PCT_GDP'])

print(WorldBank_Health_Spend.shape)
print(WorldBank_Health_Spend.head())
USAID_Shipments.to_excel('/Users/harshadaterwadkar/Desktop/Project/HIV_SupplyChain_Project/cleaned/USAID_Shipments_cleaned.xlsx', index=False)
USAID_Estimates_pivot.to_excel('/Users/harshadaterwadkar/Desktop/Project/HIV_SupplyChain_Project/cleaned/USAID_Estimates_cleaned.xlsx', index=False)
WorldBank_GDP.to_excel('/Users/harshadaterwadkar/Desktop/Project/HIV_SupplyChain_Project/cleaned/WorldBank_GDP_cleaned.xlsx', index=False)
WorldBank_Health_Spend.to_excel('/Users/harshadaterwadkar/Desktop/Project/HIV_SupplyChain_Project/cleaned/WorldBank_Health_Spend_cleaned.xlsx', index=False)

print("All files saved to cleaned folder")

print("=" * 50)
print("DATA QUALITY REPORT")
print("=" * 50)

print(f"\nUSAID Shipments:")
print(f"  Total shipments:        {len(USAID_Shipments):,}")
print(f"  Countries covered:      {USAID_Shipments['Country'].nunique()}")
print(f"  Missing freight cost:   {USAID_Shipments['Freight Cost (USD)'].isna().sum()}")
print(f"  Late shipments:         {(USAID_Shipments['Delivery Delay (Days)'] > 0).sum():,}")
print(f"  On time shipments:      {(USAID_Shipments['Delivery Delay (Days)'] <= 0).sum():,}")

print(f"\nUSAID Estimates:")
print(f"  Rows:                   {len(USAID_Estimates_pivot):,}")
print(f"  Countries:              {USAID_Estimates_pivot['Country'].nunique()}")
print(f"  Years:                  {sorted(USAID_Estimates_pivot['Year'].unique())}")
print(f"  Missing PLHIV:          {USAID_Estimates_pivot['PLHIV'].isna().sum()}")
print(f"  Missing ART Coverage:   {USAID_Estimates_pivot['ART_Coverage'].isna().sum()}")

print(f"\nWorld Bank:")
print(f"  GDP countries:          {WorldBank_GDP['Country Name'].nunique()}")
print(f"  Health spend countries: {WorldBank_Health_Spend['Country Name'].nunique()}")

print("\nCleaning complete. Ready for analysis and Power BI.")
