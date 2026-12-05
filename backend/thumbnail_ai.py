import os
import base64
from pathlib import Path

from dotenv import load_dotenv
from openai import OpenAI


# ============================================================
# CONFIG
# ============================================================

load_dotenv()

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

if not OPENAI_API_KEY:
    raise RuntimeError(
        "OPENAI_API_KEY not found in .env"
    )

client = OpenAI(
    api_key=OPENAI_API_KEY
)


# ============================================================
# MASTER THUMBNAIL PROMPT
# ============================================================

MASTER_PROMPT = """
Create an extremely high-CTR professional YouTube creator
thumbnail using the supplied reference image.

IMPORTANT:
Do NOT simply reproduce the supplied video frame.

Use the person in the supplied image as the same recurring
creator.

Preserve the creator's recognizable identity, face structure,
hair, skin tone and overall appearance.

BUT create a COMPLETELY NEW thumbnail-specific pose,
body position, hand gesture and facial expression.

The final result must look like a professionally designed
YouTube thumbnail created by an expert thumbnail designer.

It must NOT look like:
- a screenshot from the video
- a normal video frame
- a simple photo with text
- a minimalist SaaS advertisement
- a generic stock image


============================================================
10 CORE THUMBNAIL RULES
============================================================

1. BIG, BOLD, HIGHLY READABLE TEXT

The viewer must understand the topic within one second.

Use a short powerful headline.

Prefer 2-4 words.

Typography must be extremely large and readable on mobile.

Headline must be one of the biggest visual elements.


2. STRONG TEXT COMPOSITION

Use 2-4 short visual lines when appropriate.

Create clear hierarchy.

Never cover the creator's face.

Keep typography away from important facial features.

Use strong spacing and positioning.


3. BRIGHT CONTRASTING COLORS

Use high-energy colors such as:

yellow
cyan
red
green
pink
orange
white
electric blue

Choose colors based on the topic.

Use strong contrast between text and background.

Avoid dull low-energy colors.


4. LARGE CREATOR SUBJECT

The creator must be LARGE and visually dominant.

Prefer the creator on the RIGHT side.

The creator should occupy a major portion of the canvas.

Create a new thumbnail-specific pose.

Use a dynamic hand gesture when appropriate.

Make the creator feel intentionally composited.


5. DYNAMIC TOPIC-RELATED BACKGROUND

DO NOT use a plain black background.

DO NOT use a minimal background.

Create a dynamic background related to the video's topic.

Use appropriate:

gradients
lighting
patterns
shapes
icons
graphics
contextual objects
motion
perspective
glows
depth

The background must support the story without overpowering
the creator or headline.


6. STRONG OUTLINES, SHADOWS AND GLOW

Use strong outlines around important elements.

Use thick text shadows.

Use glow and rim lighting.

Create strong foreground/background separation.

Avoid flat design.


7. VISUAL HOOKS

Use topic-specific visual hooks when useful.

Examples:

arrows
circles
money
coins
cash
phone
laptop
student elements
apps
notifications
graphs
badges
UI elements
icons
symbols
highlight circles
motion lines

Every major element must support the story.

Do NOT add random decorations.


8. FACIAL EXPRESSION AND EMOTION

Do NOT preserve a boring neutral expression.

Create a new thumbnail-specific facial expression.

The expression must communicate:

{EMOTION}

Use:

eyes
eyebrows
mouth
head angle
body posture
hand gesture

to make the emotion obvious.

The creator should look energetic, expressive and believable.


9. PROFESSIONAL CREATOR THUMBNAIL STYLE

Use the visual language of premium YouTube creator thumbnails.

The result should have:

dramatic lighting
strong depth
high contrast
bold typography
large subject
clear focal point
professional color grading
dynamic composition

It must feel designed for high click-through potential.

NOT corporate.

NOT minimalist.


10. ONE CLEAR STORY

HEADLINE
+
CREATOR
+
FACIAL EXPRESSION
+
POSE
+
BACKGROUND
+
VISUAL HOOKS

must communicate ONE clear story.

The viewer should immediately understand what the video
is about and why they should click.

Create curiosity without making a misleading claim.


============================================================
COMPOSITION
============================================================

{COMPOSITION}

Preferred layout:

- creator large on the RIGHT
- headline large on the LEFT
- strong negative space behind headline
- creator's face completely visible
- dynamic hand gesture
- strong depth
- dramatic lighting
- topic-specific objects around the composition
- clear foreground and background separation

Do not overcrowd the image.


============================================================
VIDEO INFORMATION
============================================================

VIDEO TOPIC:
{VIDEO_TITLE}

VISUAL STORY:
{VISUAL_STORY}

DESIRED EMOTION:
{EMOTION}

HEADLINE:
{HEADLINE}

SUPPORTING TEXT:
{SUPPORTING_TEXT}

DESIGN DIRECTION:
{DESIGN_DIRECTION}


============================================================
TEXT RULES
============================================================

Headline must be:

- short
- bold
- readable
- accurate
- curiosity-driven
- highly visible

Do NOT automatically use generic phrases such as:

"WATCH THIS"
"DO THIS"
"YOU NEED THIS"

unless they genuinely fit the video.

For a topic such as:

"Laziest Ways to Make Money as a Student"

the concept should communicate ideas such as:

easy money
lazy income
student money
low-effort income

The supplied headline should remain the main text direction.


============================================================
FINAL VISUAL STYLE
============================================================

Create a polished high-energy 16:9 YouTube thumbnail.

Colorful.

Bold.

Dynamic.

Premium.

Cinematic.

High contrast.

Strong depth.

Strong facial expression.

Large creator.

Large headline.

Topic-specific visual hooks.

Professional creator-thumbnail aesthetic.

The final result should look like a thumbnail made by a
professional YouTube thumbnail designer.


============================================================
FINAL QUALITY CHECK
============================================================

Before generating the image, verify:

- recognizable creator
- large creator
- new pose
- new expression
- expressive face
- dynamic hand gesture
- readable headline
- 2-4 word headline when possible
- strong contrast
- colorful background
- topic-related background
- visual hooks
- arrows/circles/icons when useful
- strong outlines
- shadows
- glow
- depth
- clear focal point
- strong left/right composition
- one clear visual story
- professional YouTube creator aesthetic
- NOT a video screenshot
- NOT a minimalist design

Generate the final thumbnail.
"""


# ============================================================
# GENERATE THUMBNAIL
# ============================================================

def generate_thumbnail(
    image_path: str,
    output_path: str,
    video_title: str = "",
    headline: str = "",
    emotion: str = "",
    supporting_text: str = "",
    design_direction: str = "",
    visual_story: str = "",
    composition: str = "",
    **kwargs
):

    image_path = Path(image_path)
    output_path = Path(output_path)

    # --------------------------------------------------------
    # VERIFY REFERENCE
    # --------------------------------------------------------

    if not image_path.exists():
        raise FileNotFoundError(
            f"Reference image not found: {image_path}"
        )

    # --------------------------------------------------------
    # CREATE OUTPUT DIRECTORY
    # --------------------------------------------------------

    output_path.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    # --------------------------------------------------------
    # DEFAULT VALUES
    # --------------------------------------------------------

    final_video_title = (
        video_title
        or "YouTube video"
    )

    final_headline = (
        headline
        or "EASY MONEY"
    )

    final_emotion = (
        emotion
        or "confident, surprised and excited"
    )

    final_visual_story = (
        visual_story
        or
        "Create a clear visual story directly from the video topic."
    )

    final_composition = (
        composition
        or
        """
Large creator on the right side.
Large bold headline on the left side.
Strong negative space for typography.
Dynamic hand gesture.
Strong depth and lighting.
Topic-related visual elements.
Clear foreground and background separation.
"""
    )

    final_design_direction = (
        design_direction
        or
        "High-energy professional YouTube creator thumbnail."
    )

    final_supporting_text = (
        supporting_text
        or ""
    )

    # --------------------------------------------------------
    # BUILD PROMPT
    # --------------------------------------------------------

    prompt = MASTER_PROMPT.format(
        VIDEO_TITLE=final_video_title,

        VISUAL_STORY=final_visual_story,

        EMOTION=final_emotion,

        HEADLINE=final_headline,

        SUPPORTING_TEXT=final_supporting_text,

        DESIGN_DIRECTION=final_design_direction,

        COMPOSITION=final_composition
    )

    # --------------------------------------------------------
    # LOG
    # --------------------------------------------------------

    print("")
    print("=" * 60)
    print("🎨 OPENAI THUMBNAIL GENERATION")
    print("=" * 60)

    print(
        "🖼️ Reference:",
        image_path.name
    )

    print(
        "📝 Headline:",
        final_headline
    )

    print(
        "🎬 Topic:",
        final_video_title
    )

    print(
        "🎭 Emotion:",
        final_emotion
    )

    print(
        "🎯 Visual story:",
        final_visual_story
    )

    print(
        "📐 Composition:",
        final_composition
    )

    print("")
    print(
        "🤖 Sending reference frame to OpenAI..."
    )

    # ========================================================
    # OPEN REFERENCE IMAGE
    # ========================================================

    with open(
        image_path,
        "rb"
    ) as image_file:

        result = client.images.edit(
            model="gpt-image-1",

            image=image_file,

            prompt=prompt,

            size="1536x1024",

            quality="high"
        )

    # ========================================================
    # VERIFY OPENAI RESPONSE
    # ========================================================

    if not result.data:
        raise RuntimeError(
            "OpenAI returned no image."
        )

    image_data = result.data[0]

    if not image_data.b64_json:
        raise RuntimeError(
            "OpenAI returned no base64 image data."
        )

    # ========================================================
    # DECODE
    # ========================================================

    image_bytes = base64.b64decode(
        image_data.b64_json
    )

    # ========================================================
    # SAVE
    # ========================================================

    with open(
        output_path,
        "wb"
    ) as output_file:

        output_file.write(
            image_bytes
        )

    # ========================================================
    # SUCCESS
    # ========================================================

    print("")
    print(
        "✅ OPENAI THUMBNAIL GENERATED"
    )

    print(
        "📁 Path:",
        output_path
    )

    print(
        "📐 Generated size: 1536 × 1024"
    )

    print("=" * 60)

    return {
        "success": True,
        "path": str(output_path),
        "width": 1536,
        "height": 1024,
        "headline": final_headline
    }


# ============================================================
# TEST
# ============================================================

if __name__ == "__main__":

    print("=" * 60)
    print("🎨 THUMBCRAFT OPENAI THUMBNAIL ENGINE")
    print("=" * 60)

    print(
        "API key detected:",
        bool(OPENAI_API_KEY)
    )

    print(
        "Model: gpt-image-1"
    )

    print(
        "Mode:",
        "Creator + New Pose + New Expression"
    )

    print(
        "Style:",
        "High-CTR YouTube Creator Thumbnail"
    )

    print(
        "✅ OpenAI thumbnail engine ready."
    )