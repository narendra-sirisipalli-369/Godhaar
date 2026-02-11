import pandas as pd
import numpy as np
from collections import Counter

# Load the CSV files
tirupathi_df = pd.read_csv('tirupathi_rural_data.csv')
ramachandrapuram_df = pd.read_csv('ramachandrapuram_data.csv')

# Clean breed data - normalize variations
def normalize_breed(breed):
    if pd.isna(breed) or breed == '':
        return 'Unknown'
    breed = str(breed).lower().strip()
    breed = breed.replace('-', '_')
    return breed

def categorize_breed(breed):
    """Categorize breeds into main groups"""
    breed = str(breed).lower()

    if 'jersey' in breed:
        return 'Jersey Cross'
    elif 'holstein' in breed or 'friesian' in breed:
        return 'Holstein Friesian Cross'
    elif 'murrah' in breed:
        return 'Murrah (Buffalo)'
    elif 'gir' in breed:
        return 'Gir'
    elif 'ongole' in breed:
        return 'Ongole'
    elif 'desi' in breed or 'deoni' in breed:
        return 'Desi/Indigenous'
    elif 'punganur' in breed:
        return 'Punganur'
    elif 'sindhi' in breed:
        return 'Red Sindhi'
    elif 'nd' == breed or 'unknown' in breed:
        return 'Unknown/Not Determined'
    else:
        return 'Other'

def analyze_dataset(df, dataset_name):
    """Perform complete analysis on a dataset"""

    print("\n" + "=" * 80)
    print(f"CLUSTER ANALYSIS: {dataset_name}")
    print("=" * 80)

    # Basic statistics
    print(f"\nTotal Records: {len(df)}")

    # Apply normalization
    df['breed_normalized'] = df['breed'].apply(normalize_breed)
    df['breed_category'] = df['breed_normalized'].apply(categorize_breed)

    # ========== ANIMAL TYPE ANALYSIS ==========
    print("\n" + "-" * 80)
    print("1. ANIMAL TYPE CLUSTERS")
    print("-" * 80)

    animal_type_counts = df['animalType'].value_counts()
    print("\nAnimal Type Distribution:")
    for animal, count in animal_type_counts.items():
        percentage = (count / len(df)) * 100
        print(f"  {animal}: {count} ({percentage:.2f}%)")

    print(f"\nTotal animal types: {df['animalType'].nunique()}")

    # ========== BREED ANALYSIS ==========
    print("\n" + "-" * 80)
    print("2. BREED CLUSTERS (RAW DATA)")
    print("-" * 80)

    breed_counts = df['breed_normalized'].value_counts()
    print(f"\nTotal unique breeds: {len(breed_counts)}")
    print(f"\nAll breeds with counts:")
    for i, (breed, count) in enumerate(breed_counts.items(), 1):
        percentage = (count / len(df)) * 100
        print(f"  {i}. {breed}: {count} ({percentage:.2f}%)")

    # ========== BREED CATEGORIES ==========
    print("\n" + "-" * 80)
    print("3. BREED CATEGORIES (GROUPED)")
    print("-" * 80)

    category_counts = df['breed_category'].value_counts()
    print(f"\nTotal breed categories: {len(category_counts)}")
    print(f"\nBreed Categories Distribution:")
    for i, (category, count) in enumerate(category_counts.items(), 1):
        percentage = (count / len(df)) * 100
        print(f"  {i}. {category}: {count} ({percentage:.2f}%)")

    # ========== COW BREEDS ==========
    print("\n" + "-" * 80)
    print("4. COW BREED CLUSTERS")
    print("-" * 80)

    cow_df = df[df['animalType'] == 'cow']
    if len(cow_df) > 0:
        print(f"\nTotal cows: {len(cow_df)}")

        cow_breeds = cow_df['breed_normalized'].value_counts()
        print(f"Unique cow breeds: {len(cow_breeds)}")
        print(f"\nCow breeds distribution:")
        for i, (breed, count) in enumerate(cow_breeds.items(), 1):
            percentage = (count / len(cow_df)) * 100
            print(f"  {i}. {breed}: {count} ({percentage:.2f}%)")

        print(f"\nCow breed categories:")
        cow_categories = cow_df['breed_category'].value_counts()
        for i, (category, count) in enumerate(cow_categories.items(), 1):
            percentage = (count / len(cow_df)) * 100
            print(f"  {i}. {category}: {count} ({percentage:.2f}%)")
    else:
        print("\nNo cows found in this dataset")

    # ========== BUFFALO BREEDS ==========
    print("\n" + "-" * 80)
    print("5. BUFFALO BREED CLUSTERS")
    print("-" * 80)

    buffalo_df = df[df['animalType'] == 'buffalo']
    if len(buffalo_df) > 0:
        print(f"\nTotal buffaloes: {len(buffalo_df)}")

        buffalo_breeds = buffalo_df['breed_normalized'].value_counts()
        print(f"Unique buffalo breeds: {len(buffalo_breeds)}")
        print(f"\nBuffalo breeds distribution:")
        for i, (breed, count) in enumerate(buffalo_breeds.items(), 1):
            percentage = (count / len(buffalo_df)) * 100
            print(f"  {i}. {breed}: {count} ({percentage:.2f}%)")

        print(f"\nBuffalo breed categories:")
        buffalo_categories = buffalo_df['breed_category'].value_counts()
        for i, (category, count) in enumerate(buffalo_categories.items(), 1):
            percentage = (count / len(buffalo_df)) * 100
            print(f"  {i}. {category}: {count} ({percentage:.2f}%)")
    else:
        print("\nNo buffaloes found in this dataset")

    # ========== CROSS TABULATION ==========
    print("\n" + "-" * 80)
    print("6. CROSS-TABULATION: BREED CATEGORY vs ANIMAL TYPE")
    print("-" * 80)

    cross_tab = pd.crosstab(df['breed_category'], df['animalType'])
    print("\n", cross_tab.to_string())

    # ========== VILLAGE DISTRIBUTION ==========
    print("\n" + "-" * 80)
    print("7. VILLAGE-WISE DISTRIBUTION")
    print("-" * 80)

    village_counts = df['village'].value_counts()
    print(f"\nTotal villages: {len(village_counts)}")
    print(f"\nTop 10 villages by animal count:")
    for i, (village, count) in enumerate(village_counts.head(10).items(), 1):
        percentage = (count / len(df)) * 100
        print(f"  {i}. {village}: {count} ({percentage:.2f}%)")

    # ========== SUMMARY STATISTICS ==========
    print("\n" + "-" * 80)
    print("8. SUMMARY STATISTICS")
    print("-" * 80)

    print(f"\nTotal Records: {len(df)}")
    print(f"Animal Types: {df['animalType'].nunique()}")
    print(f"Unique Breeds (raw): {df['breed'].nunique()}")
    print(f"Unique Breeds (normalized): {df['breed_normalized'].nunique()}")
    print(f"Breed Categories: {df['breed_category'].nunique()}")
    print(f"Villages: {df['village'].nunique()}")

    print(f"\nMost common animal type: {animal_type_counts.index[0]} ({animal_type_counts.iloc[0]} animals)")
    print(f"Most common breed: {breed_counts.index[0]} ({breed_counts.iloc[0]} animals)")
    print(f"Most common breed category: {category_counts.index[0]} ({category_counts.iloc[0]} animals)")
    print(f"Village with most animals: {village_counts.index[0]} ({village_counts.iloc[0]} animals)")

    print("\n" + "=" * 80)
    print(f"END OF {dataset_name} ANALYSIS")
    print("=" * 80)

    return df

# Perform analysis for each dataset
print("\n\n")
print("*" * 80)
print("INDIVIDUAL DATASET ANALYTICS")
print("*" * 80)

# Analyze Ramachandrapuram
ramachandrapuram_analyzed = analyze_dataset(ramachandrapuram_df.copy(), "RAMACHANDRAPURAM DATASET")

print("\n\n")

# Analyze Tirupathi Rural
tirupathi_analyzed = analyze_dataset(tirupathi_df.copy(), "TIRUPATHI RURAL DATASET")

print("\n\n")
print("*" * 80)
print("COMPARATIVE SUMMARY")
print("*" * 80)

print(f"\nRamachandrapuram Total: {len(ramachandrapuram_df)}")
print(f"Tirupathi Rural Total: {len(tirupathi_df)}")
print(f"Combined Total: {len(ramachandrapuram_df) + len(tirupathi_df)}")

print("\n" + "=" * 80)
print("ANALYSIS COMPLETE")
print("=" * 80)
