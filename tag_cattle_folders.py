import os
import csv
from pathlib import Path
from collections import Counter
import numpy as np
from PIL import Image

def get_color_distribution(image_path):
    """Extract color distribution from an image."""
    try:
        img = Image.open(image_path)
        img = img.convert('RGB')
        img = img.resize((200, 200))

        pixels = np.array(img).reshape(-1, 3)

        # Calculate brightness for each pixel
        brightness = np.mean(pixels, axis=1)

        # Separate background (very bright) from animal
        animal_pixels = pixels[brightness < 240]

        if len(animal_pixels) == 0:
            return None, None

        # Get bright pixels (white/light colors) and dark pixels (black/brown)
        animal_brightness = np.mean(animal_pixels, axis=1)
        white_pixels = animal_pixels[animal_brightness > 150]
        dark_pixels = animal_pixels[animal_brightness <= 150]

        white_ratio = len(white_pixels) / len(animal_pixels) if len(animal_pixels) > 0 else 0

        # Calculate average dark color
        avg_dark_color = np.mean(dark_pixels, axis=0) if len(dark_pixels) > 0 else np.array([0, 0, 0])

        return avg_dark_color, white_ratio
    except Exception as e:
        print(f"Error processing {image_path}: {e}")
        return None, None

def classify_color_buffalo(avg_dark, white_ratio):
    """Classify color for buffaloes (mostly black)."""
    if avg_dark is None:
        return "Black"

    # Buffaloes are typically black/dark grey
    return "Black"

def classify_color_cow(avg_dark, white_ratio):
    """Classify color for cows (brown, white, or mixed)."""
    if avg_dark is None:
        return "Brown"

    r, g, b = avg_dark
    brightness = (r + g + b) / 3

    # Check if cow has significant white patches
    has_white = white_ratio > 0.25

    # Classify the dark portions
    if brightness < 60:
        dark_color = "Black"
    elif r > 70 and g > 50 and b < 80:
        # Brown tones: red and green channels higher than blue
        dark_color = "Brown"
    else:
        dark_color = "Brown"

    # Combine with white if present
    if has_white and white_ratio > 0.4:
        return "White"
    elif has_white:
        return "Brown and White"
    else:
        return dark_color

def analyze_folder(folder_path, animal_type):
    """Analyze images in a folder to determine cattle color."""
    images = list(Path(folder_path).glob("*.jpg")) + list(Path(folder_path).glob("*.jpeg"))
    images = [img for img in images if img.name.lower().endswith(('.jpg', '.jpeg'))]

    if not images:
        return "No Images"

    # Analyze up to 8 images from the folder
    dark_colors = []
    white_ratios = []

    for img_path in images[:8]:
        dark_color, white_ratio = get_color_distribution(img_path)
        if dark_color is not None:
            dark_colors.append(dark_color)
            white_ratios.append(white_ratio)

    if not dark_colors:
        return "Unknown"

    # Average the results from multiple images
    avg_dark = np.mean(dark_colors, axis=0)
    avg_white_ratio = np.mean(white_ratios)

    # Classify based on animal type
    if animal_type == "Buffalo":
        return classify_color_buffalo(avg_dark, avg_white_ratio)
    else:  # Cow
        return classify_color_cow(avg_dark, avg_white_ratio)

def main():
    base_path = "/Users/narendra369/Documents/GODHAAR/batasingaram/BATASINGARAM CATTLE YASHWANTH_full"

    # Get all folders in sorted order
    folders = sorted([f for f in os.listdir(base_path)
                     if os.path.isdir(os.path.join(base_path, f)) and not f.startswith('.')])

    results = []

    print("Analyzing folders...")
    for idx, folder in enumerate(folders, 1):
        folder_path = os.path.join(base_path, folder)

        # Determine animal type from prefix
        if folder.startswith('BF'):
            animal_type = "Buffalo"
        elif folder.startswith('CO'):
            animal_type = "Cow"
        else:
            animal_type = "Unknown"

        # Analyze images to get color
        print(f"[{idx}/{len(folders)}] Analyzing {folder}...")
        color = analyze_folder(folder_path, animal_type)

        results.append({
            'folder_name': folder,
            'animal_type': animal_type,
            'color': color
        })

    # Save to CSV
    output_file = "/Users/narendra369/Documents/GODHAAR/batasingaram_cattle_tags.csv"
    with open(output_file, 'w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=['folder_name', 'animal_type', 'color'])
        writer.writeheader()
        writer.writerows(results)

    print(f"\nCSV file created: {output_file}")
    print(f"Total folders processed: {len(results)}")

    # Show summary
    print("\nSummary:")
    print(f"Cows: {sum(1 for r in results if r['animal_type'] == 'Cow')}")
    print(f"Buffaloes: {sum(1 for r in results if r['animal_type'] == 'Buffalo')}")

    print("\nColor distribution:")
    color_counts = Counter(r['color'] for r in results)
    for color, count in color_counts.most_common():
        print(f"  {color}: {count}")

if __name__ == "__main__":
    main()
