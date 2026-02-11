import pandas as pd
import ast
from collections import Counter

# Load the CSV files
tirupathi_df = pd.read_csv('tirupathi_rural_data.csv')
ramachandrapuram_df = pd.read_csv('ramachandrapuram_data.csv')

# Combine both dataframes
combined_df = pd.concat([tirupathi_df, ramachandrapuram_df], ignore_index=True)

def extract_image_types(image_url_str):
    """Extract image type keys from the imageUrls field"""
    try:
        if pd.isna(image_url_str):
            return []

        # Convert string representation of dict to actual dict
        image_dict = ast.literal_eval(str(image_url_str))

        if isinstance(image_dict, dict):
            return list(image_dict.keys())
        else:
            return []
    except:
        return []

print("=" * 80)
print("IMAGE TYPES ANALYSIS IN imageUrls FIELD")
print("=" * 80)

# ========== OVERALL ANALYSIS ==========
print("\n" + "=" * 80)
print("1. OVERALL IMAGE TYPES (COMBINED DATASETS)")
print("=" * 80)

# Extract all image types
all_image_types = []
for idx, row in combined_df.iterrows():
    types = extract_image_types(row['imageUrls'])
    all_image_types.extend(types)

# Count occurrences
image_type_counts = Counter(all_image_types)

print(f"\nTotal records analyzed: {len(combined_df)}")
print(f"\nUnique image types found: {len(image_type_counts)}")
print(f"\nImage Type Distribution:")
for i, (img_type, count) in enumerate(image_type_counts.most_common(), 1):
    percentage = (count / len(combined_df)) * 100
    print(f"  {i}. {img_type}: {count} occurrences ({percentage:.2f}%)")

# ========== COMBINATION PATTERNS ==========
print("\n" + "=" * 80)
print("2. IMAGE TYPE COMBINATION PATTERNS")
print("=" * 80)

# Extract combinations
image_combinations = []
for idx, row in combined_df.iterrows():
    types = extract_image_types(row['imageUrls'])
    if types:
        # Sort to normalize combinations
        combination = tuple(sorted(types))
        image_combinations.append(combination)
    else:
        image_combinations.append(('EMPTY',))

combination_counts = Counter(image_combinations)

print(f"\nTotal unique combinations: {len(combination_counts)}")
print(f"\nTop 20 Image Type Combinations:")
for i, (combo, count) in enumerate(combination_counts.most_common(20), 1):
    percentage = (count / len(combined_df)) * 100
    combo_str = ", ".join(combo)
    print(f"  {i}. [{combo_str}]: {count} records ({percentage:.2f}%)")

# ========== RAMACHANDRAPURAM ANALYSIS ==========
print("\n" + "=" * 80)
print("3. RAMACHANDRAPURAM DATASET - IMAGE TYPES")
print("=" * 80)

rama_image_types = []
for idx, row in ramachandrapuram_df.iterrows():
    types = extract_image_types(row['imageUrls'])
    rama_image_types.extend(types)

rama_image_type_counts = Counter(rama_image_types)

print(f"\nTotal records: {len(ramachandrapuram_df)}")
print(f"Unique image types: {len(rama_image_type_counts)}")
print(f"\nImage Type Distribution:")
for i, (img_type, count) in enumerate(rama_image_type_counts.most_common(), 1):
    percentage = (count / len(ramachandrapuram_df)) * 100
    print(f"  {i}. {img_type}: {count} occurrences ({percentage:.2f}%)")

# Combinations
rama_combinations = []
for idx, row in ramachandrapuram_df.iterrows():
    types = extract_image_types(row['imageUrls'])
    if types:
        combination = tuple(sorted(types))
        rama_combinations.append(combination)
    else:
        rama_combinations.append(('EMPTY',))

rama_combo_counts = Counter(rama_combinations)

print(f"\nTop 10 Image Type Combinations:")
for i, (combo, count) in enumerate(rama_combo_counts.most_common(10), 1):
    percentage = (count / len(ramachandrapuram_df)) * 100
    combo_str = ", ".join(combo)
    print(f"  {i}. [{combo_str}]: {count} records ({percentage:.2f}%)")

# ========== TIRUPATHI RURAL ANALYSIS ==========
print("\n" + "=" * 80)
print("4. TIRUPATHI RURAL DATASET - IMAGE TYPES")
print("=" * 80)

tirupathi_image_types = []
for idx, row in tirupathi_df.iterrows():
    types = extract_image_types(row['imageUrls'])
    tirupathi_image_types.extend(types)

tirupathi_image_type_counts = Counter(tirupathi_image_types)

print(f"\nTotal records: {len(tirupathi_df)}")
print(f"Unique image types: {len(tirupathi_image_type_counts)}")
print(f"\nImage Type Distribution:")
for i, (img_type, count) in enumerate(tirupathi_image_type_counts.most_common(), 1):
    percentage = (count / len(tirupathi_df)) * 100
    print(f"  {i}. {img_type}: {count} occurrences ({percentage:.2f}%)")

# Combinations
tirupathi_combinations = []
for idx, row in tirupathi_df.iterrows():
    types = extract_image_types(row['imageUrls'])
    if types:
        combination = tuple(sorted(types))
        tirupathi_combinations.append(combination)
    else:
        tirupathi_combinations.append(('EMPTY',))

tirupathi_combo_counts = Counter(tirupathi_combinations)

print(f"\nTop 10 Image Type Combinations:")
for i, (combo, count) in enumerate(tirupathi_combo_counts.most_common(10), 1):
    percentage = (count / len(tirupathi_df)) * 100
    combo_str = ", ".join(combo)
    print(f"  {i}. [{combo_str}]: {count} records ({percentage:.2f}%)")

# ========== DETAILED STATISTICS ==========
print("\n" + "=" * 80)
print("5. DETAILED STATISTICS")
print("=" * 80)

# Count records by number of image types
combined_df['image_types'] = combined_df['imageUrls'].apply(extract_image_types)
combined_df['num_images'] = combined_df['image_types'].apply(len)

print(f"\nRecords by number of image types:")
num_images_dist = combined_df['num_images'].value_counts().sort_index()
for num, count in num_images_dist.items():
    percentage = (count / len(combined_df)) * 100
    print(f"  {num} image types: {count} records ({percentage:.2f}%)")

print(f"\nAverage number of image types per record: {combined_df['num_images'].mean():.2f}")
print(f"Maximum number of image types: {combined_df['num_images'].max()}")
print(f"Minimum number of image types: {combined_df['num_images'].min()}")

# Records with missing images
records_without_images = len(combined_df[combined_df['num_images'] == 0])
print(f"\nRecords without any images: {records_without_images} ({(records_without_images/len(combined_df)*100):.2f}%)")

# ========== COMPLETE LIST OF IMAGE TYPES ==========
print("\n" + "=" * 80)
print("6. COMPLETE LIST OF ALL IMAGE TYPE VARIABLES")
print("=" * 80)

all_unique_types = sorted(set(all_image_types))
print(f"\nTotal unique image type variables: {len(all_unique_types)}")
print(f"\nAll image type variables found:")
for i, img_type in enumerate(all_unique_types, 1):
    count = image_type_counts[img_type]
    percentage = (count / len(combined_df)) * 100
    print(f"  {i}. '{img_type}' - {count} occurrences ({percentage:.2f}%)")

# ========== EXAMPLES ==========
print("\n" + "=" * 80)
print("7. SAMPLE RECORDS FOR EACH IMAGE TYPE COMBINATION")
print("=" * 80)

print("\nShowing examples of different image type combinations:")
shown_combos = set()
count = 0
for idx, row in combined_df.head(100).iterrows():
    types = extract_image_types(row['imageUrls'])
    if types:
        combo = tuple(sorted(types))
        if combo not in shown_combos and count < 10:
            shown_combos.add(combo)
            count += 1
            print(f"\nExample {count}: {row['godhaar']}")
            print(f"  Image types: {', '.join(combo)}")
            print(f"  Animal: {row['animalType']}, Breed: {row['breed']}")

# ========== SUMMARY ==========
print("\n" + "=" * 80)
print("8. SUMMARY")
print("=" * 80)

print(f"\nTotal Records Analyzed: {len(combined_df)}")
print(f"  - Ramachandrapuram: {len(ramachandrapuram_df)}")
print(f"  - Tirupathi Rural: {len(tirupathi_df)}")

print(f"\nUnique Image Types: {len(all_unique_types)}")
print(f"Most Common Image Type: '{image_type_counts.most_common(1)[0][0]}' ({image_type_counts.most_common(1)[0][1]} occurrences)")

print(f"\nTotal Image Type Combinations: {len(combination_counts)}")
print(f"Most Common Combination: {', '.join(combination_counts.most_common(1)[0][0])} ({combination_counts.most_common(1)[0][1]} records)")

print("\n" + "=" * 80)
print("ANALYSIS COMPLETE")
print("=" * 80)
