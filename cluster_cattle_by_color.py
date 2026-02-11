import os
import shutil

# Hardcoded base directory (where your .png files are located)
base_path = "/Users/narendra369/Documents/GODHAAR/SEGEMENT"

print(f"Using base directory: {base_path}")

# List existing files for quick verification
existing_files = [f for f in os.listdir(base_path) if f.endswith('.png')]
print(f"Found {len(existing_files)} PNG files: {existing_files}")

# Color mapping (folder_name without .png → color)
# This includes all entries from your CSV
color_map = {
    "BF1": "Black", "BF10": "Black", "BF13": "Black", "BF14": "Black",
    "BF17": "Black", "BF18": "Black", "BF2": "Black", "BF21": "Black",
    "BF3": "Black", "BF4": "Black", "BF7": "Black", "BF8": "Black",
    "CO1": "Brown", "CO10": "White", "CO11": "Brown", "CO12": "Brown",
    "CO13": "Brown", "CO15": "Brown", "CO16": "White", "CO17": "Brown",
    "CO19": "Brown", "CO2": "Brown", "CO20": "White", "CO22": "Brown",
    "CO23": "Brown", "CO26": "White", "CO27": "Brown", "CO28": "Brown",
    "CO29": "Brown", "CO3": "Brown", "CO30": "Brown", "CO31": "Brown",
    "CO32": "Brown", "CO4": "White", "CO6": "Brown", "CO7": "Brown"
}

moved_count = 0
for folder_name, color in color_map.items():
    source_file = os.path.join(base_path, folder_name + ".png")
    
    if not os.path.exists(source_file):
        print(f"Warning: File '{folder_name}.png' not found – skipping.")
        continue
    
    # Destination: SEGEMENT/Color/ID.png  (e.g., SEGEMENT/Black/BF1.png)
    dest_color_dir = os.path.join(base_path, color)
    dest_file = os.path.join(dest_color_dir, folder_name + ".png")
    
    os.makedirs(dest_color_dir, exist_ok=True)
    shutil.move(source_file, dest_file)
    print(f"Moved '{folder_name}.png' → '{color}/' folder")
    moved_count += 1

print(f"\nClustering complete! Moved {moved_count} images.")
print("New structure inside SEGEMENT/:")
print("  ├── Black/     (all Black buffalo images, e.g., BF1.png)")
print("  ├── Brown/     (all Brown cow images)")
print("  └── White/     (all White cow images)")