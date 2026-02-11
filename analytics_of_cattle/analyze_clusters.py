import pandas as pd
import numpy as np
from collections import Counter
import matplotlib.pyplot as plt
import seaborn as sns

# Load the CSV files
tirupathi_df = pd.read_csv('tirupathi_rural_data.csv')
ramachandrapuram_df = pd.read_csv('ramachandrapuram_data.csv')

# Combine both dataframes
combined_df = pd.concat([tirupathi_df, ramachandrapuram_df], ignore_index=True)

print("=" * 80)
print("CLUSTER ANALYSIS: BREED AND ANIMAL TYPE")
print("=" * 80)

# ========== ANIMAL TYPE ANALYSIS ==========
print("\n" + "=" * 80)
print("1. ANIMAL TYPE CLUSTERS")
print("=" * 80)

# Overall animal type distribution
print("\n--- Overall Animal Type Distribution ---")
animal_type_counts = combined_df['animalType'].value_counts()
print(animal_type_counts)
print(f"\nTotal animals: {len(combined_df)}")
print(f"Percentage distribution:")
for animal, count in animal_type_counts.items():
    percentage = (count / len(combined_df)) * 100
    print(f"  {animal}: {percentage:.2f}%")

# Animal type per dataset
print("\n--- Animal Type by Dataset ---")
print("\nTirupathi Rural:")
tirupathi_animal_counts = tirupathi_df['animalType'].value_counts()
print(tirupathi_animal_counts)

print("\nRamachandrapuram:")
ramachandrapuram_animal_counts = ramachandrapuram_df['animalType'].value_counts()
print(ramachandrapuram_animal_counts)

# ========== BREED ANALYSIS ==========
print("\n" + "=" * 80)
print("2. BREED CLUSTERS")
print("=" * 80)

# Clean breed data - normalize variations
def normalize_breed(breed):
    if pd.isna(breed) or breed == '':
        return 'Unknown'
    breed = str(breed).lower().strip()
    # Normalize common variations
    breed = breed.replace('-', '_')
    return breed

combined_df['breed_normalized'] = combined_df['breed'].apply(normalize_breed)

# Overall breed distribution
print("\n--- Overall Breed Distribution ---")
breed_counts = combined_df['breed_normalized'].value_counts()
print(breed_counts)

# Detailed breed statistics
print(f"\nTotal unique breeds: {len(breed_counts)}")
print(f"Most common breed: {breed_counts.index[0]} ({breed_counts.iloc[0]} animals)")

# Top 10 breeds
print("\n--- Top 10 Breeds ---")
for i, (breed, count) in enumerate(breed_counts.head(10).items(), 1):
    percentage = (count / len(combined_df)) * 100
    print(f"{i}. {breed}: {count} animals ({percentage:.2f}%)")

# ========== BREED BY ANIMAL TYPE ==========
print("\n" + "=" * 80)
print("3. BREED CLUSTERS BY ANIMAL TYPE")
print("=" * 80)

# Cow breeds
print("\n--- COW BREEDS ---")
cow_df = combined_df[combined_df['animalType'] == 'cow']
cow_breeds = cow_df['breed_normalized'].value_counts()
print(cow_breeds)
print(f"\nTotal cow breeds: {len(cow_breeds)}")
print(f"Total cows: {len(cow_df)}")

# Buffalo breeds
print("\n--- BUFFALO BREEDS ---")
buffalo_df = combined_df[combined_df['animalType'] == 'buffalo']
buffalo_breeds = buffalo_df['breed_normalized'].value_counts()
print(buffalo_breeds)
print(f"\nTotal buffalo breeds: {len(buffalo_breeds)}")
print(f"Total buffaloes: {len(buffalo_df)}")

# ========== BREED CATEGORIES ==========
print("\n" + "=" * 80)
print("4. BREED CATEGORIES (GROUPED)")
print("=" * 80)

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

combined_df['breed_category'] = combined_df['breed_normalized'].apply(categorize_breed)

print("\n--- Breed Categories Distribution ---")
category_counts = combined_df['breed_category'].value_counts()
for category, count in category_counts.items():
    percentage = (count / len(combined_df)) * 100
    print(f"{category}: {count} animals ({percentage:.2f}%)")

# ========== CROSS TABULATION ==========
print("\n" + "=" * 80)
print("5. CROSS-TABULATION: BREED CATEGORY vs ANIMAL TYPE")
print("=" * 80)

cross_tab = pd.crosstab(combined_df['breed_category'], combined_df['animalType'])
print("\n", cross_tab)

# ========== DATASET COMPARISON ==========
print("\n" + "=" * 80)
print("6. DATASET COMPARISON")
print("=" * 80)

print("\n--- Tirupathi Rural Dataset ---")
tirupathi_df['breed_normalized'] = tirupathi_df['breed'].apply(normalize_breed)
tirupathi_df['breed_category'] = tirupathi_df['breed_normalized'].apply(categorize_breed)
print("\nTop 5 breeds:")
print(tirupathi_df['breed_category'].value_counts().head())

print("\n--- Ramachandrapuram Dataset ---")
ramachandrapuram_df['breed_normalized'] = ramachandrapuram_df['breed'].apply(normalize_breed)
ramachandrapuram_df['breed_category'] = ramachandrapuram_df['breed_normalized'].apply(categorize_breed)
print("\nTop 5 breeds:")
print(ramachandrapuram_df['breed_category'].value_counts().head())

# ========== SUMMARY ==========
print("\n" + "=" * 80)
print("7. SUMMARY")
print("=" * 80)

print(f"\nTotal Records: {len(combined_df)}")
print(f"  - Tirupathi Rural: {len(tirupathi_df)}")
print(f"  - Ramachandrapuram: {len(ramachandrapuram_df)}")

print(f"\nAnimal Types: {combined_df['animalType'].nunique()}")
print(f"Unique Breeds (raw): {combined_df['breed'].nunique()}")
print(f"Unique Breeds (normalized): {combined_df['breed_normalized'].nunique()}")
print(f"Breed Categories: {combined_df['breed_category'].nunique()}")

print("\n" + "=" * 80)
print("ANALYSIS COMPLETE")
print("=" * 80)

# Create visualizations
print("\n\nGenerating visualizations...")

# Create figure with subplots
fig, axes = plt.subplots(2, 2, figsize=(16, 12))

# 1. Animal Type Distribution
ax1 = axes[0, 0]
animal_type_counts.plot(kind='bar', ax=ax1, color=['#2E86AB', '#A23B72'])
ax1.set_title('Animal Type Distribution', fontsize=14, fontweight='bold')
ax1.set_xlabel('Animal Type', fontsize=12)
ax1.set_ylabel('Count', fontsize=12)
ax1.tick_params(axis='x', rotation=0)
for i, v in enumerate(animal_type_counts):
    ax1.text(i, v + 5, str(v), ha='center', va='bottom', fontsize=10)

# 2. Top 10 Breed Categories
ax2 = axes[0, 1]
category_counts.plot(kind='barh', ax=ax2, color='#06A77D')
ax2.set_title('Breed Categories Distribution', fontsize=14, fontweight='bold')
ax2.set_xlabel('Count', fontsize=12)
ax2.set_ylabel('Breed Category', fontsize=12)

# 3. Breed by Animal Type
ax3 = axes[1, 0]
cross_tab.plot(kind='bar', stacked=True, ax=ax3, color=['#2E86AB', '#A23B72'])
ax3.set_title('Breed Categories by Animal Type', fontsize=14, fontweight='bold')
ax3.set_xlabel('Breed Category', fontsize=12)
ax3.set_ylabel('Count', fontsize=12)
ax3.tick_params(axis='x', rotation=45)
ax3.legend(title='Animal Type')

# 4. Dataset Comparison
ax4 = axes[1, 1]
dataset_comparison = pd.DataFrame({
    'Tirupathi Rural': tirupathi_df['breed_category'].value_counts(),
    'Ramachandrapuram': ramachandrapuram_df['breed_category'].value_counts()
}).fillna(0)
dataset_comparison.plot(kind='bar', ax=ax4, color=['#F18F01', '#C73E1D'])
ax4.set_title('Breed Categories by Dataset', fontsize=14, fontweight='bold')
ax4.set_xlabel('Breed Category', fontsize=12)
ax4.set_ylabel('Count', fontsize=12)
ax4.tick_params(axis='x', rotation=45)
ax4.legend(title='Dataset')

plt.tight_layout()
plt.savefig('breed_animal_type_analysis.png', dpi=300, bbox_inches='tight')
print("Visualization saved as 'breed_animal_type_analysis.png'")

print("\nDone!")
