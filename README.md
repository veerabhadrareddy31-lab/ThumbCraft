# ThumbCraft — AI YouTube Thumbnail Studio

Turn your videos into thumbnail-ready moments with AI.

**ThumbCraft** is an AI-powered YouTube thumbnail studio that extracts frames from videos, evaluates visual quality, identifies compelling moments, and helps generate eye-catching thumbnails.

Built with Next.js, FastAPI, OpenCV, Google Gemini, and OpenAI.

---

## ✨ Features

- **Video Frame Extraction** — Extract meaningful frames from uploaded videos using OpenCV.
- **AI Frame Analysis** — Analyze video frames and identify promising thumbnail moments using Google Gemini.
- **Visual Scoring** — Evaluate frames to help surface visually compelling candidates.
- **AI Thumbnail Generation** — Generate thumbnails using OpenAI image generation.
- **Modern Web Interface** — Upload videos and explore generated results through a Next.js frontend.
- **Python Backend** — Handle video processing and AI workflows through FastAPI.

## 🛠️ Tech Stack

| Layer | Technologies |
|---|---|
| Frontend | Next.js, React, TypeScript |
| Styling | Tailwind CSS |
| Backend | Python, FastAPI |
| Computer Vision | OpenCV, NumPy, Pillow |
| Frame Analysis | Google Gemini |
| Image Generation | OpenAI |
| Prototype | Streamlit |

## 🏗️ Project Structure

```text
ThumbCraft/
│
├── backend/
│   ├── main.py
│   └── ...
│
├── frontend/
│   ├── src/
│   ├── public/
│   └── package.json
│
├── app.py
├── frame_scorer.py
