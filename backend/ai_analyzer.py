import os
import json
from pathlib import Path

from dotenv import load_dotenv
from google import genai
from google.genai import types


# =====================================================
# ENVIRONMENT
# =====================================================

load_dotenv()

API_KEY = os.getenv("GEMINI_API_KEY")

if not API_KEY:
    raise RuntimeError(
        "GEMINI_API_KEY is missing. "
        "Add it to backend/.env"
    )


# =====================================================
# GEMINI CLIENT
# =====================================================

client = genai.Client(
    api_key=API_KEY
)

# IMPORTANT:
# Read model from .env instead of hardcoding old model.
MODEL = os.getenv(
    "GEMINI_MODEL",
    "gemini-3.5-flash-lite"
)


# =====================================================
# ANALYZE ONE FRAME
# =====================================================

def analyze_frame(
    image_path: str,
    video_title: str = ""
):

    path = Path(image_path)

    if not path.exists():
        raise FileNotFoundError(
            f"Frame not found: {image_path}"
        )

    image_bytes = path.read_bytes()

    prompt = f"""
You are an expert YouTube thumbnail strategist
working for an AI thumbnail generation application
called ThumbCraft.

VIDEO TOPIC:
{video_title or "Unknown YouTube video"}

Analyze this video frame.

IMPORTANT:
This frame is ONLY a reference frame for understanding
the creator, topic, subject and visual context.

The final thumbnail will NOT simply copy this frame.
A separate image-generation model will create a new
thumbnail-specific pose, facial expression and composition.

Evaluate:

- Main subject strength
- Facial/emotional impact
- Visual clarity
- Composition
- Contrast
- Curiosity
- Available text space
- Thumbnail potential

Then create a thumbnail strategy that follows these rules:

1. Big bold highly readable headline.
2. Headline should usually be 2-4 short words.
3. Creator should be large and prominent.
4. Creator's face must remain highly visible.
5. Create a new thumbnail-specific pose/expression.
6. Use an expressive emotion appropriate to the topic.
7. Use a dynamic topic-related background.
8. Use strong colors and contrast.
9. Use thick text outlines, shadows and glow where useful.
10. Use arrows, circles, icons, badges or contextual graphics
    only when they strengthen the visual story.
11. Headline + creator + visual hook must communicate ONE story.
12. The result must feel like a premium high-energy
    YouTube creator thumbnail, NOT a minimal SaaS advertisement.

For this video, provide:

- A short curiosity-driven headline.
- Supporting text if useful.
- Desired facial emotion.
- Visual story.
- Composition.
- Color recommendations.
- Background treatment.
- Design direction.

Do NOT use generic headlines such as:
"WATCH THIS"
"YOU NEED THIS"
"DO THIS"

The headline must be related to the actual video topic.

Return ONLY valid JSON.

Use exactly this structure:

{{
  "subject_strength": 0,
  "emotional_impact": 0,
  "visual_clarity": 0,
  "composition": 0,
  "contrast": 0,
  "curiosity": 0,
  "text_space": 0,
  "overall_score": 0,

  "main_subject": "",
  "why_it_works": "",
  "biggest_weakness": "",

  "headline": "",
  "supporting_text": "",
  "emotion": "",
  "visual_story": "",
  "composition_direction": "",
  "recommended_colors": [],
  "background_treatment": "",
  "design_direction": ""
}}
"""

    response = client.models.generate_content(

        model=MODEL,

        contents=[

            types.Part.from_text(
                text=prompt
            ),

            types.Part.from_bytes(
                data=image_bytes,
                mime_type="image/jpeg"
            )
        ],

        config=types.GenerateContentConfig(
            temperature=0.4
        )
    )

    text = (
        response.text or ""
    ).strip()

    if not text:
        raise ValueError(
            "Gemini returned an empty response."
        )

    # Remove markdown JSON fences
    if text.startswith("```"):

        text = (
            text
            .replace("```json", "")
            .replace("```", "")
            .strip()
        )

    try:

        result = json.loads(text)

    except json.JSONDecodeError:

        raise ValueError(
            "Gemini returned invalid JSON:\n"
            + text
        )

    return result


# =====================================================
# ANALYZE TOP FRAMES
# =====================================================

def analyze_top_frames(
    frames,
    video_title: str = ""
):

    results = []

    for frame in frames:

        print(
            f"🧠 AI analyzing "
            f"Frame {frame['index']}..."
        )

        try:

            analysis = analyze_frame(
                frame["path"],
                video_title
            )

            overall = analysis.get(
                "overall_score",
                0
            )

            try:

                overall = float(
                    overall
                )

            except (
                TypeError,
                ValueError
            ):

                overall = 0

            frame_result = {

                **frame,

                "ai_analysis": analysis

            }

            results.append(
                frame_result
            )

            print(
                f"✅ Frame "
                f"{frame['index']} "
                f"AI score: "
                f"{overall}"
            )

            print(
                f"   📝 Headline: "
                f"{analysis.get('headline', '')}"
            )

            print(
                f"   🎭 Emotion: "
                f"{analysis.get('emotion', '')}"
            )

        except Exception as error:

            print(
                f"❌ AI failed for "
                f"Frame "
                f"{frame['index']}: "
                f"{error}"
            )

            results.append({

                **frame,

                "ai_analysis": {

                    "overall_score": 0,

                    "subject_strength": 0,

                    "emotional_impact": 0,

                    "visual_clarity": 0,

                    "composition": 0,

                    "contrast": 0,

                    "curiosity": 0,

                    "text_space": 0,

                    "main_subject": "",

                    "why_it_works": "",

                    "biggest_weakness": "",

                    "headline": "",

                    "supporting_text": "",

                    "emotion": "",

                    "visual_story": "",

                    "composition_direction": "",

                    "recommended_colors": [],

                    "background_treatment": "",

                    "design_direction": "",

                    "error": str(error)
                }
            })

    # =================================================
    # SORT BY AI SCORE
    # =================================================

    def get_score(item):

        try:

            return float(
                item.get(
                    "ai_analysis",
                    {}
                ).get(
                    "overall_score",
                    0
                )
            )

        except (
            TypeError,
            ValueError
        ):

            return 0

    results.sort(
        key=get_score,
        reverse=True
    )

    # =================================================
    # AI RANK
    # =================================================

    for rank, frame in enumerate(
        results,
        start=1
    ):

        frame["ai_rank"] = rank

    return results