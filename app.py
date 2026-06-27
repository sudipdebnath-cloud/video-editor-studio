import streamlit as st
from moviepy import VideoFileClip, AudioFileClip, CompositeAudioClip, ImageClip, CompositeVideoClip, vfx
from PIL import Image
import tempfile
import os
import base64
from io import BytesIO

# --- 1. CONFIGURATION ---
st.set_page_config(page_title="Video Editor Studio", page_icon="🎬", layout="centered")

# --- CUSTOM CSS FOR MOBILE RESPONSIVENESS & HIDING MENU ---
st.markdown("""
    <style>
        /* Hide Streamlit top-right icons, header, and footer */
        .stAppHeader, [data-testid="stHeader"], [data-testid="stToolbar"], #MainMenu, header, footer {
            display: none !important;
        }
        
        /* Mobile text scaling */
        @media (max-width: 550px) {
            h1 { font-size: 2rem !important; }
            h2 { font-size: 1.5rem !important; }
        }
    </style>
""", unsafe_allow_html=True)

# --- HELPER FUNCTIONS ---
def get_thumbnail(frame, max_height=200):
    img = Image.fromarray(frame)
    aspect_ratio = img.width / img.height
    new_width = int(max_height * aspect_ratio)
    return img.resize((new_width, max_height))

def image_to_base64(pil_image):
    buffered = BytesIO()
    pil_image.save(buffered, format="JPEG")
    return base64.b64encode(buffered.getvalue()).decode()

def generate_audio_preview(clip, start_time, end_time):
    if clip.audio is None:
        return None
    preview_clip = clip.audio.subclipped(start_time, end_time)
    temp_audio_path = tempfile.NamedTemporaryFile(delete=False, suffix='.mp3').name
    preview_clip.write_audiofile(temp_audio_path, logger=None)
    return temp_audio_path

# --- 2. CORE PROCESSING FUNCTION ---
def process_video(video_path, start_time, end_time, aspect_ratio, speed, reverse, 
                  keep_audio_forward, audio_file, audio_mode, bg_start, bg_end, mix_audio, bg_volume,
                  watermark_file, wm_pos, wm_size, wm_opacity):
    
    clip = VideoFileClip(video_path)
    
    # 1. Apply Trim 
    edited_clip = clip.subclipped(start_time, end_time)
    
    # 2. Apply Smart Crop 
    w, h = edited_clip.size
    if aspect_ratio == "9:16 (Vertical)":
        target_w = int(h * 9 / 16)
        if target_w < w: 
            edited_clip = edited_clip.with_effects([vfx.Crop(x_center=w/2, y_center=h/2, width=target_w, height=h)])
    elif aspect_ratio == "1:1 (Square)":
        target_w = min(w, h)
        edited_clip = edited_clip.with_effects([vfx.Crop(x_center=w/2, y_center=h/2, width=target_w, height=target_w)])

    # 3. Apply Speed
    if speed != 1.0:
        edited_clip = edited_clip.with_effects([vfx.MultiplySpeed(speed)])
    
    # 4. Apply Reverse 
    if reverse:
        original_forward_audio = edited_clip.audio if keep_audio_forward else None
        edited_clip = edited_clip.with_effects([vfx.TimeMirror()])
        if original_forward_audio is not None:
             edited_clip = edited_clip.with_audio(original_forward_audio)
             
    # 5. Apply Watermark Overlay
    if watermark_file is not None:
        with tempfile.NamedTemporaryFile(delete=False, suffix='.png') as wfile:
            wfile.write(watermark_file.read())
            wm_path = wfile.name
            
        wm_clip = ImageClip(wm_path)
        
        # Scale the watermark based on the video's width
        new_width = int(edited_clip.size[0] * (wm_size / 100.0))
        wm_clip = wm_clip.resized(width=new_width)
        
        pos_map = {
            "Top-Left": ("left", "top"),
            "Top-Right": ("right", "top"),
            "Bottom-Left": ("left", "bottom"),
            "Bottom-Right": ("right", "bottom"),
            "Center": ("center", "center")
        }
        
        wm_clip = (wm_clip
                   .with_duration(edited_clip.duration)
                   .with_position(pos_map[wm_pos])
                   .with_opacity(wm_opacity))
        
        # Layer the watermark on top of the video
        edited_clip = CompositeVideoClip([edited_clip, wm_clip])
        
    # 6. Apply Background Audio & Mixing
    if audio_file is not None:
        if audio_mode == "extract":
            with tempfile.NamedTemporaryFile(delete=False, suffix='.mp4') as afile:
                afile.write(audio_file.read())
                bg_media_path = afile.name
                
            temp_vid = VideoFileClip(bg_media_path)
            if temp_vid.audio is None:
                raise ValueError("The video uploaded for audio extraction has no audio track.")
            audio_clip = temp_vid.audio.subclipped(bg_start, bg_end)
        else:
            with tempfile.NamedTemporaryFile(delete=False, suffix='.mp3') as afile:
                afile.write(audio_file.read())
                bg_media_path = afile.name
            audio_clip = AudioFileClip(bg_media_path)
            
        audio_clip = audio_clip.with_volume_multiplier(bg_volume / 100.0)
        
        safe_dur = min(audio_clip.duration, edited_clip.duration)
        audio_clip = audio_clip.subclipped(0, safe_dur)
        
        if mix_audio and edited_clip.audio is not None:
            final_audio = CompositeAudioClip([edited_clip.audio, audio_clip])
            edited_clip = edited_clip.with_audio(final_audio)
        else:
            edited_clip = edited_clip.with_audio(audio_clip)
        
    output_path = tempfile.NamedTemporaryFile(delete=False, suffix='.mp4').name
    
    edited_clip.write_videofile(
        output_path, 
        codec="libx264", 
        audio_codec="aac", 
        preset="ultrafast",
        threads=4, 
        logger=None
    )
    
    # Clean up
    clip.close()
    edited_clip.close()
    if audio_file is not None:
        audio_clip.close()
        if audio_mode == "extract":
            temp_vid.close()
        os.remove(bg_media_path) 
    if watermark_file is not None:
        wm_clip.close()
        os.remove(wm_path)
        
    return output_path

# --- 3. MAIN APP UI ---
def main():
    
    # --- BRANDING: PROFILE IMAGE & LINK ---
    st.markdown("""
    <div style="text-align:center; margin-bottom:0px; margin-top:20px;">
        <a href="https://sudipdebnath-cloud.github.io/" target="_blank">
            <img src="https://sudipdebnath-cloud.github.io/images/sd_dp.png"
                 width="150"
                 style="border-radius:50%; border:5px solid #1f77b4;">
        </a>
    </div>
    """, unsafe_allow_html=True)
    
    st.title("🎬 Video Editor Studio")
    
    uploaded_video = st.file_uploader("1. Upload Main Video", type=["mp4", "mov", "avi"])

    if uploaded_video:
        with tempfile.NamedTemporaryFile(delete=False, suffix='.mp4') as tfile:
            tfile.write(uploaded_video.read())
            video_path = tfile.name

        clip = VideoFileClip(video_path)
        duration = clip.duration
        
        st.video(video_path)
        
        st.divider()
        st.header("2. Editing Tools")
        
        # Added a 4th Tab for Branding
        tab1, tab2, tab3, tab4 = st.tabs(["✂️ Trim & Format", "⚡ Effects", "🎵 Audio", "🏷️ Branding"])
        
        # TAB 1: Trim & Format 
        with tab1:
            st.subheader("Video Timeline")
            preview_container = st.container()
            slider_container = st.container()
            
            with slider_container:
                trim_range = st.slider(
                    "Select Video Range", 
                    min_value=0.0, 
                    max_value=float(duration), 
                    value=(0.0, float(duration)), 
                    step=0.1,
                    label_visibility="collapsed",
                    key="main_trim_slider"
                )
                start_time, end_time = trim_range
                st.caption(f"**Selected Duration:** {round(end_time - start_time, 1)} seconds")

                if st.button("🔊 Preview Trimmed Audio", key="preview_main"):
                    with st.spinner("Generating instant audio preview..."):
                        preview_path = generate_audio_preview(clip, start_time, end_time)
                        if preview_path:
                            st.audio(preview_path, format="audio/mp3", start_time=0)
                        else:
                            st.warning("This video does not have an audio track.")

            with preview_container:
                st.markdown("##### 🎞️ Cut Points")
                start_frame = clip.get_frame(start_time)
                safe_end = end_time if end_time < duration else duration - 0.1
                end_frame = clip.get_frame(safe_end)
                
                b64_start = image_to_base64(get_thumbnail(start_frame, max_height=200))
                b64_end = image_to_base64(get_thumbnail(end_frame, max_height=200))
                
                custom_html = f"""
                <div style="display: flex; flex-direction: row; justify-content: space-between; gap: 10px; width: 100%;">
                    <div style="flex: 1; text-align: center;">
                        <img src="data:image/jpeg;base64,{b64_start}" style="max-width: 100%; max-height: 200px; border-radius: 6px; border: 1px solid #444;">
                    </div>
                    <div style="flex: 1; text-align: center;">
                        <img src="data:image/jpeg;base64,{b64_end}" style="max-width: 100%; max-height: 200px; border-radius: 6px; border: 1px solid #444;">
                    </div>
                </div>
                <br>
                """
                st.markdown(custom_html, unsafe_allow_html=True)
                
            st.divider()
            st.subheader("📐 Smart Crop")
            aspect_ratio = st.selectbox(
                "Change Video Aspect Ratio",
                ["Original", "9:16 (Vertical)", "1:1 (Square)"],
                help="Automatically crops the center of the video for mobile or social media."
            )
            
        # TAB 2: Speed & Effects 
        with tab2:
            st.subheader("⚡ Playback Speed")
            speed = st.slider("Adjust Speed (1.0x is normal)", 0.25, 3.0, 1.0, 0.25)
            
            st.divider()
            st.subheader("⏪ Visual Effects")
            reverse_toggle = st.checkbox("Reverse video sequence")
            
            keep_audio_forward = False
            if reverse_toggle:
                keep_audio_forward = st.checkbox("Keep original audio playing forward", value=True)
            
        # TAB 3: Audio 
        with tab3:
            st.subheader("🎵 Add Background Music")
            
            audio_mode_selection = st.radio("Music Source", ["Upload Audio File", "Extract from Video"], horizontal=True)
            
            uploaded_audio = None
            audio_type = "file"
            bg_start, bg_end = 0.0, 0.0
            mix_audio = False
            bg_volume = 100
            
            if audio_mode_selection == "Upload Audio File":
                uploaded_audio = st.file_uploader("Upload an audio track", type=["mp3", "wav"])
                audio_type = "file"
            else:
                uploaded_audio = st.file_uploader("Upload a second video to extract audio", type=["mp4", "mov", "avi"])
                audio_type = "extract"
                
                if uploaded_audio:
                    with tempfile.NamedTemporaryFile(delete=False, suffix='.mp4') as tfile:
                        tfile.write(uploaded_audio.read())
                        ext_vid_path = tfile.name
                        
                    ext_clip = VideoFileClip(ext_vid_path)
                    ext_dur = ext_clip.duration
                    
                    ext_range = st.slider("Select Audio Range", 0.0, float(ext_dur), (0.0, float(ext_dur)), 0.1)
                    bg_start, bg_end = ext_range
                    
                    if st.button("🔊 Preview Extracted Audio", key="preview_ext"):
                        with st.spinner("Generating instant audio preview..."):
                            preview_path = generate_audio_preview(ext_clip, bg_start, bg_end)
                            if preview_path:
                                st.audio(preview_path, format="audio/mp3", start_time=0)
                    
                    ext_clip.close()
                    uploaded_audio.seek(0)
            
            if uploaded_audio:
                st.divider()
                st.subheader("🎛️ Audio Mixing")
                bg_volume = st.slider("Background Track Volume (%)", 0, 100, 100, 5)
                mix_audio = st.checkbox("Mix with original video audio", value=True)
                
        # TAB 4: Branding (NEW)
        with tab4:
            st.subheader("🏷️ Watermark / Logo Overlay")
            st.write("Upload a transparent PNG to brand your video.")
            
            uploaded_watermark = st.file_uploader("Upload Image Logo", type=["png", "jpg", "jpeg"])
            
            wm_pos = "Bottom-Right"
            wm_size = 20
            wm_opacity = 0.8
            
            if uploaded_watermark:
                col1, col2 = st.columns(2)
                with col1:
                    wm_pos = st.selectbox(
                        "Position", 
                        ["Top-Left", "Top-Right", "Bottom-Left", "Bottom-Right", "Center"],
                        index=3
                    )
                with col2:
                    wm_size = st.slider("Size (% of video width)", 5, 100, 20, 1)
                    
                wm_opacity = st.slider("Opacity (Transparency)", 0.1, 1.0, 0.8, 0.1)
                st.image(uploaded_watermark, width=150, caption="Logo Preview")
            
        st.divider()
        
        # -- Export Section
        st.header("3. Export")
        
        if st.button("Process & Generate Video", type="primary", use_container_width=True):
            
            with st.spinner("Processing video... (Video rendering relies on CPU, please be patient)"):
                try:
                    final_video_path = process_video(
                        video_path=video_path,
                        start_time=start_time,
                        end_time=end_time,
                        aspect_ratio=aspect_ratio,
                        speed=speed,
                        reverse=reverse_toggle,
                        keep_audio_forward=keep_audio_forward, 
                        audio_file=uploaded_audio,
                        audio_mode=audio_type,
                        bg_start=bg_start,
                        bg_end=bg_end,
                        mix_audio=mix_audio,
                        bg_volume=bg_volume,
                        watermark_file=uploaded_watermark,
                        wm_pos=wm_pos,
                        wm_size=wm_size,
                        wm_opacity=wm_opacity
                    )
                    
                    st.success("✅ Video successfully processed!")
                    st.video(final_video_path)
                    
                    with open(final_video_path, "rb") as file:
                        st.download_button(
                            label="⬇️ Download Final Video",
                            data=file,
                            file_name="final_cut.mp4",
                            mime="video/mp4",
                            use_container_width=True
                        )
                except Exception as e:
                    st.error(f"An error occurred during rendering: {e}")
        
        clip.close()

if __name__ == "__main__":
    main()