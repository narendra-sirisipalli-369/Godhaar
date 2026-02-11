import streamlit as st
import cv2
import numpy as np
import os
import insightface
from insightface.app import FaceAnalysis
import faiss
import pickle

# ----------------------------- Configuration -----------------------------
base_path = "/Users/narendra369/Documents/GODHAAR/SEGEMENT"
colors = ['Black', 'Brown', 'White']
embed_db_file = "deep_embeddings.pkl"  # We'll create this

# InsightFace setup (ArcFace model – excellent for animals too)
app = FaceAnalysis(name='buffalo_l', providers=['CPU'])  # 'buffalo_l' is robust; use 'GPU' if available
app.prepare(ctx_id=0)

# ----------------------------- Enrollment (Run Once) -----------------------------
def enroll_deep():
    embeddings = {}  # {color: (index, id_map)}
    
    for color in colors:
        color_path = os.path.join(base_path, color)
        if not os.path.exists(color_path):
            continue
        
        emb_list = []
        id_list = []
        
        for filename in os.listdir(color_path):
            if filename.lower().endswith(('.png', '.jpg', '.jpeg')):
                cattle_id = os.path.splitext(filename)[0]
                img_path = os.path.join(color_path, filename)
                img = cv2.imread(img_path)
                if img is None:
                    continue
                
                faces = app.get(img)
                if faces:
                    emb = faces[0].embedding
                    emb_list.append(emb)
                    id_list.append(cattle_id)
                    st.write(f"Enrolled {cattle_id} ({color})")
        
        if emb_list:
            emb_array = np.array(emb_list).astype('float32')
            emb_array = emb_array / np.linalg.norm(emb_array, axis=1, keepdims=True)
            
            index = faiss.IndexFlatIP(512)
            index.add(emb_array)
            
            embeddings[color] = (index, {i: cid for i, cid in enumerate(id_list)})
    
    with open(embed_db_file, 'wb') as f:
        pickle.dump(embeddings, f)
    
    st.success("Deep enrollment complete!")

if st.button("Run Enrollment (Only Once!)"):
    with st.spinner("Enrolling all cattle..."):
        enroll_deep()

# Load enrolled embeddings
if not os.path.exists(embed_db_file):
    st.error("Run enrollment first!")
    st.stop()

with open(embed_db_file, 'rb') as f:
    embeddings = pickle.load(f)

# ----------------------------- Identification -----------------------------
st.title("🐄 Cattle Facial Recognition (Deep Embeddings – High Accuracy)")

selected_color = st.selectbox("Select Cattle Color", colors)

uploaded_file = st.file_uploader("Upload Cattle Face Image", type=['png', 'jpg', 'jpeg'])

if uploaded_file is not None:
    bytes_data = uploaded_file.read()
    np_arr = np.frombuffer(bytes_data, np.uint8)
    query_img = cv2.imdecode(np_arr, cv2.IMREAD_COLOR)
    
    if query_img is None:
        st.error("Invalid image")
    else:
        st.image(query_img, caption="Uploaded Image", use_column_width=True)
        
        with st.spinner("Extracting embedding and searching..."):
            faces = app.get(query_img)
            if not faces:
                st.warning("No face detected – try clearer frontal image.")
            else:
                query_emb = faces[0].embedding
                query_emb = query_emb / np.linalg.norm(query_emb)
                
                if selected_color not in embeddings:
                    st.info("No enrolled cattle in this color.")
                else:
                    index, id_map = embeddings[selected_color]
                    D, I = index.search(query_emb.reshape(1, -1), k=5)
                    
                    st.success("Top 5 Predictions (Higher similarity = better match)")
                    for rank, (dist, idx) in enumerate(zip(D[0], I[0]), 1):
                        if idx != -1:
                            cattle_id = id_map.get(idx, "Unknown")
                            st.markdown(f"**{rank}. {cattle_id}** — Similarity: **{dist:.4f}**")
                        else:
                            st.markdown(f"**{rank}. Unknown**")
                    
                    # Show #1 enrolled image for comparison
                    if I[0][0] != -1:
                        top_id = id_map[I[0][0]]
                        top_path = os.path.join(base_path, selected_color, f"{top_id}.png")
                        if os.path.exists(top_path):
                            top_img = cv2.imread(top_path)
                            st.image(top_img, caption=f"Top Match: {top_id} (Similarity: {D[0][0]:.4f})", use_column_width=True)
