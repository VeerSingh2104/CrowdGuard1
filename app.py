import os
import streamlit as st

from camera.video_detect import process_video

st.set_page_config(
    page_title="CrowdGuard AI",
    page_icon="🚨",
    layout="wide"
)

st.title("🚨 CrowdGuard AI")
st.subheader("AI-Based Crowd Monitoring & Stampede Detection")

uploaded_file = st.file_uploader(
    "Upload CCTV Footage",
    type=["mp4", "avi", "mov"]
)

if uploaded_file is not None:

    os.makedirs("uploads", exist_ok=True)
    os.makedirs("output", exist_ok=True)

    input_path = os.path.join("uploads", uploaded_file.name)

    with open(input_path, "wb") as f:
        f.write(uploaded_file.getbuffer())

    output_path = os.path.join("output", "processed.mp4")

    with st.spinner("Processing video..."):

        result = process_video(
            input_path,
            output_path
        )

    st.success("Processing Complete!")

    st.video(output_path)

    st.subheader("Detection Summary")

    st.json(result)