import cv2
import numpy as np
import os
import pickle

# Paths
base_path = "/Users/narendra369/Documents/GODHAAR/SEGEMENT"
colors = ['Black', 'Brown', 'White']

# SIFT detector (limit features for speed/robustness)
sift = cv2.SIFT_create(nfeatures=1000)

# FLANN matcher setup (faster for multiple descriptors)
FLANN_INDEX_KDTREE = 1
index_params = dict(algorithm=FLANN_INDEX_KDTREE, trees=5)
search_params = dict(checks=50)
matcher = cv2.FlannBasedMatcher(index_params, search_params)

# Enrollment function
def enroll_sift():
    sift_data = {}  # {color: [(cattle_id, des), ...]}  # Only store descriptors (no keypoints)
    
    total_enrolled = 0
    for color in colors:
        color_path = os.path.join(base_path, color)
        if not os.path.exists(color_path):
            print(f"Warning: Color folder '{color}' not found – skipping.")
            continue
        
        sift_data[color] = []
        print(f"\nProcessing {color} folder...")
        
        for filename in os.listdir(color_path):
            if filename.lower().endswith(('.png', '.jpg', '.jpeg')):
                cattle_id = os.path.splitext(filename)[0]  # e.g., 'BF1'
                img_path = os.path.join(color_path, filename)
                img = cv2.imread(img_path, cv2.IMREAD_GRAYSCALE)
                
                if img is None:
                    print(f"  Could not read {filename} – skipping.")
                    continue
                
                kp, des = sift.detectAndCompute(img, None)
                if des is not None and len(des) > 10:  # Need some features
                    sift_data[color].append((cattle_id, des))
                    print(f"  Enrolled {cattle_id} – {len(des)} descriptors")
                    total_enrolled += 1
                else:
                    print(f"  Warning: Too few features in {cattle_id}")
    
    # Save the database
    with open('sift_database.pkl', 'wb') as f:
        pickle.dump(sift_data, f)
    
    print(f"\nEnrollment complete! {total_enrolled} cattle enrolled.")
    print("Database saved as 'sift_database.pkl'")

# Identification function
def identify_sift(query_img_path, selected_color, min_good_matches=40):
    try:
        with open('sift_database.pkl', 'rb') as f:
            sift_data = pickle.load(f)
    except FileNotFoundError:
        return "Error: Database not found. Run enrollment first!"
    
    if selected_color not in sift_data or not sift_data[selected_color]:
        return "No enrolled cattle in this color"
    
    query_img = cv2.imread(query_img_path, cv2.IMREAD_GRAYSCALE)
    if query_img is None:
        return "Could not read query image"
    
    query_kp, query_des = sift.detectAndCompute(query_img, None)
    if query_des is None or len(query_des) < 10:
        return "Too few features in query image"
    
    best_matches = 0
    best_id = "Unknown"
    
    for cattle_id, enrolled_des in sift_data[selected_color]:
        if len(enrolled_des) < 2:
            continue
        
        matches = matcher.knnMatch(query_des, enrolled_des, k=2)
        
        good_matches = []
        for match_pair in matches:
            if len(match_pair) == 2:
                m, n = match_pair
                if m.distance < 0.75 * n.distance:
                    good_matches.append(m)
        
        num_good = len(good_matches)
        if num_good > best_matches:
            best_matches = num_good
            best_id = cattle_id
    
    if best_matches >= min_good_matches:
        return f"Match: {best_id} (Good matches: {best_matches})"
    else:
        return f"No match (Best good matches: {best_matches}, threshold: {min_good_matches})"

# Run enrollment automatically when script is executed
if __name__ == "__main__":
    print("Starting SIFT enrollment...")
    enroll_sift()