from fastapi import FastAPI, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, JSONResponse

from pathlib import Path
import shutil
import uuid
import traceback

from video_engine import extract_frames
from scoring_engine import calculate_frame_score
from ai_analyzer import analyze_top_frames

# NEW: OpenAI-powered thumbnail generator
from thumbnail_ai import generate_thumbnail


# =====================================================
# APP
# =====================================================

app = FastAPI(
    title="ThumbCraft API",
    version="1.0.0"
)


# =====================================================
# CORS
# =====================================================

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "http://127.0.0.1:3000",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# =====================================================
# DIRECTORIES
# =====================================================

BASE_DIR = Path(__file__).resolve().parent

UPLOAD_DIR = BASE_DIR / "uploads"
FRAME_DIR = BASE_DIR / "outputs" / "frames"
THUMBNAIL_DIR = BASE_DIR / "outputs" / "thumbnails"


UPLOAD_DIR.mkdir(
    parents=True,
    exist_ok=True
)

FRAME_DIR.mkdir(
    parents=True,
    exist_ok=True
)

THUMBNAIL_DIR.mkdir(
    parents=True,
    exist_ok=True
)


# =====================================================
# HOME
# =====================================================

@app.get("/")
def home():

    return {
        "status": "online",
        "message": "ThumbCraft API is running 🚀"
    }


# =====================================================
# UPLOAD + ANALYZE VIDEO
# =====================================================

@app.post("/api/upload")
async def upload_video(
    file: UploadFile = File(...)
):

    print("\n" + "=" * 60)
    print("🎬 NEW VIDEO UPLOAD")
    print("=" * 60)

    print(
        "📁 Filename:",
        file.filename
    )

    print(
        "📦 Content type:",
        file.content_type
    )


    # =================================================
    # SAVE VIDEO
    # =================================================

    extension = Path(
        file.filename or ""
    ).suffix.lower()

    if extension not in [
        ".mp4",
        ".mov",
        ".webm"
    ]:
        extension = ".mp4"


    video_name = (
        f"{uuid.uuid4().hex}"
        f"{extension}"
    )

    video_path = (
        UPLOAD_DIR / video_name
    )


    try:

        print("💾 Saving video...")

        with video_path.open("wb") as buffer:

            shutil.copyfileobj(
                file.file,
                buffer
            )

        print(
            "✅ Video saved successfully"
        )

    except Exception as error:

        print("\n❌ VIDEO SAVE ERROR")
        traceback.print_exc()

        return JSONResponse(
            status_code=500,
            content={
                "success": False,
                "message": "Could not save video.",
                "error": str(error)
            }
        )


    # =================================================
    # CREATE JOB
    # =================================================

    job_id = uuid.uuid4().hex

    job_dir = (
        FRAME_DIR / job_id
    )

    job_dir.mkdir(
        parents=True,
        exist_ok=True
    )

    print(
        "🆔 Job ID:",
        job_id
    )

    print(
        "📂 Frame directory:",
        job_dir
    )


    # =================================================
    # EXTRACT FRAMES
    # =================================================

    try:

        print("\n🎞️ STARTING FRAME EXTRACTION...")
        print("-" * 60)

        frames = extract_frames(
            video_path=str(video_path),
            output_dir=str(job_dir),
            number_of_frames=12
        )

        print("-" * 60)

        print(
            "✅ FRAME EXTRACTION COMPLETE"
        )

        print(
            "📸 Frames found:",
            len(frames)
        )

    except Exception as error:

        print("\n❌ FRAME EXTRACTION ERROR")
        traceback.print_exc()

        return JSONResponse(
            status_code=500,
            content={
                "success": False,
                "message": "Frame extraction failed.",
                "error": str(error)
            }
        )


    # =================================================
    # VERIFY FRAMES
    # =================================================

    valid_frames = []

    for frame in frames:

        frame_path = Path(
            frame["path"]
        )

        if frame_path.exists():

            valid_frames.append(
                frame
            )

        else:

            print(
                "⚠️ Missing frame:",
                frame_path
            )


    print(
        "📸 Valid frames:",
        len(valid_frames)
    )


    if not valid_frames:

        return JSONResponse(
            status_code=500,
            content={
                "success": False,
                "message": "No valid frames were found."
            }
        )


    # =================================================
    # OPENCV SCORING
    # =================================================

    scored_frames = []

    print("\n🧠 STARTING FRAME SCORING...")
    print("-" * 60)


    for frame in valid_frames:

        try:

            result = calculate_frame_score(
                frame["path"]
            )


            scored_frame = {

                "index": frame["index"],

                "timestamp": frame[
                    "timestamp"
                ],

                "path": frame["path"],

                "filename": Path(
                    frame["path"]
                ).name,

                "score": result[
                    "score"
                ],

                "sharpness": result[
                    "sharpness"
                ],

                "contrast": result[
                    "contrast"
                ],

                "brightness": result[
                    "brightness"
                ],

                "color": result[
                    "color"
                ],

                "visual_activity": result[
                    "visual_activity"
                ],

                "composition": result[
                    "composition"
                ]
            }


            scored_frames.append(
                scored_frame
            )


            print(
                f"Frame "
                f"{frame['index']:02d}"
                f" → "
                f"{result['score']}/100"
            )


        except Exception as error:

            print(
                f"⚠️ Frame "
                f"{frame['index']} "
                f"scoring failed:"
            )

            print(error)


    # =================================================
    # SORT OPENCV RESULTS
    # =================================================

    scored_frames.sort(
        key=lambda x: x["score"],
        reverse=True
    )


    for rank, frame in enumerate(
        scored_frames,
        start=1
    ):

        frame["opencv_rank"] = rank


    print("-" * 60)

    print(
        "✅ FRAME SCORING COMPLETE"
    )

    print(
        "📸 Frames scored:",
        len(scored_frames)
    )


    if not scored_frames:

        return JSONResponse(
            status_code=500,
            content={
                "success": False,
                "message": (
                    "Frame extraction worked, "
                    "but scoring returned zero frames."
                )
            }
        )


    # =================================================
    # SELECT TOP 3 FRAMES
    # =================================================

    top_three = scored_frames[:3]


    # =================================================
    # GEMINI ANALYSIS
    #
    # Gemini is still used for:
    # - understanding the video frame
    # - headline
    # - emotion
    # - composition
    # - visual story
    #
    # OpenAI will handle the FINAL thumbnail creation.
    # =================================================

    print("\n" + "=" * 60)
    print("🤖 GEMINI THUMBNAIL INTELLIGENCE")
    print("=" * 60)

    print(
        "Sending",
        len(top_three),
        "best frames to Gemini..."
    )


    try:

        ai_results = analyze_top_frames(
            top_three
        )

        print(
            "✅ GEMINI ANALYSIS COMPLETE"
        )


    except Exception as error:

        print(
            "\n❌ GEMINI ANALYSIS FAILED"
        )

        traceback.print_exc()

        ai_results = []

        for frame in top_three:

            frame["ai_analysis"] = {

                "overall_score": 0,

                "headline": "",

                "supporting_text": "",

                "emotion": "",

                "visual_story": "",

                "composition": "",

                "design_direction": "",

                "error": str(error)
            }

            frame["ai_rank"] = 0

            ai_results.append(
                frame
            )


    # =================================================
    # FINAL AI RESULTS
    # =================================================

    final_frames = []


    for frame in ai_results:

        ai = frame.get(
            "ai_analysis",
            {}
        )


        final_frames.append({

            "index": frame[
                "index"
            ],

            "timestamp": frame[
                "timestamp"
            ],

            "filename": frame[
                "filename"
            ],

            "opencv_score": frame[
                "score"
            ],

            "ai_score": ai.get(
                "overall_score",
                0
            ),

            "sharpness": frame[
                "sharpness"
            ],

            "contrast": frame[
                "contrast"
            ],

            "brightness": frame[
                "brightness"
            ],

            "color": frame[
                "color"
            ],

            "visual_activity": frame[
                "visual_activity"
            ],

            "composition": frame[
                "composition"
            ],

            "ai_analysis": ai,

            "rank": frame.get(
                "ai_rank",
                0
            ),

            "url": (
                f"/api/frames/"
                f"{job_id}/"
                f"{frame['filename']}"
            )
        })


    # =================================================
    # SORT AI RESULTS
    # =================================================

    final_frames.sort(
        key=lambda x: x.get(
            "ai_score",
            0
        ),
        reverse=True
    )


    # =================================================
    # BEST FRAME
    # =================================================

    best_frame = (
        final_frames[0]
        if final_frames
        else None
    )


    # =================================================
    # GENERATE FINAL THUMBNAIL
    # OPENAI
    # =================================================

    thumbnail_url = None
    thumbnail_path = None


    if best_frame:

        print("\n" + "=" * 60)
        print("🎨 GENERATING FINAL THUMBNAIL")
        print("=" * 60)


        source_frame_path = (
            FRAME_DIR
            / job_id
            / best_frame["filename"]
        )


        thumbnail_filename = (
            f"{job_id}.jpg"
        )


        thumbnail_path = (
            THUMBNAIL_DIR
            / thumbnail_filename
        )


        ai_analysis = (
            best_frame.get(
                "ai_analysis",
                {}
            )
        )


        # -------------------------------------------------
        # HEADLINE
        # -------------------------------------------------

        headline = ai_analysis.get(
            "headline",
            ""
        )


        if not headline:

            headline = (
                "GET RICH LAZY"
            )


        # -------------------------------------------------
        # SUPPORTING TEXT
        # -------------------------------------------------

        supporting_text = ai_analysis.get(
            "supporting_text",
            ""
        )


        # -------------------------------------------------
        # EMOTION
        # -------------------------------------------------

        emotion = ai_analysis.get(
            "emotion",
            "confident, surprised and excited"
        )


        if not emotion:

            emotion = (
                "confident, surprised "
                "and excited"
            )


        # -------------------------------------------------
        # VISUAL STORY
        # -------------------------------------------------

        visual_story = ai_analysis.get(
            "visual_story",
            ""
        )


        # -------------------------------------------------
        # COMPOSITION
        # -------------------------------------------------

        composition = ai_analysis.get(
            "composition",
            ""
        )


        # -------------------------------------------------
        # DESIGN DIRECTION
        # -------------------------------------------------

        design_direction = ai_analysis.get(
            "design_direction",
            ""
        )


        # -------------------------------------------------
        # COLORS
        # -------------------------------------------------

        recommended_colors = ai_analysis.get(
            "recommended_colors",
            []
        )


        # -------------------------------------------------
        # BACKGROUND
        # -------------------------------------------------

        background_treatment = ai_analysis.get(
            "background_treatment",
            ""
        )


        print(
            "🖼️ Reference frame:",
            source_frame_path
        )

        print(
            "📝 Headline:",
            headline
        )

        print(
            "🎭 Emotion:",
            emotion
        )

        print(
            "🎯 Visual story:",
            visual_story
        )


        # =================================================
        # OPENAI IMAGE GENERATION
        # =================================================

        try:

            print("")
            print(
                "🤖 Sending reference frame "
                "to OpenAI..."
            )


            result = generate_thumbnail(

                image_path=str(
                    source_frame_path
                ),

                output_path=str(
                    thumbnail_path
                ),

                video_title=(
                    file.filename or ""
                ),

                headline=headline,

                emotion=emotion,

                supporting_text=(
                    supporting_text
                ),

                visual_story=(
                    visual_story
                ),

                composition=(
                    composition
                ),

                recommended_colors=(
                    recommended_colors
                ),

                background_treatment=(
                    background_treatment
                ),

                design_direction=(
                    design_direction
                )
            )


            if result.get("success"):

                print(
                    "✅ FINAL THUMBNAIL GENERATED"
                )

                print(
                    "📁 Path:",
                    thumbnail_path
                )


                thumbnail_url = (
                    f"/api/thumbnails/"
                    f"{thumbnail_filename}"
                )


            else:

                print(
                    "❌ OpenAI thumbnail "
                    "generation returned failure"
                )


        except Exception as error:

            print(
                "\n❌ OPENAI THUMBNAIL "
                "GENERATION FAILED"
            )

            traceback.print_exc()

            thumbnail_url = None


    # =================================================
    # FINAL LOG
    # =================================================

    print("\n" + "=" * 60)
    print("🎉 THUMBCRAFT ANALYSIS COMPLETE")
    print("=" * 60)


    print(
        "📸 OpenCV frames:",
        len(scored_frames)
    )


    print(
        "🤖 AI analyzed:",
        len(final_frames)
    )


    if best_frame:

        print(
            "🏆 AI Best Frame:",
            best_frame["index"]
        )


        print(
            "⭐ AI Score:",
            best_frame["ai_score"]
        )


        print(
            "📝 Headline:",
            best_frame.get(
                "ai_analysis",
                {}
            ).get(
                "headline",
                ""
            )
        )


    print(
        "🎨 Thumbnail URL:",
        thumbnail_url
    )


    print("=" * 60)


    # =================================================
    # API RESPONSE
    # =================================================

    return {

        "success": True,

        "message": (
            "AI thumbnail analysis "
            "completed successfully."
        ),

        "job_id": job_id,

        "frame_count": len(
            scored_frames
        ),

        "ai_analyzed_count": len(
            final_frames
        ),

        "frames": final_frames,

        "top_frames": final_frames,

        "best_frame": best_frame,

        "thumbnail_url": thumbnail_url
    }


# =====================================================
# SERVE FRAME IMAGE
# =====================================================

@app.get(
    "/api/frames/{job_id}/{filename}"
)
def get_frame(
    job_id: str,
    filename: str
):

    frame_path = (
        FRAME_DIR
        / job_id
        / filename
    )


    if not frame_path.exists():

        return JSONResponse(
            status_code=404,
            content={
                "success": False,
                "message": "Frame not found."
            }
        )


    return FileResponse(
        path=frame_path,
        media_type="image/jpeg"
    )


# =====================================================
# SERVE GENERATED THUMBNAIL
# =====================================================

@app.get(
    "/api/thumbnails/{filename}"
)
def get_thumbnail(
    filename: str
):

    thumbnail_path = (
        THUMBNAIL_DIR
        / filename
    )


    if not thumbnail_path.exists():

        return JSONResponse(
            status_code=404,
            content={
                "success": False,
                "message": "Thumbnail not found."
            }
        )


    return FileResponse(
        path=thumbnail_path,
        media_type="image/jpeg"
    )