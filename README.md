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
├── face_detector.py
├── thumbnail_generator.py
├── requirements.txt
├── .gitignore
└── README.md
```

## 🚀 Getting Started

### Prerequisites

- Python 3.10+
- Node.js and npm
- Gemini API key
- OpenAI API key

### 1. Clone the repository

```bash
git clone https://github.com/veerabhadrareddy31-lab/ThumbCraft.git
cd ThumbCraft
```

### 2. Set up the backend

```bash
python -m venv venv
```

Activate the environment:

**Windows**
```powershell
venv\Scripts\activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

### 3. Configure environment variables

Create `backend/.env` and add your API credentials:

```env
GEMINI_API_KEY=your_gemini_api_key
GEMINI_MODEL=your_gemini_model
OPENAI_API_KEY=your_openai_api_key
```

Keep API keys private. Never commit your `.env` file.

### 4. Start the backend

```bash
cd backend
python -m uvicorn main:app --reload --port 8000
```

### 5. Set up the frontend

Open another terminal:

```bash
cd frontend
npm install
npm run dev
```

Open **http://localhost:3000** in your browser.

## 🔐 Security

- API credentials are stored in environment variables.
- Environment files and generated media are excluded through `.gitignore`.
- Never expose API keys in source code or public repositories.

## 🧭 Project Status

ThumbCraft is an actively developed project. Features and workflows may evolve as development continues.

## 👨‍💻 Author

**Veera Bhadra**

- GitHub: [@veerabhadrareddy31-lab](https://github.com/veerabhadrareddy31-lab)

---

*Built to make finding and creating compelling YouTube thumbnails easier with AI.*
