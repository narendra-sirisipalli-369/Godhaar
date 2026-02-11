import pandas as pd
import ast
import requests
import os
from pathlib import Path
import time
from urllib.parse import urlparse

# Load the CSV files
tirupathi_df = pd.read_csv('tirupathi_rural_data.csv')
ramachandrapuram_df = pd.read_csv('ramachandrapuram_data.csv')

# Create main folders
base_dir = Path('downloaded_images')
rama_dir = base_dir / 'ramachandrapuram'
tirupathi_dir = base_dir / 'tirupathi_rural'

# Create subfolders for image types
rama_facepic_dir = rama_dir / 'facePic'
rama_muzzle_dir = rama_dir / 'muzzle'
tirupathi_facepic_dir = tirupathi_dir / 'facePic'
tirupathi_muzzle_dir = tirupathi_dir / 'muzzle'

# Create all directories
for directory in [rama_facepic_dir, rama_muzzle_dir, tirupathi_facepic_dir, tirupathi_muzzle_dir]:
    directory.mkdir(parents=True, exist_ok=True)

print("=" * 80)
print("IMAGE DOWNLOAD AND MAPPING SCRIPT")
print("=" * 80)

def extract_image_urls(image_url_str):
    """Extract image URLs from the imageUrls field"""
    try:
        if pd.isna(image_url_str):
            return {}

        # Convert string representation of dict to actual dict
        image_dict = ast.literal_eval(str(image_url_str))

        if isinstance(image_dict, dict):
            return image_dict
        else:
            return {}
    except:
        return {}

def download_image(url, save_path, max_retries=3):
    """Download image from URL and save to path"""
    for attempt in range(max_retries):
        try:
            response = requests.get(url, timeout=30)
            response.raise_for_status()

            with open(save_path, 'wb') as f:
                f.write(response.content)
            return True
        except Exception as e:
            if attempt < max_retries - 1:
                time.sleep(2)  # Wait before retry
            else:
                print(f"    Failed to download after {max_retries} attempts: {str(e)[:50]}")
                return False
    return False

def get_file_extension(url):
    """Extract file extension from URL"""
    parsed = urlparse(url)
    path = parsed.path
    if '.' in path:
        ext = path.split('.')[-1].split('?')[0]
        # Common image extensions
        if ext.lower() in ['jpg', 'jpeg', 'png', 'gif', 'bmp', 'webp']:
            return f'.{ext.lower()}'
    return '.jpg'  # Default extension

def process_dataset(df, dataset_name, facepic_dir, muzzle_dir):
    """Process a dataset and download images"""

    print(f"\n{'=' * 80}")
    print(f"PROCESSING: {dataset_name}")
    print(f"{'=' * 80}")

    # Create metadata list
    metadata_records = []

    # Statistics
    total_records = len(df)
    facepic_downloaded = 0
    muzzle_downloaded = 0
    facepic_failed = 0
    muzzle_failed = 0
    no_images = 0

    print(f"\nTotal records to process: {total_records}")
    print(f"Starting download...\n")

    for idx, row in df.iterrows():
        godhaar_id = row['godhaar']

        # Progress indicator
        if (idx + 1) % 100 == 0:
            print(f"Progress: {idx + 1}/{total_records} records processed...")

        # Extract image URLs
        image_urls = extract_image_urls(row['imageUrls'])

        if not image_urls:
            no_images += 1
            continue

        # Prepare metadata
        metadata = {
            'godhaar': godhaar_id,
            'state': row['state'],
            'breed': row['breed'],
            'animalType': row['animalType'],
            'g': row['g'],
            'coordinates': row['coordinates'],
            'district': row['district'],
            'village': row['village']
        }

        # Download facePic
        if 'facePic' in image_urls:
            facepic_url = image_urls['facePic']
            ext = get_file_extension(facepic_url)
            facepic_filename = f"{godhaar_id}_facePic{ext}"
            facepic_path = facepic_dir / facepic_filename

            if download_image(facepic_url, facepic_path):
                facepic_downloaded += 1
                metadata['facePic_filename'] = facepic_filename
                metadata['facePic_url'] = facepic_url
            else:
                facepic_failed += 1
                metadata['facePic_filename'] = 'DOWNLOAD_FAILED'
                metadata['facePic_url'] = facepic_url
        else:
            metadata['facePic_filename'] = 'NOT_AVAILABLE'
            metadata['facePic_url'] = 'NOT_AVAILABLE'

        # Download muzzle
        if 'muzzle' in image_urls:
            muzzle_url = image_urls['muzzle']
            ext = get_file_extension(muzzle_url)
            muzzle_filename = f"{godhaar_id}_muzzle{ext}"
            muzzle_path = muzzle_dir / muzzle_filename

            if download_image(muzzle_url, muzzle_path):
                muzzle_downloaded += 1
                metadata['muzzle_filename'] = muzzle_filename
                metadata['muzzle_url'] = muzzle_url
            else:
                muzzle_failed += 1
                metadata['muzzle_filename'] = 'DOWNLOAD_FAILED'
                metadata['muzzle_url'] = muzzle_url
        else:
            metadata['muzzle_filename'] = 'NOT_AVAILABLE'
            metadata['muzzle_url'] = 'NOT_AVAILABLE'

        metadata_records.append(metadata)

    # Save metadata to CSV
    metadata_df = pd.DataFrame(metadata_records)
    metadata_csv_path = facepic_dir.parent / f'{dataset_name}_image_metadata.csv'
    metadata_df.to_csv(metadata_csv_path, index=False)

    # Print statistics
    print(f"\n{'-' * 80}")
    print(f"DOWNLOAD STATISTICS FOR {dataset_name}")
    print(f"{'-' * 80}")
    print(f"Total records processed: {total_records}")
    print(f"Records without images: {no_images}")
    print(f"\nFacePic Images:")
    print(f"  Successfully downloaded: {facepic_downloaded}")
    print(f"  Failed downloads: {facepic_failed}")
    print(f"  Not available: {total_records - facepic_downloaded - facepic_failed}")
    print(f"\nMuzzle Images:")
    print(f"  Successfully downloaded: {muzzle_downloaded}")
    print(f"  Failed downloads: {muzzle_failed}")
    print(f"  Not available: {total_records - muzzle_downloaded - muzzle_failed}")
    print(f"\nMetadata saved to: {metadata_csv_path}")
    print(f"Images saved to:")
    print(f"  FacePic: {facepic_dir}")
    print(f"  Muzzle: {muzzle_dir}")

    return {
        'total': total_records,
        'facepic_downloaded': facepic_downloaded,
        'facepic_failed': facepic_failed,
        'muzzle_downloaded': muzzle_downloaded,
        'muzzle_failed': muzzle_failed,
        'no_images': no_images
    }

# Process both datasets
print("\nCreated folder structure:")
print(f"  {rama_dir}")
print(f"    ├── facePic/")
print(f"    └── muzzle/")
print(f"  {tirupathi_dir}")
print(f"    ├── facePic/")
print(f"    └── muzzle/")

# Process Ramachandrapuram
rama_stats = process_dataset(
    ramachandrapuram_df,
    'ramachandrapuram',
    rama_facepic_dir,
    rama_muzzle_dir
)

# Process Tirupathi Rural
tirupathi_stats = process_dataset(
    tirupathi_df,
    'tirupathi_rural',
    tirupathi_facepic_dir,
    tirupathi_muzzle_dir
)

# Overall summary
print(f"\n{'=' * 80}")
print("OVERALL SUMMARY")
print(f"{'=' * 80}")

print(f"\nRamachandrapuram Dataset:")
print(f"  Total records: {rama_stats['total']}")
print(f"  FacePic downloaded: {rama_stats['facepic_downloaded']}")
print(f"  Muzzle downloaded: {rama_stats['muzzle_downloaded']}")
print(f"  Total images downloaded: {rama_stats['facepic_downloaded'] + rama_stats['muzzle_downloaded']}")

print(f"\nTirupathi Rural Dataset:")
print(f"  Total records: {tirupathi_stats['total']}")
print(f"  FacePic downloaded: {tirupathi_stats['facepic_downloaded']}")
print(f"  Muzzle downloaded: {tirupathi_stats['muzzle_downloaded']}")
print(f"  Total images downloaded: {tirupathi_stats['facepic_downloaded'] + tirupathi_stats['muzzle_downloaded']}")

total_images = (rama_stats['facepic_downloaded'] + rama_stats['muzzle_downloaded'] +
                tirupathi_stats['facepic_downloaded'] + tirupathi_stats['muzzle_downloaded'])

print(f"\nGrand Total Images Downloaded: {total_images}")

print(f"\n{'=' * 80}")
print("DOWNLOAD COMPLETE!")
print(f"{'=' * 80}")
print(f"\nAll images and metadata have been saved to: {base_dir.absolute()}")
print(f"\nMetadata CSV files contain mappings of images to all features:")
print(f"  - godhaar ID")
print(f"  - state")
print(f"  - breed")
print(f"  - animalType")
print(f"  - g")
print(f"  - coordinates")
print(f"  - district")
print(f"  - village")
print(f"  - image filenames and URLs")
