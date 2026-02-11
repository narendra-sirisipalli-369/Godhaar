import pandas as pd

# Read the CSV file
csv_path = "temm 2/cattle_export.csv"

# First, read top 10 rows to understand the data
print("=" * 80)
print("TOP 10 ROWS OF DATA")
print("=" * 80)
df_sample = pd.read_csv(csv_path, nrows=10)
print(f"\nShape: {df_sample.shape}")
print(f"\nColumns: {df_sample.columns.tolist()}")
print("\nFirst 10 rows:")
print(df_sample.to_string())

print("\n" + "=" * 80)
print("FILTERING DATA")
print("=" * 80)

# Read the full CSV file
df = pd.read_csv(csv_path)

# Define the features to keep (using actual column names from CSV)
features_to_keep = [
    'godhaar', 'state', 'breed', 'imageUrls', 'animalType',
    'g', 'coordinates', 'district', 'village'
]

# Check which columns exist in the dataframe
available_features = []
for feature in features_to_keep:
    if feature in df.columns:
        available_features.append(feature)
    else:
        print(f"Warning: Column '{feature}' not found in CSV")

print(f"\nAvailable features to filter: {available_features}")

# Search in multiple location columns: village, district, mandal
location_columns = ['village', 'district', 'mandal']
existing_location_cols = [col for col in location_columns if col in df.columns]

print(f"\nSearching in columns: {existing_location_cols}")

# Filter for Ramachandrapuram (search across all location columns)
ramachandrapuram_mask = pd.Series([False] * len(df))
for col in existing_location_cols:
    ramachandrapuram_mask |= df[col].astype(str).str.lower().str.contains('ramachandrapuram', na=False, case=False)

# Filter for Tirupathi Rural (search across all location columns)
tirupathi_rural_mask = pd.Series([False] * len(df))
for col in existing_location_cols:
    col_lower = df[col].astype(str).str.lower()
    tirupathi_rural_mask |= (col_lower.str.contains('tirupati', na=False, case=False) &
                             col_lower.str.contains('rural', na=False, case=False))

df_ramachandrapuram = df[ramachandrapuram_mask]
df_tirupathi_rural = df[tirupathi_rural_mask]

# Keep only the specified features
df_ramachandrapuram_filtered = df_ramachandrapuram[available_features] if available_features else df_ramachandrapuram
df_tirupathi_rural_filtered = df_tirupathi_rural[available_features] if available_features else df_tirupathi_rural

# Save to separate CSV files
df_ramachandrapuram_filtered.to_csv('ramachandrapuram_data.csv', index=False)
df_tirupathi_rural_filtered.to_csv('tirupathi_rural_data.csv', index=False)

print(f"\nRamachandrapuram records: {len(df_ramachandrapuram_filtered)}")
print(f"Tirupathi Rural records: {len(df_tirupathi_rural_filtered)}")

if len(df_ramachandrapuram_filtered) > 0:
    print("\nSample Ramachandrapuram record:")
    print(df_ramachandrapuram_filtered.head(1).to_string())

if len(df_tirupathi_rural_filtered) > 0:
    print("\nSample Tirupathi Rural record:")
    print(df_tirupathi_rural_filtered.head(1).to_string())

print("\n✓ Filtered data saved to:")
print("  - ramachandrapuram_data.csv")
print("  - tirupathi_rural_data.csv")
