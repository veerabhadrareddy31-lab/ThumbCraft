"use client";

import { useRef, useState } from "react";

type AIAnalysis = {
  headline?: string;
  overall_score?: number;
  supporting_text?: string;
  error?: string;
  emotion?: string;
  visual_story?: string;
  composition?: string | number;
  design_direction?: string;
  recommended_colors?: string[];
  background_treatment?: string;
};

type Frame = {
  index: number;
  timestamp: number;
  filename: string;
  opencv_score: number;
  ai_score: number;
  rank: number;
  url: string;
  ai_analysis?: AIAnalysis;
};

type AnalysisResult = {
  success: boolean;
  message: string;
  job_id: string;
  frame_count: number;
  ai_analyzed_count: number;
  frames: Frame[];
  top_frames: Frame[];
  best_frame: Frame | null;
  thumbnail_url?: string;
  is_demo?: boolean;
};

const API_URL = "http://localhost:8000";

function formatCompositionValue(value: string | number | undefined) {
  if (value === undefined || value === null || value === "") return null;
  if (typeof value === "number" || /^\d+(\.\d+)?$/.test(String(value).trim())) {
    return `Composition Score: ${String(value).trim()}`;
  }
  return String(value);
}

function createDemoSvgDataUrl(title: string, badge: string, accent: string, bg: string) {
  const svg = `<svg xmlns="http://www.w3.org/2000/svg" width="1280" height="720" viewBox="0 0 1280 720">
    <defs>
      <linearGradient id="g" x1="0" y1="0" x2="1" y2="1">
        <stop offset="0%" stop-color="${bg}"/>
        <stop offset="100%" stop-color="#14111f"/>
      </linearGradient>
    </defs>
    <rect width="1280" height="720" fill="url(#g)"/>
    <circle cx="1010" cy="210" r="240" fill="${accent}" opacity="0.16"/>
    <circle cx="260" cy="560" r="220" fill="#a78bfa" opacity="0.12"/>
    <rect x="72" y="72" width="230" height="44" rx="22" fill="${accent}" opacity="0.22"/>
    <text x="187" y="101" fill="#f5f3ff" font-family="system-ui, -apple-system, sans-serif" font-size="18" font-weight="700" text-anchor="middle">${badge}</text>
    <text x="72" y="330" fill="#ffffff" font-family="system-ui, -apple-system, sans-serif" font-size="68" font-weight="800">${title}</text>
    <text x="72" y="405" fill="#c4b5fd" font-family="system-ui, -apple-system, sans-serif" font-size="28" font-weight="500">ThumbCraft MVP Prototype Preview · 1280×720</text>
  </svg>`;
  return `data:image/svg+xml;utf8,${encodeURIComponent(svg)}`;
}

const DEMO_ANALYSIS_RESULT: AnalysisResult = {
  success: true,
  is_demo: true,
  message: "Sample studio showcase loaded. Upload any video to run live OpenCV + AI analysis.",
  job_id: "demo-mvp-showcase-01",
  frame_count: 18,
  ai_analyzed_count: 4,
  thumbnail_url: undefined,
  best_frame: {
    index: 7,
    timestamp: 14,
    filename: "frame_007.jpg",
    opencv_score: 84.5,
    ai_score: 9.2,
    rank: 1,
    url: createDemoSvgDataUrl("BEST CAFE IN TOWN?", "TOP FRAME · RANK #1", "#8b5cf6", "#1e1633"),
    ai_analysis: {
      headline: "BEST CAFE IN TOWN?",
      supporting_text: "High-contrast visual focal point with clear subject separation and strong curiosity hook.",
      emotion: "Excited & Curious",
      composition: "Rule-of-thirds focal point on the right with clean negative space on the left for bold typography.",
      design_direction: "Pair bold condensed display type in warm cream/violet with a subtle dark vignette behind text for instant mobile readability.",
      recommended_colors: ["#8B5CF6", "#F5F3FF", "#18181B"],
      background_treatment: "Soft depth-of-field blur with subtle violet rim lighting.",
    },
  },
  top_frames: [
    {
      index: 7,
      timestamp: 14,
      filename: "frame_007.jpg",
      opencv_score: 84.5,
      ai_score: 9.2,
      rank: 1,
      url: createDemoSvgDataUrl("BEST CAFE IN TOWN?", "RANK #1", "#8b5cf6", "#1e1633"),
      ai_analysis: {
        headline: "BEST CAFE IN TOWN?",
        supporting_text: "High-contrast visual focal point with clear subject separation and strong curiosity hook.",
        emotion: "Excited & Curious",
        composition: "Rule-of-thirds focal point on the right with clean negative space on the left for bold typography.",
        design_direction: "Pair bold condensed display type in warm cream/violet with a subtle dark vignette behind text for instant mobile readability.",
        recommended_colors: ["#8B5CF6", "#F5F3FF", "#18181B"],
        background_treatment: "Soft depth-of-field blur with subtle violet rim lighting.",
      },
    },
    {
      index: 12,
      timestamp: 24,
      filename: "frame_012.jpg",
      opencv_score: 79.0,
      ai_score: 8.4,
      rank: 2,
      url: createDemoSvgDataUrl("HIDDEN GEM SPOT", "RANK #2", "#a78bfa", "#1b1929"),
      ai_analysis: {
        headline: "HIDDEN GEM SPOT",
        supporting_text: "Clean framing with balanced lighting and inviting atmosphere.",
        emotion: "Intrigued",
        composition: "Centered hero subject with uncluttered surroundings.",
        design_direction: "Use crisp white uppercase headline with a violet accent badge.",
        recommended_colors: ["#A78BFA", "#FFFFFF", "#121216"],
        background_treatment: "Warm contrast boost with gentle edge darkening.",
      },
    },
    {
      index: 4,
      timestamp: 8,
      filename: "frame_004.jpg",
      opencv_score: 74.2,
      ai_score: 7.8,
      rank: 3,
      url: createDemoSvgDataUrl("WORTH THE HYPE?", "RANK #3", "#7c3aed", "#171522"),
      ai_analysis: {
        headline: "WORTH THE HYPE?",
        supporting_text: "Strong motion energy and clear visual anchor.",
        emotion: "Playful & Direct",
        composition: "Dynamic diagonal balance with space for short question hook.",
        design_direction: "Keep headline under 4 words with high-contrast outline.",
        recommended_colors: ["#7C3AED", "#EDE9FE", "#0F0F14"],
        background_treatment: "Slight motion clarity boost with clean shadow depth.",
      },
    },
  ],
  frames: [],
};

function resolveMediaUrl(url: string) {
  if (!url) return "";
  if (url.startsWith("data:") || url.startsWith("http://") || url.startsWith("https://")) {
    return url;
  }
  return `${API_URL}${url}`;
}

function formatTime(seconds: number) {
  if (!Number.isFinite(seconds)) return "00:00";
  const mins = Math.floor(seconds / 60);
  const secs = Math.floor(seconds % 60);
  return `${String(mins).padStart(2, "0")}:${String(secs).padStart(2, "0")}`;
}

function formatSize(bytes: number) {
  if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(1)} KB`;
  return `${(bytes / (1024 * 1024)).toFixed(1)} MB`;
}

function Icon({
  name,
  size = 18,
}: {
  name: string;
  size?: number;
}) {
  const common = {
    width: size,
    height: size,
    viewBox: "0 0 24 24",
    fill: "none",
    stroke: "currentColor",
    strokeWidth: 1.7,
    strokeLinecap: "round" as const,
    strokeLinejoin: "round" as const,
    "aria-hidden": true as const,
  };

  switch (name) {
    case "spark":
      return <svg {...common}><path d="m12 3 1.9 5.8L20 11l-6.1 2.2L12 19l-1.9-5.8L4 11l6.1-2.2L12 3Z" /><path d="m19 14 1.1 2.9L23 18l-2.9 1.1L19 22l-1.1-2.9L15 18l2.9-1.1L19 14Z" /></svg>;
    case "upload":
      return <svg {...common}><path d="M12 16V4m-5 5 5-5 5 5" /><path d="M4 16v3a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2v-3" /></svg>;
    case "film":
      return <svg {...common}><rect x="3" y="4" width="18" height="16" rx="2" /><path d="M7 4v16M17 4v16M3 9h4m-4 6h4m10-6h4m-4 6h4" /></svg>;
    case "layers":
      return <svg {...common}><path d="m12 3 9 5-9 5-9-5 9-5Z" /><path d="m3 12 9 5 9-5M3 16l9 5 9-5" /></svg>;
    case "arrow":
      return <svg {...common}><path d="M5 12h14m-6-6 6 6-6 6" /></svg>;
    case "check":
      return <svg {...common}><path d="m5 12 4 4L19 6" /></svg>;
    case "download":
      return <svg {...common}><path d="M12 3v12m-5-5 5 5 5-5" /><path d="M4 17v3h16v-3" /></svg>;
    case "refresh":
      return <svg {...common}><path d="M20 7v5h-5M4 17v-5h5" /><path d="M5.6 9a7 7 0 0 1 11.7-2L20 12M4 12l2.7 5a7 7 0 0 0 11.7-2" /></svg>;
    case "clock":
      return <svg {...common}><circle cx="12" cy="12" r="9" /><path d="M12 7v5l3 2" /></svg>;
    case "image":
      return <svg {...common}><rect x="3" y="3" width="18" height="18" rx="2" /><circle cx="8.5" cy="8.5" r="1.5" /><path d="m21 15-5-5L5 21" /></svg>;
    default:
      return <svg {...common}><circle cx="12" cy="12" r="9" /></svg>;
  }
}

export default function Home() {
  const inputRef = useRef<HTMLInputElement>(null);

  const [file, setFile] = useState<File | null>(null);
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState<AnalysisResult | null>(null);
  const [selectedFrame, setSelectedFrame] = useState<Frame | null>(null);
  const [error, setError] = useState("");
  const [dragging, setDragging] = useState(false);

  function selectFile(selectedFile?: File) {
    if (!selectedFile) return;

    const isVideo =
      selectedFile.type.startsWith("video/") ||
      /\.(mp4|mov|webm|m4v|avi)$/i.test(selectedFile.name);

    if (!isVideo) {
      setError("Please choose a valid video file (MP4, MOV, WEBM or AVI).");
      return;
    }

    setError("");
    setResult(null);
    setSelectedFrame(null);
    setFile(selectedFile);
  }

  function handleFileChange(event: React.ChangeEvent<HTMLInputElement>) {
    selectFile(event.target.files?.[0]);
    event.target.value = "";
  }

  function handleDrop(event: React.DragEvent<HTMLDivElement>) {
    event.preventDefault();
    setDragging(false);
    selectFile(event.dataTransfer.files?.[0]);
  }

  function loadDemoSample() {
    setError("");
    setFile(null);
    setLoading(false);
    setResult(DEMO_ANALYSIS_RESULT);
    setSelectedFrame(DEMO_ANALYSIS_RESULT.best_frame);
  }

  async function handleUpload() {
    if (!file || loading) return;

    setLoading(true);
    setError("");
    setResult(null);
    setSelectedFrame(null);

    try {
      const formData = new FormData();
      formData.append("file", file);

      const response = await fetch(`${API_URL}/api/upload`, {
        method: "POST",
        body: formData,
      });

      const data = await response.json().catch(() => null);

      if (!response.ok) {
        const message =
          data && typeof data.detail === "string"
            ? data.detail
            : data && typeof data.message === "string"
              ? data.message
              : `Upload failed (${response.status}). Check that the backend is running.`;

        throw new Error(message);
      }

      if (!data || !data.success) {
        throw new Error(data?.message || "The video could not be analyzed.");
      }

      const typedData = data as AnalysisResult;
      setResult(typedData);
      setSelectedFrame(typedData.best_frame ?? typedData.top_frames?.[0] ?? typedData.frames?.[0] ?? null);
    } catch (err) {
      setError(
        err instanceof Error
          ? err.message
          : "Something went wrong. Please check your backend connection."
      );
    } finally {
      setLoading(false);
    }
  }

  function resetStudio() {
    setFile(null);
    setResult(null);
    setSelectedFrame(null);
    setError("");
    setLoading(false);
    if (inputRef.current) inputRef.current.value = "";
  }

  const activeFrame = selectedFrame ?? result?.best_frame ?? null;
  const compositionText = formatCompositionValue(activeFrame?.ai_analysis?.composition);
  const thumbnailUrl = result?.thumbnail_url
    ? resolveMediaUrl(result.thumbnail_url)
    : null;

  const frames = result?.top_frames?.length
    ? result.top_frames
    : result?.frames ?? [];

  return (
    <main className="studio-shell min-h-screen">
      <div className="pointer-events-none fixed inset-0 subtle-grid opacity-50" />

      <div className="relative mx-auto flex min-h-screen max-w-[1600px]">
        <aside className="hidden w-[250px] shrink-0 flex-col border-r border-white/[0.07] px-6 py-7 lg:flex">
          <a href="#" className="flex items-center gap-3">
            <div className="violet-gradient violet-glow flex h-10 w-10 items-center justify-center rounded-xl text-white">
              <Icon name="spark" size={21} />
            </div>
            <div>
              <div className="text-[17px] font-semibold tracking-tight">ThumbCraft</div>
              <div className="text-[10px] uppercase tracking-[0.2em] text-white/35">AI creative studio</div>
            </div>
          </a>

          <div className="mt-12">
            <p className="mb-4 px-3 text-[10px] font-semibold uppercase tracking-[0.2em] text-white/30">
              Workspace
            </p>
            <nav className="space-y-1">
              <a href="#studio" className="flex items-center gap-3 rounded-xl border border-violet-300/15 bg-violet-400/10 px-3 py-3 text-sm font-medium text-violet-100">
                <Icon name="spark" size={17} />
                Creative studio
              </a>
              <a href="#analysis" className="flex items-center gap-3 rounded-xl px-3 py-3 text-sm text-white/50 transition hover:bg-white/[0.04] hover:text-white">
                <Icon name="layers" size={17} />
                Frame analysis
              </a>
              <a href="#workflow" className="flex items-center gap-3 rounded-xl px-3 py-3 text-sm text-white/50 transition hover:bg-white/[0.04] hover:text-white">
                <Icon name="film" size={17} />
                How it works
              </a>
            </nav>
          </div>

          <div className="mt-auto rounded-2xl border border-white/[0.07] bg-white/[0.025] p-4">
            <div className="mb-3 flex h-9 w-9 items-center justify-center rounded-xl bg-violet-400/10 text-violet-200">
              <Icon name="spark" size={18} />
            </div>
            <p className="text-sm font-medium text-white/85">Make every frame count.</p>
            <p className="mt-1 text-xs leading-5 text-white/40">
              Find stronger moments and discover your next thumbnail direction.
            </p>
          </div>

          <div className="mt-6 flex items-center gap-3 border-t border-white/[0.07] pt-5">
            <div className="flex h-9 w-9 items-center justify-center rounded-full bg-gradient-to-br from-violet-300 to-violet-700 text-xs font-bold text-white">
              TC
            </div>
            <div>
              <p className="text-xs font-medium text-white/80">Creator workspace</p>
              <p className="text-[10px] text-white/35">MVP Studio</p>
            </div>
            <span className="ml-auto h-2 w-2 rounded-full bg-emerald-400" />
          </div>
        </aside>

        <section className="min-w-0 flex-1 px-5 py-6 sm:px-8 lg:px-10 lg:py-8">
          <header className="mb-12 flex items-center justify-between gap-4">
            <div className="flex items-center gap-3 lg:hidden">
              <div className="violet-gradient flex h-9 w-9 items-center justify-center rounded-xl">
                <Icon name="spark" size={19} />
              </div>
              <span className="font-semibold">ThumbCraft</span>
            </div>

            <div className="hidden text-xs text-white/35 sm:block">
              CREATIVE WORKSPACE <span className="mx-2 text-white/15">/</span> VIDEO INTELLIGENCE
            </div>

            <div className="ml-auto flex items-center gap-2 rounded-full border border-white/[0.08] bg-white/[0.025] px-3 py-2">
              <span className="h-1.5 w-1.5 rounded-full bg-emerald-400" />
              <span className="text-[11px] text-white/55">Studio ready</span>
            </div>
          </header>

          <section id="studio" className="animate-enter mx-auto max-w-5xl">
            <div className="mb-10 text-center">
              <div className="mb-5 inline-flex items-center gap-2 rounded-full border border-violet-300/20 bg-violet-400/[0.07] px-3 py-1.5 text-[10px] font-semibold uppercase tracking-[0.17em] text-violet-200">
                <Icon name="spark" size={13} />
                Intelligent video analysis · MVP
              </div>

              <h1 className="mx-auto max-w-3xl text-4xl font-semibold leading-[1.12] tracking-[-0.045em] sm:text-5xl lg:text-[58px]">
                Turn your videos into
                <br />
                <span className="text-gradient">scroll-stopping thumbnails.</span>
              </h1>

              <p className="mx-auto mt-5 max-w-xl text-sm leading-7 text-white/45 sm:text-base">
                Discover your strongest video moments. Let AI analyze the frames
                and help you find a more compelling visual direction.
              </p>
            </div>

            <div className="glass-panel overflow-hidden rounded-[26px]">
              <div className="flex flex-wrap items-center justify-between gap-3 border-b border-white/[0.07] px-5 py-4 sm:px-7">
                <div className="flex items-center gap-3">
                  <div className="flex h-9 w-9 items-center justify-center rounded-xl bg-violet-400/10 text-violet-200">
                    <Icon name="upload" size={18} />
                  </div>
                  <div>
                    <p className="text-sm font-medium">Create a thumbnail</p>
                    <p className="text-[11px] text-white/35">Start with a video file or load a sample preview</p>
                  </div>
                </div>
                <div className="flex flex-wrap items-center gap-2">
                  <button
                    type="button"
                    onClick={loadDemoSample}
                    className="rounded-full border border-violet-300/25 bg-violet-400/10 px-3.5 py-1.5 text-[11px] font-medium text-violet-100 transition hover:bg-violet-400/20"
                  >
                    Try sample demo
                  </button>
                  <span className="rounded-full border border-white/[0.08] px-3 py-1 text-[10px] text-white/40">
                    MP4 · MOV · WEBM · AVI
                  </span>
                </div>
              </div>

              <div className="p-5 sm:p-8">
                <div
                  onDragOver={(event) => {
                    event.preventDefault();
                    setDragging(true);
                  }}
                  onDragLeave={() => setDragging(false)}
                  onDrop={handleDrop}
                  className={`upload-zone rounded-2xl px-5 py-12 text-center sm:py-16 ${
                    dragging ? "border-violet-300 bg-violet-400/10" : ""
                  }`}
                >
                  <input
                    ref={inputRef}
                    type="file"
                    accept="video/mp4,video/quicktime,video/webm,video/x-msvideo,.m4v,.avi"
                    onChange={handleFileChange}
                    className="hidden"
                  />

                  <div className="violet-glow mx-auto mb-5 flex h-[66px] w-[66px] items-center justify-center rounded-[20px] border border-violet-300/20 bg-violet-400/10 text-violet-200">
                    <Icon name="upload" size={27} />
                  </div>

                  <h2 className="text-lg font-medium tracking-tight">
                    {file ? "Your video is ready" : "Drop your video into the studio"}
                  </h2>
                  <p className="mx-auto mt-2 max-w-sm text-xs leading-6 text-white/40">
                    {file
                      ? "Your selected video is ready for frame extraction and AI analysis."
                      : "Drag and drop a video here, browse your device, or click Try sample demo."}
                  </p>

                  {file ? (
                    <div className="mx-auto mt-7 flex max-w-md flex-wrap items-center justify-between gap-3 rounded-xl border border-white/[0.09] bg-black/20 px-4 py-3 text-left">
                      <div className="flex min-w-0 items-center gap-3">
                        <div className="flex h-9 w-9 shrink-0 items-center justify-center rounded-lg bg-violet-400/10 text-violet-200">
                          <Icon name="film" size={18} />
                        </div>
                        <div className="min-w-0">
                          <p className="truncate text-xs font-medium text-white/85">{file.name}</p>
                          <p className="mt-1 text-[10px] text-white/35">{formatSize(file.size)}</p>
                        </div>
                      </div>
                      <button
                        type="button"
                        onClick={resetStudio}
                        className="text-xs text-white/40 transition hover:text-white"
                      >
                        Remove
                      </button>
                    </div>
                  ) : (
                    <button
                      type="button"
                      onClick={() => inputRef.current?.click()}
                      className="mt-7 inline-flex items-center gap-2 rounded-xl border border-violet-300/25 bg-violet-400/10 px-5 py-3 text-xs font-semibold text-violet-100 transition hover:bg-violet-400/20"
                    >
                      Browse video files
                      <Icon name="arrow" size={15} />
                    </button>
                  )}
                </div>

                {error && (
                  <div role="alert" className="mt-5 rounded-xl border border-red-400/20 bg-red-400/[0.07] px-4 py-3 text-xs leading-5 text-red-200">
                    {error}
                  </div>
                )}

                <div className="mt-6 flex flex-col items-center justify-between gap-4 sm:flex-row">
                  <p className="text-[11px] leading-5 text-white/30">
                    Connected to your local FastAPI backend or interactive MVP demo data.
                  </p>
                  <button
                    type="button"
                    onClick={handleUpload}
                    disabled={!file || loading}
                    className="violet-gradient violet-glow inline-flex w-full items-center justify-center gap-2 rounded-xl px-6 py-3.5 text-xs font-semibold text-white transition hover:brightness-110 disabled:cursor-not-allowed disabled:opacity-35 disabled:shadow-none sm:w-auto"
                  >
                    {loading ? (
                      <>
                        <span className="h-4 w-4 animate-spin rounded-full border-2 border-white/30 border-t-white" />
                        Analyzing video...
                      </>
                    ) : (
                      <>
                        <Icon name="spark" size={16} />
                        Analyze my video
                        <Icon name="arrow" size={15} />
                      </>
                    )}
                  </button>
                </div>

                {loading && (
                  <div className="mt-6 rounded-xl border border-violet-300/10 bg-violet-400/[0.04] p-4">
                    <div className="flex items-center gap-3">
                      <span className="h-2 w-2 animate-pulse rounded-full bg-violet-300" />
                      <p className="text-xs text-violet-100/80">
                        Your video is being processed. This may take a little while.
                      </p>
                    </div>
                    <div className="mt-3 h-1 overflow-hidden rounded-full bg-white/[0.06]">
                      <div className="h-full w-1/3 animate-pulse rounded-full violet-gradient" />
                    </div>
                  </div>
                )}
              </div>
            </div>
          </section>

          {result && (
            <section className="animate-enter mx-auto mt-12 max-w-5xl space-y-7" id="analysis">
              <div className="flex flex-wrap items-end justify-between gap-4">
                <div>
                  <div className="mb-2 flex items-center gap-2 text-[10px] font-semibold uppercase tracking-[0.18em] text-emerald-300">
                    <Icon name="check" size={13} />
                    {result.is_demo ? "Sample showcase active" : "Analysis complete"}
                  </div>
                  <h2 className="text-2xl font-semibold tracking-tight sm:text-3xl">
                    Your video, <span className="text-gradient">decoded.</span>
                  </h2>
                  <p className="mt-2 text-xs text-white/40">{result.message}</p>
                </div>
                <button
                  type="button"
                  onClick={resetStudio}
                  className="inline-flex items-center gap-2 rounded-xl border border-white/10 px-4 py-2.5 text-xs text-white/65 transition hover:bg-white/[0.05] hover:text-white"
                >
                  <Icon name="refresh" size={15} />
                  New analysis
                </button>
              </div>

              <div className="grid grid-cols-2 gap-3 sm:grid-cols-3">
                <div className="glass-panel rounded-2xl p-4">
                  <div className="flex items-center gap-2 text-white/35">
                    <Icon name="film" size={15} />
                    <span className="text-[10px] uppercase tracking-wider">Frames found</span>
                  </div>
                  <p className="mt-3 text-2xl font-semibold tabular-nums">{result.frame_count}</p>
                </div>
                <div className="glass-panel rounded-2xl p-4">
                  <div className="flex items-center gap-2 text-white/35">
                    <Icon name="spark" size={15} />
                    <span className="text-[10px] uppercase tracking-wider">AI analyzed</span>
                  </div>
                  <p className="mt-3 text-2xl font-semibold tabular-nums">{result.ai_analyzed_count}</p>
                </div>
                <div className="glass-panel col-span-2 rounded-2xl p-4 sm:col-span-1">
                  <div className="flex items-center gap-2 text-white/35">
                    <Icon name="layers" size={15} />
                    <span className="text-[10px] uppercase tracking-wider">Job reference</span>
                  </div>
                  <p className="mt-3 truncate font-mono text-sm text-violet-200">{result.job_id}</p>
                </div>
              </div>

              {thumbnailUrl && (
                <div className="glass-panel overflow-hidden rounded-2xl">
                  <div className="flex flex-wrap items-center justify-between gap-3 border-b border-white/[0.07] px-5 py-4">
                    <div>
                      <p className="text-sm font-medium">Generated thumbnail</p>
                      <p className="mt-1 text-[11px] text-white/35">Output from your thumbnail generation pipeline</p>
                    </div>
                    <a
                      href={thumbnailUrl}
                      download
                      target="_blank"
                      rel="noreferrer"
                      className="inline-flex items-center gap-2 rounded-lg border border-violet-300/20 bg-violet-400/10 px-3 py-2 text-[11px] font-medium text-violet-100 transition hover:bg-violet-400/20"
                    >
                      <Icon name="download" size={14} />
                      Download
                    </a>
                  </div>
                  <div className="bg-black/25 p-3 sm:p-5">
                    {/* eslint-disable-next-line @next/next/no-img-element */}
                    <img
                      src={thumbnailUrl}
                      alt="Generated thumbnail"
                      className="mx-auto max-h-[520px] w-full rounded-xl object-contain"
                    />
                  </div>
                </div>
              )}

              {activeFrame && (
                <div className="grid items-start gap-5 lg:grid-cols-[1.35fr_0.85fr]">
                  <div className="glass-panel overflow-hidden rounded-2xl">
                    <div className="flex items-center justify-between border-b border-white/[0.07] px-5 py-4">
                      <div>
                        <p className="text-sm font-medium">Selected candidate frame</p>
                        <p className="mt-1 text-[11px] text-white/35">Click any frame below to compare its AI direction</p>
                      </div>
                      <span className="rounded-full border border-emerald-300/15 bg-emerald-300/[0.08] px-3 py-1 text-[10px] font-medium text-emerald-200">
                        Rank #{activeFrame.rank}
                      </span>
                    </div>
                    <div className="bg-black/25 p-3 sm:p-5">
                      {/* eslint-disable-next-line @next/next/no-img-element */}
                      <img
                        src={resolveMediaUrl(activeFrame.url)}
                        alt="Selected analyzed video frame"
                        className="aspect-video w-full rounded-xl object-contain"
                      />
                    </div>
                    <div className="flex items-center justify-between px-5 pb-5 text-[11px] text-white/40">
                      <span className="flex items-center gap-2"><Icon name="clock" size={13} /> {formatTime(activeFrame.timestamp)}</span>
                      <span>Frame {activeFrame.index}</span>
                    </div>
                  </div>

                  <div className="glass-panel rounded-2xl p-5 pb-6 sm:p-6">
                    <div className="flex items-center gap-2 text-violet-200">
                      <Icon name="spark" size={17} />
                      <span className="text-xs font-semibold">AI creative insight</span>
                    </div>
                    <h3 className="mt-5 text-xl font-semibold leading-snug tracking-tight">
                      {activeFrame.ai_analysis?.headline || "Your strongest visual moment"}
                    </h3>
                    <p className="mt-3 text-xs leading-6 text-white/45">
                      {activeFrame.ai_analysis?.supporting_text ||
                        "The AI analysis selected this frame as a high-potential visual moment."}
                    </p>

                    <div className="my-6 soft-divider" />

                    <div className="grid grid-cols-2 gap-3">
                      <div className="rounded-xl bg-white/[0.035] p-3">
                        <p className="text-[10px] text-white/35">AI score</p>
                        <p className="mt-1 text-xl font-semibold text-violet-200">
                          {Number(activeFrame.ai_score).toFixed(1)}
                        </p>
                      </div>
                      <div className="rounded-xl bg-white/[0.035] p-3">
                        <p className="text-[10px] text-white/35">Visual score</p>
                        <p className="mt-1 text-xl font-semibold">
                          {Number(activeFrame.opencv_score).toFixed(1)}
                        </p>
                      </div>
                    </div>

                    {activeFrame.ai_analysis?.emotion && (
                      <div className="mt-5">
                        <p className="text-[10px] uppercase tracking-wider text-white/30">Emotion</p>
                        <p className="mt-2 text-xs leading-5 text-white/70">{activeFrame.ai_analysis.emotion}</p>
                      </div>
                    )}

                    {compositionText && (
                      <div className="mt-4">
                        <p className="text-[10px] uppercase tracking-wider text-white/30">Composition</p>
                        <p className="mt-2 text-xs leading-5 text-white/70">{compositionText}</p>
                      </div>
                    )}

                    {activeFrame.ai_analysis?.design_direction && (
                      <div className="mt-4">
                        <p className="text-[10px] uppercase tracking-wider text-white/30">Design direction</p>
                        <p className="mt-2 text-xs leading-5 text-white/70">{activeFrame.ai_analysis.design_direction}</p>
                      </div>
                    )}

                    {activeFrame.ai_analysis?.background_treatment && (
                      <div className="mt-4">
                        <p className="text-[10px] uppercase tracking-wider text-white/30">Background treatment</p>
                        <p className="mt-2 break-words text-xs leading-5 text-white/70">{activeFrame.ai_analysis.background_treatment}</p>
                      </div>
                    )}

                    {Array.isArray(activeFrame.ai_analysis?.recommended_colors) &&
                      activeFrame.ai_analysis.recommended_colors.length > 0 && (
                        <div className="mt-4">
                          <p className="text-[10px] uppercase tracking-wider text-white/30">Recommended palette</p>
                          <div className="mt-2 flex flex-wrap gap-2">
                            {activeFrame.ai_analysis.recommended_colors.map((hex) => (
                              <span
                                key={hex}
                                className="inline-flex items-center gap-1.5 rounded-full border border-white/10 bg-white/[0.03] px-2.5 py-1 font-mono text-[10px] text-white/75"
                              >
                                <span
                                  className="h-2.5 w-2.5 rounded-full border border-white/20"
                                  style={{ backgroundColor: hex }}
                                />
                                {hex}
                              </span>
                            ))}
                          </div>
                        </div>
                      )}
                  </div>
                </div>
              )}

              {activeFrame?.ai_analysis?.visual_story && (
                <div className="glass-panel rounded-2xl p-5">
                  <div className="mb-2 flex items-center gap-2 text-violet-200">
                    <Icon name="image" size={16} />
                    <span className="text-xs font-semibold">Visual story</span>
                  </div>
                  <p className="text-sm leading-7 text-white/55">{activeFrame.ai_analysis.visual_story}</p>
                </div>
              )}

              <div className="glass-panel overflow-hidden rounded-2xl">
                <div className="flex flex-wrap items-center justify-between gap-3 border-b border-white/[0.07] px-5 py-4 sm:px-6">
                  <div>
                    <p className="text-sm font-medium">Analyzed frames</p>
                    <p className="mt-1 text-[11px] text-white/35">Select a candidate frame to inspect its creative breakdown</p>
                  </div>
                  <span className="text-[11px] text-white/35">{frames.length} frames</span>
                </div>

                {frames.length > 0 ? (
                  <div className="grid grid-cols-1 gap-4 p-4 sm:grid-cols-2 xl:grid-cols-3">
                    {frames.map((frame) => {
                      const isSelected = activeFrame?.index === frame.index && activeFrame?.filename === frame.filename;
                      return (
                        <article
                          key={`${frame.index}-${frame.filename}`}
                          onClick={() => setSelectedFrame(frame)}
                          className={`cursor-pointer overflow-hidden rounded-xl border bg-black/20 transition ${
                            isSelected
                              ? "border-violet-300/50 ring-1 ring-violet-300/30"
                              : "border-white/[0.07] hover:border-violet-300/20"
                          }`}
                        >
                          <div className="relative">
                            {/* eslint-disable-next-line @next/next/no-img-element */}
                            <img
                              src={resolveMediaUrl(frame.url)}
                              alt={`Analyzed frame ${frame.index}`}
                              className="aspect-video w-full bg-black/30 object-contain"
                              loading="lazy"
                            />
                            <span className="absolute left-3 top-3 rounded-md border border-white/10 bg-black/65 px-2 py-1 text-[10px] text-white/80 backdrop-blur">
                              Rank #{frame.rank}
                            </span>
                          </div>
                          <div className="p-4">
                            <div className="flex items-center justify-between text-[11px] text-white/40">
                              <span>Frame {frame.index}</span>
                              <span className="flex items-center gap-1"><Icon name="clock" size={12} /> {formatTime(frame.timestamp)}</span>
                            </div>
                            <p className="mt-3 line-clamp-2 text-xs font-medium leading-5 text-white/75">
                              {frame.ai_analysis?.headline || frame.filename}
                            </p>
                            <div className="mt-4 flex items-center justify-between border-t border-white/[0.07] pt-3">
                              <span className="text-[10px] text-white/35">AI score</span>
                              <span className="text-xs font-semibold text-violet-200">{Number(frame.ai_score).toFixed(1)}</span>
                            </div>
                          </div>
                        </article>
                      );
                    })}
                  </div>
                ) : (
                  <p className="p-6 text-sm text-white/40">No frame previews were returned by the backend.</p>
                )}
              </div>
            </section>
          )}

          <section id="workflow" className="mx-auto mt-16 max-w-5xl pb-10">
            <div className="mb-6 flex items-center gap-2">
              <span className="h-px w-7 bg-violet-300/50" />
              <p className="text-[10px] font-semibold uppercase tracking-[0.2em] text-violet-200/70">The workflow</p>
            </div>
            <div className="grid gap-4 sm:grid-cols-3">
              {[
                { number: "01", title: "Upload your video", description: "Choose a video or start with a sample preview to explore the studio.", icon: "upload" },
                { number: "02", title: "Analyze the frames", description: "OpenCV and AI rank candidate frames and suggest thumbnail direction.", icon: "film" },
                { number: "03", title: "Explore the results", description: "Compare ranked frames, creative insights, and output previews.", icon: "spark" },
              ].map((step) => (
                <div key={step.number} className="rounded-2xl border border-white/[0.07] bg-white/[0.02] p-5">
                  <div className="flex items-center justify-between">
                    <div className="flex h-9 w-9 items-center justify-center rounded-xl bg-violet-400/10 text-violet-200">
                      <Icon name={step.icon} size={17} />
                    </div>
                    <span className="font-mono text-xs text-white/20">{step.number}</span>
                  </div>
                  <h3 className="mt-5 text-sm font-medium">{step.title}</h3>
                  <p className="mt-2 text-xs leading-6 text-white/40">{step.description}</p>
                </div>
              ))}
            </div>
          </section>

          <footer className="mx-auto flex max-w-5xl flex-wrap items-center justify-between gap-3 border-t border-white/[0.07] py-6 text-[10px] text-white/25">
            <span>THUMBCRAFT · AI THUMBNAIL STUDIO</span>
            <span>Built for creators who think visually.</span>
          </footer>
        </section>
      </div>
    </main>
  );
}
