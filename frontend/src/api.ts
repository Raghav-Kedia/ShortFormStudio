export interface CaptionStyleConfig {
  font_name: string;
  font_size?: number | null;
  highlight_color_ass: string;
  position?: 'bottom' | 'middle' | 'center' | 'top' | 'custom' | string;
  vertical_pct?: number;
  max_words_per_line: number;
  vertical_scale?: number;
  anim_ms?: number;
  margin_v?: number | null;
}

export interface VideoResolution {
  width: number;
  height: number;
}

export interface JobResponse {
  job_id: string;
  job_type: 'render' | 'caption' | 'clip';
  status: string;
  progress: number;
  message: string;
  error?: string | null;
  created_at: string;
  updated_at: string;
  output_files: string[];
  metadata: Record<string, any>;
}

export interface BrollSegmentResponse {
  filename: string;
  path: string;
  size_bytes: number;
  duration_seconds?: number | null;
  width?: number | null;
  height?: number | null;
}

export interface SettingsResponse {
  gemini_api_key_set: boolean;
  default_voice: string;
  kokoro_model_exists: boolean;
  kokoro_voices_exists: boolean;
  whisper_model_size: string;
  nvenc_available: boolean;
}

const API_BASE = '/api';

export async function fetchJobs(): Promise<JobResponse[]> {
  const res = await fetch(`${API_BASE}/jobs`);
  if (!res.ok) throw new Error('Failed to fetch jobs');
  return res.json();
}

export async function fetchJob(jobId: string): Promise<JobResponse> {
  const res = await fetch(`${API_BASE}/jobs/${jobId}`);
  if (!res.ok) throw new Error(`Failed to fetch job ${jobId}`);
  return res.json();
}

export async function deleteJob(jobId: string): Promise<void> {
  const res = await fetch(`${API_BASE}/jobs/${jobId}`, { method: 'DELETE' });
  if (!res.ok) throw new Error(`Failed to delete job ${jobId}`);
}

export async function createRenderJob(data: {
  script_text: string;
  voice_id?: string;
  voice_speed?: number;
  caption_style?: Partial<CaptionStyleConfig>;
  segment_file?: string;
}): Promise<JobResponse> {
  const res = await fetch(`${API_BASE}/jobs/render`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(data),
  });
  if (!res.ok) {
    const err = await res.json().catch(() => ({ detail: 'Failed to submit render job' }));
    const detailMsg = typeof err.detail === 'string' ? err.detail : (Array.isArray(err.detail) ? err.detail.map((d: any) => d.msg || JSON.stringify(d)).join(', ') : 'Failed to submit render job');
    throw new Error(detailMsg);
  }
  return res.json();
}

export async function uploadFile(file: File): Promise<{ filename: string; path: string; size: number }> {
  const formData = new FormData();
  formData.append('file', file);

  const res = await fetch(`${API_BASE}/jobs/upload`, {
    method: 'POST',
    body: formData,
  });
  if (!res.ok) throw new Error('Failed to upload file');
  return res.json();
}

export async function createCaptionJob(data: {
  video_filename: string;
  caption_style?: Partial<CaptionStyleConfig>;
}): Promise<JobResponse> {
  const res = await fetch(`${API_BASE}/jobs/caption`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(data),
  });
  if (!res.ok) {
    const err = await res.json().catch(() => ({ detail: 'Failed to submit caption job' }));
    const detailMsg = typeof err.detail === 'string' ? err.detail : (Array.isArray(err.detail) ? err.detail.map((d: any) => d.msg || JSON.stringify(d)).join(', ') : 'Failed to submit caption job');
    throw new Error(detailMsg);
  }
  return res.json();
}

export interface YouTubeInfoResponse {
  id: string;
  title: string;
  duration: number;
  duration_formatted: string;
  thumbnail: string;
  channel: string;
  url: string;
}

export async function fetchYouTubeInfo(url: string): Promise<YouTubeInfoResponse> {
  const res = await fetch(`${API_BASE}/youtube/info?url=${encodeURIComponent(url)}`);
  if (!res.ok) {
    const err = await res.json().catch(() => ({ detail: 'Failed to fetch YouTube info' }));
    throw new Error(err.detail || 'Invalid YouTube URL');
  }
  return res.json();
}

export async function createClipJob(data: {
  video_filename?: string;
  youtube_url?: string;
  min_duration?: number;
  max_duration?: number;
  score_threshold?: number;
  top_n?: number | null;
  reframe_strategy?: 'fit_blur' | 'fit' | 'face' | 'center';
  caption_style?: Partial<CaptionStyleConfig>;
}): Promise<JobResponse> {
  const res = await fetch(`${API_BASE}/jobs/clip`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(data),
  });
  if (!res.ok) {
    const err = await res.json().catch(() => ({ detail: 'Failed to submit clip job' }));
    const detailMsg = typeof err.detail === 'string' ? err.detail : (Array.isArray(err.detail) ? err.detail.map((d: any) => d.msg || JSON.stringify(d)).join(', ') : 'Failed to submit clip job');
    throw new Error(detailMsg);
  }
  return res.json();
}


export async function fetchSegments(): Promise<BrollSegmentResponse[]> {
  const res = await fetch(`${API_BASE}/library/segments`);
  if (!res.ok) throw new Error('Failed to fetch B-roll segments');
  return res.json();
}

export async function uploadSegment(file: File): Promise<BrollSegmentResponse> {
  const formData = new FormData();
  formData.append('file', file);

  const res = await fetch(`${API_BASE}/library/upload-segment`, {
    method: 'POST',
    body: formData,
  });
  if (!res.ok) throw new Error('Failed to upload B-roll segment');
  return res.json();
}

export async function uploadSegments(files: File[]): Promise<BrollSegmentResponse[]> {
  const formData = new FormData();
  for (const f of files) {
    formData.append('files', f);
  }

  const res = await fetch(`${API_BASE}/library/upload-segments`, {
    method: 'POST',
    body: formData,
  });
  if (!res.ok) throw new Error('Failed to upload B-roll segments');
  return res.json();
}

export async function deleteSegment(filename: string): Promise<void> {
  const res = await fetch(`${API_BASE}/library/segment/${filename}`, { method: 'DELETE' });
  if (!res.ok) throw new Error('Failed to delete segment');
}

export async function fetchVoices(): Promise<string[]> {
  const res = await fetch(`${API_BASE}/library/voices`);
  if (!res.ok) throw new Error('Failed to fetch voices');
  return res.json();
}

export interface TranscribeResponse {
  detected_language: string;
  language_probability: number;
  duration: number;
  text: string;
  srt: string;
  vtt: string;
  segments: Array<{
    id: number;
    start: number;
    end: number;
    text: string;
    words: Array<{ word: string; start: number; end: number }>;
  }>;
}

export async function transcribeMedia(
  params: { filename?: string; youtube_url?: string },
  language: string = 'auto',
  task: 'transcribe' | 'translate' = 'transcribe'
): Promise<TranscribeResponse> {
  const res = await fetch(`${API_BASE}/transcribe`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ ...params, language, task }),
  });
  if (!res.ok) {
    const err = await res.json().catch(() => ({ detail: 'Failed to transcribe media' }));
    throw new Error(err.detail || 'Failed to transcribe media');
  }
  return res.json();
}


export async function splitVideoToSegments(
  videoFilename: string,
  segmentDuration: number = 60
): Promise<BrollSegmentResponse[]> {
  const res = await fetch(`${API_BASE}/library/split-and-add`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ video_filename: videoFilename, segment_duration: segmentDuration }),
  });
  if (!res.ok) throw new Error('Failed to split video');
  return res.json();
}

export async function fetchSettings(): Promise<SettingsResponse> {
  const res = await fetch(`${API_BASE}/settings`);
  if (!res.ok) throw new Error('Failed to fetch settings');
  return res.json();
}

export async function updateSettings(data: { gemini_api_key?: string; default_voice?: string }): Promise<SettingsResponse> {
  const res = await fetch(`${API_BASE}/settings`, {
    method: 'PUT',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(data),
  });
  if (!res.ok) throw new Error('Failed to update settings');
  return res.json();
}
