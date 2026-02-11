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

# Create main folders - facePic and muzzle in SAME folder
base_dir = Path('downloaded_images')
rama_dir = base_dir / 'ramachandrapuram'
tirupathi_dir = base_dir / 'tirupathi_rural'

# Create directories
rama_dir.mkdir(parents=True, exist_ok=True)
tirupathi_dir.mkdir(parents=True, exist_ok=True)

print("=" * 80)
print("IMAGE DOWNLOAD SCRIPT - ALL IMAGES IN SINGLE FOLDER")
print("=" * 80)

def extract_image_urls(image_url_str):
    """Extract image URLs from the imageUrls field"""
    try:
        if pd.isna(image_url_str):
            return {}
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
                time.sleep(2)
            else:
                return False
    return False

def get_file_extension(url):
    """Extract file extension from URL"""
    parsed = urlparse(url)
    path = parsed.path
    if '.' in path:
        ext = path.split('.')[-1].split('?')[0]
        if ext.lower() in ['jpg', 'jpeg', 'png', 'gif', 'bmp', 'webp']:
            return f'.{ext.lower()}'
    return '.jpg'

def process_dataset(df, dataset_name, output_dir):
    """Process a dataset and download images"""
    print(f"\n{'=' * 80}")
    print(f"PROCESSING: {dataset_name}")
    print(f"{'=' * 80}")

    # Sort by godhaar ID
    df = df.sort_values('godhaar').reset_index(drop=True)

    metadata_records = []
    total_records = len(df)
    facepic_downloaded = 0
    muzzle_downloaded = 0
    facepic_failed = 0
    muzzle_failed = 0
    no_images = 0

    print(f"\nTotal records to process: {total_records}")
    print(f"Images will be saved to: {output_dir}")
    print(f"Starting download...\n")

    for idx, row in df.iterrows():
        godhaar_id = row['godhaar']

        # Progress indicator
        if (idx + 1) % 100 == 0:
            print(f"Progress: {idx + 1}/{total_records} records processed...")

        image_urls = extract_image_urls(row['imageUrls'])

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

        if not image_urls:
            no_images += 1
            metadata['facePic_filename'] = 'NOT_AVAILABLE'
            metadata['facePic_url'] = 'NOT_AVAILABLE'
            metadata['muzzle_filename'] = 'NOT_AVAILABLE'
            metadata['muzzle_url'] = 'NOT_AVAILABLE'
            metadata_records.append(metadata)
            continue

        # Download facePic (save in main folder)
        if 'facePic' in image_urls:
            facepic_url = image_urls['facePic']
            ext = get_file_extension(facepic_url)
            facepic_filename = f"{godhaar_id}_facePic{ext}"
            facepic_path = output_dir / facepic_filename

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

        # Download muzzle (save in main folder)
        if 'muzzle' in image_urls:
            muzzle_url = image_urls['muzzle']
            ext = get_file_extension(muzzle_url)
            muzzle_filename = f"{godhaar_id}_muzzle{ext}"
            muzzle_path = output_dir / muzzle_filename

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

    # Create DataFrame and sort by godhaar
    metadata_df = pd.DataFrame(metadata_records)
    metadata_df = metadata_df.sort_values('godhaar').reset_index(drop=True)

    # Save metadata to CSV
    metadata_csv_path = output_dir / f'{dataset_name}_image_metadata.csv'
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
    print(f"\nTotal images downloaded: {facepic_downloaded + muzzle_downloaded}")
    print(f"\nMetadata saved to: {metadata_csv_path}")
    print(f"All images saved to: {output_dir}")

    return {
        'total': total_records,
        'facepic_downloaded': facepic_downloaded,
        'facepic_failed': facepic_failed,
        'muzzle_downloaded': muzzle_downloaded,
        'muzzle_failed': muzzle_failed,
        'no_images': no_images
    }

# Display folder structure
print("\nFolder structure:")
print(f"  {base_dir}/")
print(f"    ├── ramachandrapuram/")
print(f"    │   ├── *_facePic.jpg")
print(f"    │   ├── *_muzzle.jpg")
print(f"    │   └── ramachandrapuram_image_metadata.csv (ordered by godhaar)")
print(f"    └── tirupathi_rural/")
print(f"        ├── *_facePic.jpg")
print(f"        ├── *_muzzle.jpg")
print(f"        └── tirupathi_rural_image_metadata.csv (ordered by godhaar)")

# Process both datasets
rama_stats = process_dataset(ramachandrapuram_df, 'ramachandrapuram', rama_dir)
tirupathi_stats = process_dataset(tirupathi_df, 'tirupathi_rural', tirupathi_dir)

# Overall summary
print(f"\n{'=' * 80}")
print("OVERALL SUMMARY")
print(f"{'=' * 80}")

print(f"\nRamachandrapuram Dataset:")
print(f"  Total records: {rama_stats['total']}")
print(f"  FacePic downloaded: {rama_stats['facepic_downloaded']}")
print(f"  Muzzle downloaded: {rama_stats['muzzle_downloaded']}")
print(f"  Total images: {rama_stats['facepic_downloaded'] + rama_stats['muzzle_downloaded']}")

print(f"\nTirupathi Rural Dataset:")
print(f"  Total records: {tirupathi_stats['total']}")
print(f"  FacePic downloaded: {tirupathi_stats['facepic_downloaded']}")
print(f"  Muzzle downloaded: {tirupathi_stats['muzzle_downloaded']}")
print(f"  Total images: {tirupathi_stats['facepic_downloaded'] + tirupathi_stats['muzzle_downloaded']}")

total_images = (rama_stats['facepic_downloaded'] + rama_stats['muzzle_downloaded'] +
                tirupathi_stats['facepic_downloaded'] + tirupathi_stats['muzzle_downloaded'])

print(f"\nGrand Total Images Downloaded: {total_images}")

print(f"\n{'=' * 80}")
print("DOWNLOAD COMPLETE!")
print(f"{'=' * 80}")
print(f"\nAll images saved to: {base_dir.absolute()}")
print(f"\nCSV files are ordered by godhaar ID and contain:")
print(f"  - godhaar (ID)")
print(f"  - state")
print(f"  - breed")
print(f"  - animalType")
print(f"  - g")
print(f"  - coordinates")
print(f"  - district")
print(f"  - village")
print(f"  - facePic_filename (image name)")
print(f"  - facePic_url")
print(f"  - muzzle_filename (image name)")
print(f"  - muzzle_url")
