import os
import json
from pathlib import Path

from dotenv import load_dotenv
from google import genai
from google.genai import types


# ============================================================
# THUMBCRAFT GEMINI ENGINE
# ============================================================

load_dotenv()

API_KEY = os.getenv("GEMINI_API_KEY")

if not API_KEY:
    raise RuntimeError(
        "GEMINI_API_KEY not found in .env"
    )


# ============================================================
# MODEL
# ============================================================

MODEL_NAME = os.getenv(
    "GEMINI_MODEL",
    "gemini-3.5-flash-lite"
)


client = genai.Client(
    api_key=API_KEY
)


# ============================================================
# IMAGE HELPERS
# ============================================================

def get_mime_type(image_path: str) -> str:

    suffix = Path(image_path).suffix.lower()

    mapping = {
        ".jpg": "image/jpeg",
        ".jpeg": "image/jpeg",
        ".png": "image/png",
        ".webp": "image/webp",
    }

    return mapping.get(
        suffix,
        "image/jpeg"
    )


def load_image(image_path: str):

    path = Path(image_path)

    if not path.exists():
        raise FileNotFoundError(
            f"Image not found: {image_path}"
        )

    return types.Part.from_bytes(
        data=path.read_bytes(),
        mime_type=get_mime_type(
            str(path)
        )
    )


# ============================================================
# DEFAULT ANALYSIS
# ============================================================

def empty_analysis(reason=""):

    return {
        "thumbnail_score": 0,
        "is_strong_candidate": False,

        "subject": "",
        "subject_type": "creator",

        "emotion": "",
        "desired_expression": "",

        "visual_story": "",
        "thumbnail_hook": "",

        "composition": "",
        "subject_position": "right",

        "headline": "WATCH THIS",
        "headline_lines": [
            "WATCH",
            "THIS"
        ],

        "supporting_text": "",

        "text_position": "left",

        "recommended_colors": [
            "yellow",
            "red",
            "white"
        ],

        "background_treatment": "",

        "background_elements": [],

        "visual_hooks": [],

        "use_arrow": False,
        "use_circle": False,
        "use_badge": False,

        "badge_text": "",

        "creator_pose": "",
        "creator_gesture": "",

        "face_expression": "",

        "lighting": "",

        "depth_effect": "",

        "text_style": "",

        "design_direction": "",

        "reason": reason
    }


# ============================================================
# ANALYZE ONE FRAME
# ============================================================

def analyze_thumbnail_frame(
    image_path: str,
    video_title: str = ""
):

    image_part = load_image(
        image_path
    )


    # ========================================================
    # THUMBNAIL DESIGN INTELLIGENCE PROMPT
    # ========================================================

    prompt = f"""
You are the lead creative director for a professional
high-CTR YouTube thumbnail generation system called ThumbCraft.

Your job is NOT to simply select a video frame.

Your job is to understand the video topic and create a
professional creator-style YouTube thumbnail concept.

============================================================
VIDEO
============================================================

Video title:

{video_title}

============================================================
REFERENCE THUMBNAIL STYLE
============================================================

The desired style is a modern high-energy YouTube creator
thumbnail.

Think:

- large expressive creator
- strong facial emotion
- bold typography
- 2-4 short text lines
- bright contrasting colors
- thick outlines
- shadows
- glow
- arrows
- circles
- badges
- topic-specific visual objects
- dramatic lighting
- depth
- strong visual hierarchy
- curiosity
- professional composition
- mobile readability

DO NOT create a minimal black UI-style thumbnail.

DO NOT simply place the original video frame on a background.

DO NOT use generic "WATCH THIS" text unless absolutely necessary.

============================================================
IMPORTANT CREATOR RULE
============================================================

The person in the supplied frame is the recurring creator.

The final thumbnail will later use an AI-generated NEW pose
and NEW facial expression of this same creator.

Therefore, analyze the creator and recommend:

- desired facial expression
- body pose
- hand gesture
- direction of gaze
- creator position
- emotional intensity

Examples:

"surprised + excited, pointing toward money"

"confident, holding laptop and looking toward headline"

"shocked expression, pointing at huge number"

"excited expression, one hand raised"

Do NOT merely describe the existing frame.

Recommend a NEW thumbnail pose.

============================================================
10 CORE THUMBNAIL RULES
============================================================

1. Big, bold, highly readable text.
   The topic should be understandable within one second.

2. Headline should normally contain 2-4 short lines.

3. Use bright contrasting colors such as:
   cyan, yellow, red, green, pink, white.

4. Creator/person should be large and prominent on one side.

5. Background should contain topic-specific graphics,
   patterns, icons or visual elements.

6. Text must have strong separation using:
   thick outline, shadow and/or glow.

7. Use arrows, circles, icons or badges when they strengthen
   the visual story.

8. Facial emotion is extremely important.

9. Overall style must feel like a professional
   YouTube creator thumbnail.

10. Headline + creator + visual hook must tell one story.

============================================================
THUMBNAIL COMPOSITION
============================================================

Choose the best composition automatically.

Possible layouts:

- creator right / text left
- creator left / text right
- creator center / text around subject

Prefer creator right when the left side has enough negative
space for a large headline.

The creator should occupy approximately 35-50% of the canvas.

The headline should occupy approximately 25-40%.

Never put important text over the creator's face.

============================================================
HEADLINE
============================================================

Create a high-CTR headline based on the video topic.

Rules:

- 2-5 words ideally
- maximum 4 visual lines
- short
- powerful
- curiosity-driven
- emotionally strong
- understandable without watching the video
- avoid boring repetition of the full video title

For example:

Video:
"Laziest Ways to Make Money as a Student"

Possible headline:

"LAZIEST
WAYS TO
MAKE MONEY"

or:

"EASY
STUDENT
MONEY"

Choose the strongest option.

Return headline as both:

headline:
single string

headline_lines:
array containing each visual line

============================================================
VISUAL HOOK
============================================================

Identify 2-5 visual elements that communicate the topic.

Examples:

money:
- cash
- coins
- dollar bills
- wallet

student:
- laptop
- books
- backpack
- phone
- desk

AI:
- robot
- glowing interface
- AI chip
- futuristic screen

fitness:
- dumbbells
- muscles
- energy effects

Do NOT add random decorative objects.

Every visual element must support the video topic.

============================================================
BACKGROUND
============================================================

Design a dynamic YouTube thumbnail background.

Do NOT simply reuse the original frame.

Recommend:

- background concept
- background elements
- gradients
- patterns
- glow
- depth
- lighting

The background must support the creator and headline.

============================================================
COLORS
============================================================

Recommend 3-5 colors.

Use high-contrast combinations.

Examples:

money:
green + yellow + red + white

gaming:
purple + cyan + pink

fitness:
red + yellow + black + white

technology:
cyan + blue + purple + white

============================================================
GRAPHIC ELEMENTS
============================================================

Decide whether to use:

- arrow
- circle
- badge
- glow
- burst
- highlight

Use only what strengthens the story.

============================================================
CREATOR
============================================================

Recommend:

emotion:
exact facial emotion

desired_expression:
what the generated face should look like

creator_pose:
new body pose

creator_gesture:
new hand gesture

subject_position:
left / right / center

gaze_direction:
left / right / camera

============================================================
LIGHTING
============================================================

Recommend cinematic creator-thumbnail lighting.

Examples:

- rim light
- warm key light
- colorful edge glow
- high contrast face lighting
- dramatic separation from background

============================================================
SCORING
============================================================

Score the FRAME'S suitability as a source/reference
for generating the final thumbnail.

Consider:

- creator visibility
- face quality
- identity consistency
- body visibility
- background usefulness
- topic relevance
- composition potential

IMPORTANT:

A frame does NOT need to already look like a finished
thumbnail.

A normal talking-head frame can still score highly if
the creator is clearly visible and can be used as a
reference for generating a new pose.

============================================================
RETURN FORMAT
============================================================

Return ONLY valid JSON.

Do not use markdown.

Schema:

{{
  "thumbnail_score": 0,
  "is_strong_candidate": true,

  "subject": "",
  "subject_type": "creator",

  "emotion": "",
  "desired_expression": "",

  "visual_story": "",
  "thumbnail_hook": "",

  "composition": "",
  "subject_position": "",

  "headline": "",
  "headline_lines": [],

  "supporting_text": "",

  "text_position": "",

  "recommended_colors": [],

  "background_treatment": "",
  "background_elements": [],

  "visual_hooks": [],

  "use_arrow": false,
  "use_circle": false,
  "use_badge": false,

  "badge_text": "",

  "creator_pose": "",
  "creator_gesture": "",

  "face_expression": "",

  "gaze_direction": "",

  "lighting": "",
  "depth_effect": "",

  "text_style": "",

  "design_direction": "",

  "reason": ""
}}

Rules:

thumbnail_score:
integer 0-100

is_strong_candidate:
boolean

headline_lines:
2-4 short lines

recommended_colors:
3-5 colors

visual_hooks:
2-5 elements

background_elements:
2-6 elements

use_arrow:
boolean

use_circle:
boolean

use_badge:
boolean

All fields must be present.
"""


    # ========================================================
    # GEMINI REQUEST
    # ========================================================

    response = client.models.generate_content(
        model=MODEL_NAME,

        contents=[
            prompt,
            image_part
        ],

        config=types.GenerateContentConfig(

            response_mime_type="application/json",

            response_schema={
                "type": "OBJECT",

                "properties": {

                    "thumbnail_score": {
                        "type": "INTEGER"
                    },

                    "is_strong_candidate": {
                        "type": "BOOLEAN"
                    },

                    "subject": {
                        "type": "STRING"
                    },

                    "subject_type": {
                        "type": "STRING"
                    },

                    "emotion": {
                        "type": "STRING"
                    },

                    "desired_expression": {
                        "type": "STRING"
                    },

                    "visual_story": {
                        "type": "STRING"
                    },

                    "thumbnail_hook": {
                        "type": "STRING"
                    },

                    "composition": {
                        "type": "STRING"
                    },

                    "subject_position": {
                        "type": "STRING"
                    },

                    "headline": {
                        "type": "STRING"
                    },

                    "headline_lines": {
                        "type": "ARRAY",
                        "items": {
                            "type": "STRING"
                        }
                    },

                    "supporting_text": {
                        "type": "STRING"
                    },

                    "text_position": {
                        "type": "STRING"
                    },

                    "recommended_colors": {
                        "type": "ARRAY",
                        "items": {
                            "type": "STRING"
                        }
                    },

                    "background_treatment": {
                        "type": "STRING"
                    },

                    "background_elements": {
                        "type": "ARRAY",
                        "items": {
                            "type": "STRING"
                        }
                    },

                    "visual_hooks": {
                        "type": "ARRAY",
                        "items": {
                            "type": "STRING"
                        }
                    },

                    "use_arrow": {
                        "type": "BOOLEAN"
                    },

                    "use_circle": {
                        "type": "BOOLEAN"
                    },

                    "use_badge": {
                        "type": "BOOLEAN"
                    },

                    "badge_text": {
                        "type": "STRING"
                    },

                    "creator_pose": {
                        "type": "STRING"
                    },

                    "creator_gesture": {
                        "type": "STRING"
                    },

                    "face_expression": {
                        "type": "STRING"
                    },

                    "gaze_direction": {
                        "type": "STRING"
                    },

                    "lighting": {
                        "type": "STRING"
                    },

                    "depth_effect": {
                        "type": "STRING"
                    },

                    "text_style": {
                        "type": "STRING"
                    },

                    "design_direction": {
                        "type": "STRING"
                    },

                    "reason": {
                        "type": "STRING"
                    }
                },

                "required": [
                    "thumbnail_score",
                    "is_strong_candidate",
                    "subject",
                    "subject_type",
                    "emotion",
                    "desired_expression",
                    "visual_story",
                    "thumbnail_hook",
                    "composition",
                    "subject_position",
                    "headline",
                    "headline_lines",
                    "supporting_text",
                    "text_position",
                    "recommended_colors",
                    "background_treatment",
                    "background_elements",
                    "visual_hooks",
                    "use_arrow",
                    "use_circle",
                    "use_badge",
                    "badge_text",
                    "creator_pose",
                    "creator_gesture",
                    "face_expression",
                    "gaze_direction",
                    "lighting",
                    "depth_effect",
                    "text_style",
                    "design_direction",
                    "reason"
                ]
            }
        )
    )


    # ========================================================
    # PARSE RESPONSE
    # ========================================================

    text = (
        response.text or ""
    ).strip()


    # Remove accidental markdown
    if text.startswith("```"):

        text = text.replace(
            "```json",
            ""
        )

        text = text.replace(
            "```",
            ""
        )

        text = text.strip()


    try:

        result = json.loads(text)

        # Make sure old fields remain compatible
        defaults = empty_analysis()

        for key, value in defaults.items():

            if key not in result:
                result[key] = value


        return result


    except json.JSONDecodeError:

        print(
            "❌ Gemini returned invalid JSON."
        )

        print(
            "Raw response:",
            text
        )

        fallback = empty_analysis(
            "Invalid JSON from Gemini."
        )

        fallback["raw_response"] = text

        return fallback


# ============================================================
# ANALYZE MULTIPLE FRAMES
# ============================================================

def analyze_frames(
    frames,
    video_title: str = ""
):

    results = []


    for index, frame in enumerate(
        frames
    ):

        if isinstance(
            frame,
            dict
        ):

            image_path = frame.get(
                "path"
            )

            original_score = frame.get(
                "score"
            )

            frame_number = frame.get(
                "index",
                index + 1
            )

        else:

            image_path = str(frame)

            original_score = None

            frame_number = index + 1


        if not image_path:
            continue


        try:

            print(
                f"🤖 Gemini analyzing "
                f"frame {frame_number}..."
            )


            analysis = analyze_thumbnail_frame(
                image_path=image_path,
                video_title=video_title
            )


            results.append({

                "frame_number": frame_number,

                "path": image_path,

                "opencv_score": original_score,

                "gemini": analysis

            })


            print(
                f"   Gemini score: "
                f"{analysis.get('thumbnail_score', 0)}/100"
            )

            print(
                f"   Headline: "
                f"{analysis.get('headline', '')}"
            )

            print(
                f"   Emotion: "
                f"{analysis.get('desired_expression', '')}"
            )

            print(
                f"   Position: "
                f"{analysis.get('subject_position', '')}"
            )


        except Exception as error:

            print(
                f"❌ Gemini failed for "
                f"frame {frame_number}: "
                f"{error}"
            )


            results.append({

                "frame_number": frame_number,

                "path": image_path,

                "opencv_score": original_score,

                "gemini": empty_analysis(
                    str(error)
                )

            })


    return results


# ============================================================
# BEST FRAME
# ============================================================

def select_best_frame(
    analyses
):

    if not analyses:
        return None


    def score(item):

        try:

            gemini_score = float(
                item.get(
                    "gemini",
                    {}
                ).get(
                    "thumbnail_score",
                    0
                )
            )

            opencv_score = float(
                item.get(
                    "opencv_score",
                    0
                ) or 0
            )

            # Gemini is primary.
            # OpenCV gives a small tie-breaker.
            return (
                gemini_score * 0.85
                +
                opencv_score * 0.15
            )

        except (
            TypeError,
            ValueError
        ):

            return 0


    analyses.sort(
        key=score,
        reverse=True
    )


    return analyses[0]


# ============================================================
# COMPLETE PIPELINE
# ============================================================

def generate_thumbnail_intelligence(
    frames,
    video_title: str = ""
):

    print("")
    print("=" * 60)
    print("🤖 GEMINI THUMBNAIL INTELLIGENCE")
    print("=" * 60)


    analyses = analyze_frames(
        frames=frames,
        video_title=video_title
    )


    best_frame = select_best_frame(
        analyses
    )


    print("")
    print("🏆 BEST FRAME")


    if best_frame:

        gemini = best_frame.get(
            "gemini",
            {}
        )


        print(
            "Frame:",
            best_frame.get(
                "frame_number"
            )
        )


        print(
            "Gemini Score:",
            gemini.get(
                "thumbnail_score",
                0
            ),
            "/100"
        )


        print(
            "Headline:",
            gemini.get(
                "headline",
                ""
            )
        )


        print(
            "Expression:",
            gemini.get(
                "desired_expression",
                ""
            )
        )


        print(
            "Creator Position:",
            gemini.get(
                "subject_position",
                ""
            )
        )


        print(
            "Visual Hook:",
            gemini.get(
                "thumbnail_hook",
                ""
            )
        )


        print(
            "Colors:",
            gemini.get(
                "recommended_colors",
                []
            )
        )


    else:

        print(
            "❌ No suitable frame found."
        )


    print("=" * 60)


    return {

        "best_frame": best_frame,

        "analyses": analyses

    }


# ============================================================
# TEST
# ============================================================

if __name__ == "__main__":

    print(
        "=" * 60
    )

    print(
        "🧠 THUMBCRAFT GEMINI ENGINE"
    )

    print(
        "=" * 60
    )

    print(
        "Model:",
        MODEL_NAME
    )

    print(
        "API key detected:",
        bool(API_KEY)
    )

    print(
        "Mode:",
        "High-CTR Creator Thumbnail Intelligence"
    )

    print(
        "✅ Gemini engine ready."
    )