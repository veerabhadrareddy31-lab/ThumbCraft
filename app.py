import streamlit as st
import cv2
import os

from frame_scorer import calculate_frame_score
from face_detector import calculate_face_score
from thumbnail_generator import create_thumbnail


# =====================================================
# PAGE CONFIG
# =====================================================

st.set_page_config(
    page_title="AI Thumbnail Generator",
    page_icon="🎨",
    layout="wide"
)


# =====================================================
# HEADER
# =====================================================

st.title("🎨 AI Thumbnail Generator")

st.write(
    "Turn your video into professional, "
    "scroll-stopping YouTube thumbnails."
)

st.divider()


# =====================================================
# UPLOAD VIDEO
# =====================================================

uploaded_file = st.file_uploader(
    "📤 Upload your video",
    type=["mp4", "mov", "webm"]
)


# =====================================================
# MAIN APP
# =====================================================

if uploaded_file is not None:

    # Create folders
    os.makedirs("uploads", exist_ok=True)
    os.makedirs("frames", exist_ok=True)

    # Save video
    video_path = os.path.join(
        "uploads",
        uploaded_file.name
    )

    with open(video_path, "wb") as file:
        file.write(uploaded_file.getbuffer())

    st.success("✅ Video uploaded successfully!")

    # File information
    file_size = uploaded_file.size / (1024 * 1024)

    st.write(f"**File name:** {uploaded_file.name}")
    st.write(f"**File size:** {file_size:.2f} MB")

    # =================================================
    # OPEN VIDEO
    # =================================================

    cap = cv2.VideoCapture(video_path)

    total_frames = int(
        cap.get(cv2.CAP_PROP_FRAME_COUNT)
    )

    fps = cap.get(
        cv2.CAP_PROP_FPS
    )

    if fps > 0:
        duration = total_frames / fps
    else:
        duration = 0

    st.write(
        f"**Video duration:** {duration:.2f} seconds"
    )

    st.write(
        f"**Total frames:** {total_frames}"
    )

    # =================================================
    # FRAME ANALYSIS
    # =================================================

    if total_frames > 0:

        st.divider()

        st.subheader("🎬 Video Frame Analysis")

        st.write(
            "Analyzing important moments from your video..."
        )

        # Five sample positions
        positions = [
            0.10,
            0.30,
            0.50,
            0.70,
            0.90
        ]

        frame_results = []

        cols = st.columns(5)

        # =================================================
        # LOOP THROUGH FRAMES
        # =================================================

        for i, position in enumerate(positions):

            frame_number = int(
                total_frames * position
            )

            cap.set(
                cv2.CAP_PROP_POS_FRAMES,
                frame_number
            )

            success, frame = cap.read()

            if not success:
                continue

            # ---------------------------------------------
            # VISUAL SCORE
            # ---------------------------------------------

            visual_score = calculate_frame_score(
                frame
            )

            # ---------------------------------------------
            # FACE SCORE
            # ---------------------------------------------

            face_score, face_count = calculate_face_score(
                frame
            )

            # ---------------------------------------------
            # FINAL SCORE
            # ---------------------------------------------

            final_score = (
                visual_score * 0.70
                + face_score * 0.30
            )

            final_score = round(
                final_score,
                2
            )

            # ---------------------------------------------
            # RGB IMAGE
            # ---------------------------------------------

            frame_rgb = cv2.cvtColor(
                frame,
                cv2.COLOR_BGR2RGB
            )

            # ---------------------------------------------
            # SAVE FRAME
            # ---------------------------------------------

            frame_path = os.path.join(
                "frames",
                f"frame_{i + 1}.jpg"
            )

            cv2.imwrite(
                frame_path,
                frame
            )

            # ---------------------------------------------
            # SAVE RESULT
            # ---------------------------------------------

            frame_results.append(
                {
                    "number": i + 1,
                    "score": final_score,
                    "visual_score": visual_score,
                    "face_score": face_score,
                    "face_count": face_count,
                    "image": frame_rgb,
                    "path": frame_path
                }
            )

            # ---------------------------------------------
            # DISPLAY FRAME
            # ---------------------------------------------

            with cols[i]:

                st.image(
                    frame_rgb,
                    caption=(
                        f"Frame {i + 1}\n"
                        f"Score: {final_score}"
                    ),
                    use_container_width=True
                )

                st.caption(
                    f"👤 Faces: {face_count}"
                )

        cap.release()

        # =================================================
        # FIND BEST FRAME
        # =================================================

        if len(frame_results) > 0:

            best_frame = max(
                frame_results,
                key=lambda x: x["score"]
            )

            st.divider()

            st.subheader(
                "🏆 Best Thumbnail Frame"
            )

            # Best frame
            st.image(
                best_frame["image"],
                caption=(
                    f"⭐ Frame {best_frame['number']} "
                    f"| Final Score: "
                    f"{best_frame['score']}"
                ),
                use_container_width=True
            )

            st.success(
                f"🎯 Frame {best_frame['number']} "
                f"selected as the strongest thumbnail frame!"
            )

            # =================================================
            # SCORE INFORMATION
            # =================================================

            st.subheader("📊 Frame Analysis")

            col1, col2, col3 = st.columns(3)

            with col1:

                st.metric(
                    "Visual Score",
                    f"{best_frame['visual_score']:.1f}"
                )

            with col2:

                st.metric(
                    "Face Score",
                    f"{best_frame['face_score']:.1f}"
                )

            with col3:

                st.metric(
                    "Faces Detected",
                    best_frame["face_count"]
                )

            # =================================================
            # THUMBNAIL GENERATOR
            # =================================================

            st.divider()

            st.subheader(
                "🎨 Generate Your Thumbnail"
            )

            st.write(
                "Add a short, bold title for your thumbnail."
            )

            thumbnail_title = st.text_input(
                "✍️ Thumbnail Title",
                value="THIS CHANGED EVERYTHING!",
                max_chars=50
            )

            generate = st.button(
                "✨ Generate Thumbnail",
                use_container_width=True
            )

            # =================================================
            # GENERATE
            # =================================================

            if generate:

                if thumbnail_title.strip() == "":

                    st.warning(
                        "⚠️ Please enter a thumbnail title."
                    )

                else:

                    output_path = os.path.join(
                        "frames",
                        "final_thumbnail.jpg"
                    )

                    try:

                        create_thumbnail(
                            best_frame["path"],
                            output_path,
                            thumbnail_title
                        )

                        st.success(
                            "🎉 Professional thumbnail generated!"
                        )

                        st.subheader(
                            "🔥 Your Generated Thumbnail"
                        )

                        st.image(
                            output_path,
                            caption="1280 × 720 YouTube Thumbnail",
                            use_container_width=True
                        )

                        # -------------------------------------
                        # DOWNLOAD
                        # -------------------------------------

                        with open(
                            output_path,
                            "rb"
                        ) as file:

                            thumbnail_data = file.read()

                        st.download_button(
                            label="⬇️ Download Thumbnail",
                            data=thumbnail_data,
                            file_name="youtube_thumbnail.jpg",
                            mime="image/jpeg",
                            use_container_width=True
                        )

                    except Exception as error:

                        st.error(
                            "❌ Thumbnail generation failed."
                        )

                        st.code(
                            str(error)
                        )

        else:

            st.warning(
                "⚠️ No usable frames were found."
            )

    else:

        st.error(
            "❌ Could not read this video."
        )