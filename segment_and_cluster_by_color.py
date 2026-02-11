import os
import csv
import shutil
from pathlib import Path
from google import genai
from google.genai import types
from PIL import Image
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
import threading

# --- CONFIGURATION ---
PROJECT_ID = "godhaar-486520"
LOCATION = "global"
MODEL_ID = "gemini-3-pro-image-preview"

# Parallel processing configuration
# Vertex AI Gemini 3 Pro Image has strict rate limits on free/basic tiers
# We use 2 concurrent workers to avoid 429 errors while still getting parallel speedup
MAX_WORKERS = 2

# Initialize the Vertex AI Client
client = genai.Client(
    vertexai=True,
    project=PROJECT_ID,
    location=LOCATION
)

# Paths
BASE_PATH = "/Users/narendra369/Documents/GODHAAR/batasingaram/BATASINGARAM CATTLE YASHWANTH_full"
CSV_PATH = "/Users/narendra369/Documents/GODHAAR/batasingaram_cattle_tags.csv"
OUTPUT_BASE = "/Users/narendra369/Documents/GODHAAR/segmented_cattle_by_color"

def load_color_mapping():
    """Load the color mapping from CSV file."""
    color_map = {}
    with open(CSV_PATH, 'r') as f:
        reader = csv.DictReader(f)
        for row in reader:
            folder_name = row['folder_name']
            animal_type = row['animal_type']
            color = row['color']
            color_map[folder_name] = {
                'animal_type': animal_type,
                'color': color
            }
    return color_map

def create_color_folders(color_map):
    """Create output folder structure based on unique colors."""
    unique_colors = set(item['color'] for item in color_map.values())

    print("\n=== Creating folder structure ===")
    for color in unique_colors:
        color_folder = os.path.join(OUTPUT_BASE, color.replace(' ', '_'))
        os.makedirs(color_folder, exist_ok=True)
        print(f"Created folder: {color_folder}")

    return unique_colors

def segment_image(image_path, max_retries=3):
    """Segment a single image using Gemini model with retry logic."""
    for attempt in range(max_retries):
        try:
            input_image = Image.open(image_path)

            response = client.models.generate_content(
                model=MODEL_ID,
                contents=[
                    input_image,
                    """Remove the background and unwanted things from the image.
                    I need just the segmented cattle from the input image.
                    Don't add any fake data, just extract and segment the cattle cleanly."""
                ],
                config=types.GenerateContentConfig(
                    response_modalities=["IMAGE"],
                )
            )

            # Extract the segmented image
            for part in response.parts:
                if image_obj := part.as_image():
                    return image_obj

            return None

        except Exception as e:
            error_msg = str(e)
            if "429" in error_msg or "RESOURCE_EXHAUSTED" in error_msg:
                # Rate limit error - wait longer and retry
                wait_time = (2 ** attempt) * 10  # Exponential backoff: 10s, 20s, 40s
                print(f"⏳ Rate limit hit, waiting {wait_time}s (attempt {attempt + 1}/{max_retries})...", end=" ")
                time.sleep(wait_time)
                if attempt < max_retries - 1:
                    continue
            print(f"  ⚠️  Error: {e}")
            return None

    return None

def process_single_image(image_info):
    """Process a single image - designed for parallel execution."""
    image_path, output_path, color = image_info

    # Segment the image
    segmented_image = segment_image(image_path)

    if segmented_image:
        # Save the segmented image
        segmented_image.save(output_path)
        return {'success': True, 'image': image_path.name, 'color': color}
    else:
        return {'success': False, 'image': image_path.name, 'color': color}

def process_dataset(color_map, max_workers=10):
    """Process all images in the dataset and segment them by color using parallel processing."""

    print("\n=== Processing Dataset with Parallel Processing ===")
    print(f"Total folders to process: {len(color_map)}")
    print(f"Max concurrent workers: {max_workers}")
    print(f"Estimated rate: ~{max_workers * 20} images per minute (with rate limit handling)")

    stats = {
        'total_folders': len(color_map),
        'total_images': 0,
        'segmented_images': 0,
        'failed_images': 0,
        'by_color': {}
    }

    # Thread-safe lock for updating stats
    stats_lock = threading.Lock()

    # Build list of all images to process
    image_tasks = []

    for idx, (folder_name, info) in enumerate(color_map.items(), 1):
        folder_path = os.path.join(BASE_PATH, folder_name)
        color = info['color']
        animal_type = info['animal_type']

        if not os.path.exists(folder_path):
            print(f"[{idx}/{len(color_map)}] ⚠️  Folder not found: {folder_name}")
            continue

        # Get all images in the folder
        images = list(Path(folder_path).glob("*.jpg")) + list(Path(folder_path).glob("*.jpeg"))

        if not images:
            print(f"[{idx}/{len(color_map)}] ⚠️  No images in {folder_name}")
            continue

        print(f"[{idx}/{len(color_map)}] Queued {folder_name} ({animal_type}, {color}) - {len(images)} images")

        # Create subfolder in the color folder for this cattle
        color_folder_name = color.replace(' ', '_')
        output_folder = os.path.join(OUTPUT_BASE, color_folder_name, f"{folder_name}_{animal_type}")
        os.makedirs(output_folder, exist_ok=True)

        # Initialize color stats
        with stats_lock:
            if color not in stats['by_color']:
                stats['by_color'][color] = {'folders': 0, 'images': 0, 'segmented': 0}
            stats['by_color'][color]['folders'] += 1
            stats['total_images'] += len(images)
            stats['by_color'][color]['images'] += len(images)

        # Add all images to the task list
        for image_path in images:
            output_path = os.path.join(output_folder, f"seg_{image_path.name}")
            image_tasks.append((image_path, output_path, color))

    print(f"\n🚀 Starting parallel processing of {len(image_tasks)} images...")
    print("=" * 80)

    # Process images in parallel
    completed_count = 0
    with ThreadPoolExecutor(max_workers=max_workers) as executor:
        # Submit all tasks
        future_to_task = {executor.submit(process_single_image, task): task for task in image_tasks}

        # Process results as they complete
        for future in as_completed(future_to_task):
            result = future.result()
            completed_count += 1

            with stats_lock:
                if result['success']:
                    stats['segmented_images'] += 1
                    stats['by_color'][result['color']]['segmented'] += 1
                    status = "✅"
                else:
                    stats['failed_images'] += 1
                    status = "❌"

            # Progress update every 10 images
            if completed_count % 10 == 0 or completed_count == len(image_tasks):
                progress_pct = (completed_count / len(image_tasks)) * 100
                print(f"Progress: {completed_count}/{len(image_tasks)} ({progress_pct:.1f}%) | "
                      f"Success: {stats['segmented_images']} | Failed: {stats['failed_images']}")

    return stats

def print_summary(stats):
    """Print processing summary."""
    print("\n" + "=" * 80)
    print("SEGMENTATION COMPLETE - SUMMARY")
    print("=" * 80)

    print(f"\nTotal Folders Processed: {stats['total_folders']}")
    print(f"Total Images Found: {stats['total_images']}")
    print(f"Successfully Segmented: {stats['segmented_images']}")
    print(f"Failed: {stats['failed_images']}")

    if stats['total_images'] > 0:
        success_rate = (stats['segmented_images'] / stats['total_images']) * 100
        print(f"Success Rate: {success_rate:.2f}%")

    print("\n" + "=" * 80)
    print("BREAKDOWN BY COLOR")
    print("=" * 80)

    for color, color_stats in sorted(stats['by_color'].items()):
        print(f"\n{color}:")
        print(f"  Folders: {color_stats['folders']}")
        print(f"  Total Images: {color_stats['images']}")
        print(f"  Segmented: {color_stats['segmented']}")
        if color_stats['images'] > 0:
            color_success = (color_stats['segmented'] / color_stats['images']) * 100
            print(f"  Success Rate: {color_success:.2f}%")

    print("\n" + "=" * 80)
    print(f"Output saved to: {OUTPUT_BASE}")
    print("=" * 80)

def main():
    print("=" * 80)
    print("CATTLE SEGMENTATION AND CLUSTERING BY COLOR")
    print("=" * 80)

    # Load color mapping from CSV
    print("\n📋 Loading color mapping from CSV...")
    color_map = load_color_mapping()
    print(f"✅ Loaded mapping for {len(color_map)} folders")

    # Create folder structure
    unique_colors = create_color_folders(color_map)
    print(f"✅ Created {len(unique_colors)} color-based folders")
    print(f"Colors: {', '.join(sorted(unique_colors))}")

    # Process and segment all images
    print("\n🚀 Starting image segmentation...")
    stats = process_dataset(color_map, max_workers=MAX_WORKERS)

    # Print summary
    print_summary(stats)

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n⚠️  Process interrupted by user")
    except Exception as e:
        print(f"\n❌ Error during execution: {e}")
        import traceback
        traceback.print_exc()
