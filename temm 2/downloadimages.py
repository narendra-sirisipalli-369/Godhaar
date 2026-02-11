import pandas as pd
import requests
import os
import json
import ast
import time
from urllib.parse import urlparse
from pathlib import Path
import logging

# Set up logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('download_log.txt'),
        logging.StreamHandler()
    ]
)

class CattleImageDownloader:
    def __init__(self, excel_file_path):
        self.excel_file_path = excel_file_path
        self.base_folder = "images"
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
            'Accept': 'image/webp,image/apng,image/*,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.9',
            'Accept-Encoding': 'gzip, deflate, br',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1'
        })
        
    def create_folder_structure(self, mandal, godhaar_id):
        """Create the mandal -> godhaar folder structure"""
        mandal_folder = os.path.join(self.base_folder, str(mandal))
        godhaar_folder = os.path.join(mandal_folder, str(godhaar_id))
        
        # Create mandal folder if it doesn't exist
        if not os.path.exists(mandal_folder):
            os.makedirs(mandal_folder)
            logging.info(f"Created mandal folder: {mandal_folder}")
        
        # Handle duplicate godhaar IDs within the same mandal
        if os.path.exists(godhaar_folder):
            counter = 1
            while True:
                unique_godhaar_folder = os.path.join(mandal_folder, f"{godhaar_id}.{counter}")
                if not os.path.exists(unique_godhaar_folder):
                    logging.info(f"Duplicate godhaar {godhaar_id} in {mandal}, using: {godhaar_id}.{counter}")
                    return f"{godhaar_id}.{counter}", unique_godhaar_folder
                counter += 1
        
        return str(godhaar_id), godhaar_folder

    def read_excel_file(self):
        """Read the CSV or Excel file and return DataFrame"""
        try:
            # Check file extension and read accordingly
            file_extension = os.path.splitext(self.excel_file_path)[1].lower()
            
            if file_extension == '.csv':
                df = pd.read_csv(self.excel_file_path)
                logging.info(f"Successfully read CSV file with {len(df)} rows")
            elif file_extension in ['.xlsx', '.xls']:
                df = pd.read_excel(self.excel_file_path)
                logging.info(f"Successfully read Excel file with {len(df)} rows")
            else:
                raise ValueError(f"Unsupported file format: {file_extension}. Please use .csv, .xlsx, or .xls")
            
            # Check if required columns exist
            required_columns = ['mandal', 'godhaar', 'imageUrls']
            missing_columns = [col for col in required_columns if col not in df.columns]
            
            if missing_columns:
                raise ValueError(f"File must contain columns: {required_columns}. Missing: {missing_columns}")
            
            # Remove rows with empty mandal, godhaar or imageUrls
            df = df.dropna(subset=['mandal', 'godhaar', 'imageUrls'])
            logging.info(f"After removing empty rows: {len(df)} rows")
            
            return df
        except Exception as e:
            logging.error(f"Error reading Excel file: {e}")
            return None
    
    def parse_image_urls(self, image_urls_str):
        """Parse image URLs from the string format"""
        try:
            # First try to parse as Python dictionary using ast.literal_eval
            if image_urls_str.strip().startswith('{'):
                urls_data = ast.literal_eval(image_urls_str)
                return urls_data
            # Try to parse as JSON 
            elif image_urls_str.strip().startswith('[') or image_urls_str.strip().startswith('{'):
                urls_data = json.loads(image_urls_str)
                return urls_data
            else:
                # If not JSON, try to parse as comma-separated URLs
                urls = [url.strip() for url in image_urls_str.split(',') if url.strip()]
                return urls
        except Exception as e:
            logging.warning(f"Error parsing image URLs '{image_urls_str[:100]}...': {e}")
            return []
    
    def determine_image_type(self, url, filename=None):
        """Determine the image type based on URL or filename"""
        url_lower = url.lower()
        if filename:
            filename_lower = filename.lower()
        else:
            filename_lower = url_lower
        
        if 'left' in filename_lower or 'leftpic' in filename_lower:
            return 'leftPic'
        elif 'right' in filename_lower or 'rightpic' in filename_lower:
            return 'rightPic'
        elif 'muzzle' in filename_lower:
            return 'muzzle'
        elif 'face' in filename_lower or 'facepic' in filename_lower:
            return 'facePic'
        else:
            return None
    
    def get_file_extension(self, url):
        """Get file extension from URL"""
        # For Firebase URLs, we'll default to jpg since they don't have traditional extensions
        if 'firebasestorage.googleapis.com' in url:
            return 'jpg'
        
        parsed_url = urlparse(url)
        path = parsed_url.path
        if '.' in path:
            extension = path.split('.')[-1].lower()
            # Only return if it looks like a valid image extension
            if extension in ['jpg', 'jpeg', 'png', 'gif', 'bmp', 'webp']:
                return extension
        return 'jpg'  # default extension
    
    def download_image(self, url, file_path, max_retries=3):
        """Download a single image with retry mechanism"""
        for attempt in range(max_retries):
            try:
                # Ensure the directory exists
                os.makedirs(os.path.dirname(file_path), exist_ok=True)
                
                # For Firebase URLs, add specific headers
                headers = {}
                if 'firebasestorage.googleapis.com' in url:
                    headers.update({
                        'Referer': 'https://firebasestorage.googleapis.com/',
                        'Origin': 'https://firebasestorage.googleapis.com'
                    })
                
                response = self.session.get(url, timeout=30, headers=headers, stream=True)
                response.raise_for_status()
                
                # Check if we got actual image content
                content_type = response.headers.get('content-type', '').lower()
                if not any(img_type in content_type for img_type in ['image/', 'application/octet-stream']):
                    logging.warning(f"Unexpected content type {content_type} for {url}")
                
                # Write the file
                with open(file_path, 'wb') as f:
                    for chunk in response.iter_content(chunk_size=8192):
                        f.write(chunk)
                
                # Verify file was created and has content
                if os.path.exists(file_path) and os.path.getsize(file_path) > 0:
                    logging.info(f"Downloaded: {os.path.basename(file_path)} ({os.path.getsize(file_path)} bytes)")
                    return True
                else:
                    logging.warning(f"Downloaded file is empty or missing: {file_path}")
                    return False
                
            except Exception as e:
                logging.warning(f"Attempt {attempt + 1} failed for {url}: {e}")
                if attempt < max_retries - 1:
                    time.sleep(2 ** attempt)  # Exponential backoff
                
        logging.error(f"Failed to download after {max_retries} attempts: {url}")
        return False
    
    def process_cattle_images(self, mandal, godhaar_id, image_urls):
        """Process images for a single cattle"""
        # Create folder structure: mandal -> godhaar
        unique_godhaar_name, cattle_folder = self.create_folder_structure(mandal, godhaar_id)
        
        # Create folder for this cattle
        if not os.path.exists(cattle_folder):
            os.makedirs(cattle_folder)
        
        success_count = 0
        
        # Handle different formats of image URLs
        if isinstance(image_urls, str):
            urls_data = self.parse_image_urls(image_urls)
        else:
            urls_data = image_urls
        
        if isinstance(urls_data, dict):
            # If it's a dictionary with image types as keys
            for img_type, url in urls_data.items():
                if url:
                    # Map the actual key names to our desired naming convention
                    if img_type.lower() in ['leftside', 'left_side', 'left']:
                        final_img_type = 'leftPic'
                    elif img_type.lower() in ['rightside', 'right_side', 'right']:
                        final_img_type = 'rightPic'
                    elif img_type.lower() in ['muzzle']:
                        final_img_type = 'muzzle'
                    elif img_type.lower() in ['face', 'facepic', 'face_pic']:
                        final_img_type = 'facePic'
                    else:
                        final_img_type = img_type
                    
                    extension = self.get_file_extension(url)
                    filename = f"{unique_godhaar_name}_{final_img_type}.{extension}"
                    file_path = os.path.join(cattle_folder, filename)
                    
                    logging.info(f"Downloading {img_type} -> {final_img_type} for {mandal}/{unique_godhaar_name}")
                    
                    if self.download_image(url, file_path):
                        success_count += 1
                    time.sleep(0.5)  # Small delay between downloads
                    
        elif isinstance(urls_data, list):
            # If it's a list of URLs, try to determine types
            image_types = ['leftPic', 'rightPic', 'muzzle']  # Default order
            
            for i, url in enumerate(urls_data):
                if not url:
                    continue
                    
                # Try to determine image type from URL
                img_type = self.determine_image_type(url)
                
                # If we can't determine type, use default order
                if not img_type and i < len(image_types):
                    img_type = image_types[i]
                elif not img_type:
                    img_type = f"image_{i+1}"
                
                extension = self.get_file_extension(url)
                filename = f"{unique_godhaar_name}_{img_type}.{extension}"
                file_path = os.path.join(cattle_folder, filename)
                
                if self.download_image(url, file_path):
                    success_count += 1
                time.sleep(0.5)  # Small delay between downloads
        
        return success_count
    
    def run(self):
        """Main execution method"""
        logging.info("Starting cattle image download process...")
        
        # Create base folder
        if not os.path.exists(self.base_folder):
            os.makedirs(self.base_folder)
            logging.info(f"Created base folder: {self.base_folder}")
        
        # Read Excel file
        df = self.read_excel_file()
        if df is None:
            return
        
        total_cattle = len(df)
        total_images_downloaded = 0
        failed_cattle = []
        mandal_stats = {}
        
        logging.info(f"Processing {total_cattle} cattle records...")
        
        for index, row in df.iterrows():
            mandal = str(row['mandal']).strip()
            godhaar_id = str(row['godhaar']).strip()
            image_urls = row['imageUrls']
            
            # Track stats by mandal
            if mandal not in mandal_stats:
                mandal_stats[mandal] = {'cattle': 0, 'images': 0}
            mandal_stats[mandal]['cattle'] += 1
            
            logging.info(f"Processing cattle {index + 1}/{total_cattle}: {mandal}/{godhaar_id}")
            
            try:
                downloaded_count = self.process_cattle_images(mandal, godhaar_id, image_urls)
                total_images_downloaded += downloaded_count
                mandal_stats[mandal]['images'] += downloaded_count
                
                if downloaded_count == 0:
                    failed_cattle.append(f"{mandal}/{godhaar_id}")
                    
            except Exception as e:
                logging.error(f"Error processing cattle {mandal}/{godhaar_id}: {e}")
                failed_cattle.append(f"{mandal}/{godhaar_id}")
        
        # Summary
        logging.info("=" * 50)
        logging.info("DOWNLOAD SUMMARY")
        logging.info("=" * 50)
        logging.info(f"Total cattle processed: {total_cattle}")
        logging.info(f"Total images downloaded: {total_images_downloaded}")
        logging.info(f"Failed cattle: {len(failed_cattle)}")
        
        logging.info("\nBreakdown by Mandal:")
        for mandal, stats in sorted(mandal_stats.items()):
            logging.info(f"  {mandal}: {stats['cattle']} cattle, {stats['images']} images")
        
        if failed_cattle:
            logging.warning(f"\nCattle with download issues: {failed_cattle}")
        
        logging.info("\nDownload process completed!")

# Usage example
if __name__ == "__main__":
    # Update this path to your CSV file location
    csv_file_path = "./cattle_export.csv"
    
    # Check if file exists
    if not os.path.exists(csv_file_path):
        print(f"Error: File '{csv_file_path}' not found!")
        print("Please make sure the file is in the same directory as this script.")
        print("Supported formats: .csv, .xlsx, .xls")
        exit(1)
    
    # Create downloader instance and run
    downloader = CattleImageDownloader(csv_file_path)
    downloader.run()