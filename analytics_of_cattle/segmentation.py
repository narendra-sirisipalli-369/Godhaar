# from google import genai
# from google.genai import types
# from PIL import Image
# import io

# # Initialize the client
# client = genai.Client(api_key="AQ.Ab8RN6IcrdaExhT36dW5N8PbbYyKyGInv65C1sJTq6tmj-jaNw") # Replaced your key for security

# # 1. Load your local cattle image
# # Make sure "cattle.jpg" is in the same folder, or provide the full path
# input_image = Image.open("/Users/narendra369/Documents/GODHAAR/WhatsApp Image 2026-02-04 at 13.11.33.jpeg")

# # 2. Call the model with BOTH the image and the segmentation instruction
# response = client.models.generate_content(
#     model="gemini-3-pro-image-preview",
#     contents=[
#         input_image, 
#         """Just remove the back ground of the image, with out regenratign the things ,just segment the cattle from the input image .
# """
#     ],
#     config=types.GenerateContentConfig(
#         response_modalities=["IMAGE"], # This ensures you get an IMAGE back, not text
#     )
# )

# # 3. Save the generated image
# for part in response.parts:
#     # This checks if the part contains image data
#     if image_bytes := part.as_image():
#         # .as_image() returns a PIL Image object directly in this SDK version
#         image_bytes.save("cattle_segmented.png")
#         print("Segmented image saved as 'cattle_segmented.png'")


# # import os
# # from google import genai
# # from google.genai import types

# # # --- CONFIGURATION ---
# # PROJECT_ID = "godhaar-486520"  # <--- REPLACE WITH YOUR PROJECT ID
# # LOCATION = "us-central1"        # e.g., us-central1 or us-east4
# # MODEL_ID = "gemini-2.5-flash-image" # This is the 'Nano Banana' model

# # # Initialize the Vertex AI Client
# # client = genai.Client(
# #     vertexai=True,
# #     project=PROJECT_ID,
# #     location=LOCATION
# # )

# # def generate_cattle_visual():
# #     print(f"🚀 Initializing Nano Banana ({MODEL_ID})...")
    
# #     prompt = "A high-resolution, macro close-up of a cow's muzzle showing unique nose print patterns, detailed skin texture, damp surface, studio lighting, 4k."

# #     # Nano Banana uses the standard generate_content method
# #     response = client.models.generate_content(
# #         model=MODEL_ID,
# #         contents=prompt,
# #         config=types.GenerateContentConfig(
# #             response_modalities=["IMAGE"], # Tells the model to output an image
# #             image_config=types.ImageConfig(
# #                 aspect_ratio="1:1",
# #             )
# #         )
# #     )

# #     # Process and save the output
# #     for i, part in enumerate(response.parts):
# #         if part.inline_data:
# #             # Convert binary data to a viewable image
# #             img = part.as_image()
# #             filename = f"generated_muzzle_{i}.png"
# #             img.save(filename)
# #             print(f"✅ Image saved successfully as: {os.path.abspath(filename)}")
# #         elif part.text:
# #             print(f"Model Response: {part.text}")

# # if __name__ == "__main__":
# #     try:
# #         generate_cattle_visual()
# #     except Exception as e:
# #         print(f"❌ Error: {e}")


# import os
# from google import genai
# from google.genai import types
# from PIL import Image

# # --- CONFIGURATION ---
# # Use the Project ID you just verified in your terminal
# PROJECT_ID = "godhaar-486520" 
# LOCATION = "global"
# # This is the Nano Banana model ID on Vertex AI
# MODEL_ID = "gemini-3-pro-image-preview" 

# # Initialize the Vertex AI Client (No API Key needed)
# client = genai.Client(
#     vertexai=True,
#     project=PROJECT_ID,
#     location=LOCATION
# )

# def run_segmentation():
#     print(f"🚀 Starting segmentation on Vertex AI using {MODEL_ID}...")
    
#     # 1. Load your local cattle image
#     image_path = "/Users/narendra369/Documents/GODHAAR/test_images/WhatsApp Image 2026-02-04 at 13.12.37 (1).jpeg"
#     input_image = Image.open(image_path)

#     # 2. Call the model with the image and instruction
#     # Nano Banana handles conversational editing by taking the image as input
#     response = client.models.generate_content(
#         model=MODEL_ID,
#         contents=[
#             input_image, 
#             """Remove the background and unwanted things from the image, I need just segmented of cattle from input image to output image.don't any fake data just copy the segemented part from the input image to output image """
#         ],
#         config=types.GenerateContentConfig(
#             response_modalities=["IMAGE"], # Ensures pixels are returned
#         )
#     )

#     # 3. Save the result
#     for i, part in enumerate(response.parts):
#         if image_obj := part.as_image():
#             output_name = "cattle_segmented.png"
#             image_obj.save(output_name)
#             print(f"✅ Success! Segmented image saved as: {os.path.abspath(output_name)}")
#         elif part.text:
#             print(f"Model Feedback: {part.text}")

# if __name__ == "__main__":
#     try:
#         run_segmentation()
#     except Exception as e:
#         print(f"❌ Error during execution: {e}")


import os
import time
from google import genai
from google.genai import types
from google.api_core import exceptions
from PIL import Image

# --- CONFIGURATION ---
PROJECT_ID = "godhaar-486520"
# CHANGE 1: Try a specific region instead of "global" for better stability
LOCATION = "global" 
MODEL_ID = "gemini-3-pro-image-preview" 

# Initialize the Vertex AI Client
client = genai.Client(
    vertexai=True,
    project=PROJECT_ID,
    location=LOCATION
)

def run_segmentation_with_retry(max_retries=3):
    print(f"🚀 Starting segmentation on Vertex AI ({LOCATION}) using {MODEL_ID}...")
    
    image_path = "/Users/narendra369/Documents/GODHAAR/batasingaram/BATASINGARAM CATTLE YASHWANTH_full/CO2/IMG20251128145111_01.jpg"
    
    if not os.path.exists(image_path):
        print(f"❌ Error: Image not found at {image_path}")
        return

    input_image = Image.open(image_path)
    
    # Retry Loop
    for attempt in range(max_retries):
        try:
            # 2. Call the model
            response = client.models.generate_content(
                model=MODEL_ID,
                contents=[
                    input_image, 
                    """Now I need segmented cattle face from the input don't alter or add any thing from the input image. segement the cattle face prfectly don't miss any details of the cattle like horns ,ears ectt."""
                ],
                config=types.GenerateContentConfig(
                    response_modalities=["IMAGE"],
                )
            )

            # 3. Save the result if successful
            for i, part in enumerate(response.parts):
                if image_obj := part.as_image():
                    output_name = "cattle_segmented_CO2.png"
                    image_obj.save(output_name)
                    print(f"✅ Success! Segmented image saved as: {os.path.abspath(output_name)}")
                    return # Exit function on success
                elif part.text:
                    print(f"Model Feedback: {part.text}")
            
            # If we got here, we got a response but no image.
            return 

        except Exception as e:
            # Check if it is a Quota/429 error
            if "429" in str(e) or "Resource exhausted" in str(e):
                wait_time = (2 ** attempt) * 5  # Exponential backoff: 5s, 10s, 20s
                print(f"⚠️ Quota hit (429). Waiting {wait_time} seconds before retry {attempt + 1}/{max_retries}...")
                time.sleep(wait_time)
            else:
                # If it's a different error (e.g., Auth), crash immediately
                print(f"❌ Unexpected Error: {e}")
                break
    
    print("❌ Failed to process image after multiple retries.")

if __name__ == "__main__":
    run_segmentation_with_retry()