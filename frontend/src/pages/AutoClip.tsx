import React, { useState } from 'react';
import { Scissors, Upload, CheckCircle2, Sliders, Youtube, Link as LinkIcon, AlertCircle, Clock, User } from 'lucide-react';
import { uploadFile, createClipJob, fetchYouTubeInfo, YouTubeInfoResponse, CaptionStyleConfig } from '../api';
import { Header } from '../components/Header';
import { CaptionStyleEditor } from '../components/CaptionStyleEditor';

interface AutoClipProps {
  onJobSubmitted: () => void;
}

export const AutoClip: React.FC<AutoClipProps> = ({ onJobSubmitted }) => {
  const [inputSource, setInputSource] = useState<'file' | 'youtube'>('file');

  // File Upload State
  const [selectedFile, setSelectedFile] = useState<File | null>(null);
  const [uploadedFilename, setUploadedFilename] = useState('');
  const [uploading, setUploading] = useState(false);

  // YouTube Link State
  const [youtubeUrl, setYoutubeUrl] = useState('');
  const [ytInfo, setYtInfo] = useState<YouTubeInfoResponse | null>(null);
  const [fetchingYt, setFetchingYt] = useState(false);
  const [ytError, setYtError] = useState('');

  // Clip Settings
  const [minDuration, setMinDuration] = useState(30);
  const [maxDuration, setMaxDuration] = useState(60);
  const [scoreThreshold, setScoreThreshold] = useState(6);
  const [reframeStrategy, setReframeStrategy] = useState<'fit_blur' | 'fit' | 'face' | 'center'>('fit_blur');

  const [captionStyle, setCaptionStyle] = useState<CaptionStyleConfig>({
    font_name: 'Impact',
    position: 'custom',
    vertical_pct: 78,
    highlight_color_ass: '&H0000D7FF&',
    max_words_per_line: 4,
  });

  const [submitting, setSubmitting] = useState(false);

  const handleFileChange = async (e: React.ChangeEvent<HTMLInputElement>) => {
    if (!e.target.files || e.target.files.length === 0) return;
    const file = e.target.files[0];
    setSelectedFile(file);

    setUploading(true);
    try {
      const res = await uploadFile(file);
      setUploadedFilename(res.filename);
    } catch (err) {
      alert('Failed to upload video file');
      setSelectedFile(null);
    } finally {
      setUploading(false);
    }
  };

  const handleFetchYtInfo = async (urlToFetch: string) => {
    const trimmed = urlToFetch.trim();
    if (!trimmed) {
      setYtInfo(null);
      setYtError('');
      return;
    }
    setFetchingYt(true);
    setYtError('');
    try {
      const info = await fetchYouTubeInfo(trimmed);
      setYtInfo(info);
    } catch (err: any) {
      setYtInfo(null);
      setYtError(err.message || 'Failed to fetch YouTube info');
    } finally {
      setFetchingYt(false);
    }
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (inputSource === 'file' && !uploadedFilename) {
      alert('Please upload a video file first.');
      return;
    }
    if (inputSource === 'youtube') {
      if (!youtubeUrl.trim()) {
        alert('Please enter a YouTube video URL first.');
        return;
      }
      if (ytError) {
        alert(ytError);
        return;
      }
    }

    setSubmitting(true);
    try {
      const jobData = inputSource === 'file'
        ? {
            video_filename: uploadedFilename,
            min_duration: minDuration,
            max_duration: maxDuration,
            score_threshold: scoreThreshold,
            reframe_strategy: reframeStrategy,
            caption_style: captionStyle,
          }
        : {
            youtube_url: youtubeUrl.trim(),
            min_duration: minDuration,
            max_duration: maxDuration,
            score_threshold: scoreThreshold,
            reframe_strategy: reframeStrategy,
            caption_style: captionStyle,
          };

      await createClipJob(jobData);
      onJobSubmitted();
    } catch (err: any) {
      alert(err.message || 'Failed to submit auto-clip job');
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <div>
      <Header
        title="AI Auto Clip & Reframe"
        subtitle="Extract viral standalone 9:16 shorts from long podcasts/interviews (Local video or YouTube link)"
      />

      <form onSubmit={handleSubmit} style={{ display: 'grid', gridTemplateColumns: '1fr 360px', gap: '28px' }}>
        <div style={{ display: 'flex', flexDirection: 'column', gap: '24px' }}>
          
          {/* Source Selection Tabs */}
          <div className="glass-panel" style={{ padding: '8px', display: 'flex', gap: '8px' }}>
            <button
              type="button"
              onClick={() => setInputSource('file')}
              style={{
                flex: 1,
                padding: '12px',
                borderRadius: '10px',
                border: 'none',
                background: inputSource === 'file' ? 'var(--accent-pink)' : 'transparent',
                color: '#FFF',
                fontWeight: 600,
                cursor: 'pointer',
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'center',
                gap: '8px',
                transition: 'all 0.2s ease',
              }}
            >
              <Upload size={18} />
              <span>Local Video Upload</span>
            </button>
            <button
              type="button"
              onClick={() => setInputSource('youtube')}
              style={{
                flex: 1,
                padding: '12px',
                borderRadius: '10px',
                border: 'none',
                background: inputSource === 'youtube' ? '#FF0000' : 'transparent',
                color: '#FFF',
                fontWeight: 600,
                cursor: 'pointer',
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'center',
                gap: '8px',
                transition: 'all 0.2s ease',
              }}
            >
              <Youtube size={20} />
              <span>YouTube Video Link</span>
            </button>
          </div>

          {/* Input Panel: Local File Upload */}
          {inputSource === 'file' && (
            <div className="glass-panel" style={{ padding: '36px', textAlign: 'center', position: 'relative' }}>
              <input
                type="file"
                accept="video/*"
                onChange={handleFileChange}
                style={{
                  position: 'absolute',
                  inset: 0,
                  opacity: 0,
                  cursor: 'pointer',
                  width: '100%',
                  height: '100%',
                }}
              />
              <div style={{
                width: '64px',
                height: '64px',
                borderRadius: '16px',
                background: 'rgba(236, 72, 153, 0.15)',
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'center',
                margin: '0 auto 16px auto',
              }}>
                {uploadedFilename ? <CheckCircle2 size={32} color="var(--accent-emerald)" /> : <Upload size={32} color="var(--accent-pink)" />}
              </div>

              {selectedFile ? (
                <div>
                  <h3 style={{ fontSize: '1.1rem', color: '#FFF' }}>{selectedFile.name}</h3>
                  <p style={{ fontSize: '0.85rem', color: 'var(--text-muted)', marginTop: '4px' }}>
                    {(selectedFile.size / (1024 * 1024)).toFixed(2)} MB — {uploading ? 'Uploading...' : 'Upload Complete!'}
                  </p>
                </div>
              ) : (
                <div>
                  <h3 style={{ fontSize: '1.1rem', color: '#FFF', marginBottom: '4px' }}>Drop Long Video (Podcast/Interview) Here</h3>
                  <p style={{ fontSize: '0.85rem', color: 'var(--text-muted)' }}>Supports MP4, MOV, MKV files</p>
                </div>
              )}
            </div>
          )}

          {/* Input Panel: YouTube Video Link */}
          {inputSource === 'youtube' && (
            <div className="glass-panel" style={{ padding: '28px' }}>
              <label className="label" style={{ marginBottom: '8px', display: 'flex', alignItems: 'center', gap: '6px' }}>
                <LinkIcon size={16} color="#FF0000" />
                <span>Paste YouTube Video or Podcast Link</span>
              </label>
              <div style={{ display: 'flex', gap: '12px', marginBottom: '16px' }}>
                <input
                  type="text"
                  className="input-field"
                  placeholder="https://www.youtube.com/watch?v=... or https://youtu.be/..."
                  value={youtubeUrl}
                  onChange={(e) => {
                    setYoutubeUrl(e.target.value);
                    setYtError('');
                  }}
                  onBlur={(e) => handleFetchYtInfo(e.target.value)}
                  style={{ flex: 1 }}
                />
                <button
                  type="button"
                  className="btn-secondary"
                  onClick={() => handleFetchYtInfo(youtubeUrl)}
                  disabled={fetchingYt || !youtubeUrl.trim()}
                >
                  {fetchingYt ? 'Fetching...' : 'Load Info'}
                </button>
              </div>

              {/* YouTube Error Alert */}
              {ytError && (
                <div style={{
                  padding: '12px 16px',
                  borderRadius: '10px',
                  background: 'rgba(239, 68, 68, 0.15)',
                  border: '1px solid rgba(239, 68, 68, 0.3)',
                  color: '#F87171',
                  fontSize: '0.85rem',
                  display: 'flex',
                  alignItems: 'center',
                  gap: '8px',
                }}>
                  <AlertCircle size={18} />
                  <span>{ytError}</span>
                </div>
              )}

              {/* YouTube Preview Card */}
              {ytInfo && (
                <div style={{
                  display: 'flex',
                  gap: '16px',
                  padding: '16px',
                  background: 'rgba(255, 255, 255, 0.03)',
                  borderRadius: '12px',
                  border: '1px solid var(--border-color)',
                  alignItems: 'center',
                }}>
                  <img
                    src={ytInfo.thumbnail}
                    alt={ytInfo.title}
                    style={{ width: '120px', height: '68px', objectFit: 'cover', borderRadius: '8px' }}
                  />
                  <div style={{ flex: 1, minWidth: 0 }}>
                    <h4 style={{ color: '#FFF', fontSize: '0.95rem', fontWeight: 600, whiteSpace: 'nowrap', overflow: 'hidden', textOverflow: 'ellipsis', marginBottom: '4px' }}>
                      {ytInfo.title}
                    </h4>
                    <div style={{ display: 'flex', gap: '16px', fontSize: '0.8rem', color: 'var(--text-muted)' }}>
                      <span style={{ display: 'flex', alignItems: 'center', gap: '4px' }}>
                        <User size={12} />
                        {ytInfo.channel}
                      </span>
                      <span style={{ display: 'flex', alignItems: 'center', gap: '4px' }}>
                        <Clock size={12} />
                        {ytInfo.duration_formatted}
                      </span>
                    </div>
                  </div>
                  <CheckCircle2 size={24} color="var(--accent-emerald)" />
                </div>
              )}
            </div>
          )}

          {/* Reframe Layout Preview */}
          <div className="glass-panel" style={{ padding: '24px' }}>
            <h3 style={{ fontSize: '1.05rem', fontWeight: 700, color: '#FFF', marginBottom: '16px' }}>
              Select 9:16 Vertical Reframe Mode
            </h3>

            <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(140px, 1fr))', gap: '12px' }}>
              {[
                { id: 'fit_blur', name: 'Fit + Blur BG', desc: '16:9 padded with blurred background (Recommended)' },
                { id: 'fit', name: 'Letterbox Fit', desc: 'Solid black bars top & bottom' },
                { id: 'face', name: 'Face Tracking', desc: 'OpenCV dynamic face detection crop' },
                { id: 'center', name: 'Center Crop', desc: 'Static 9:16 center crop' },
              ].map((mode) => (
                <div
                  key={mode.id}
                  onClick={() => setReframeStrategy(mode.id as any)}
                  style={{
                    padding: '16px',
                    borderRadius: '12px',
                    border: reframeStrategy === mode.id ? '2px solid var(--accent-pink)' : '1px solid var(--border-color)',
                    background: reframeStrategy === mode.id ? 'rgba(236, 72, 153, 0.12)' : 'rgba(255, 255, 255, 0.02)',
                    cursor: 'pointer',
                    transition: 'all 0.2s ease',
                  }}
                >
                  <h4 style={{ fontSize: '0.9rem', color: '#FFF', marginBottom: '4px' }}>{mode.name}</h4>
                  <p style={{ fontSize: '0.75rem', color: 'var(--text-muted)' }}>{mode.desc}</p>
                </div>
              ))}
            </div>
          </div>

          {/* Subtitle Style & Position Studio */}
          <CaptionStyleEditor value={captionStyle} onChange={setCaptionStyle} />
        </div>

        {/* Controls Sidebar */}
        <div style={{ display: 'flex', flexDirection: 'column', gap: '24px' }}>
          <div className="glass-panel" style={{ padding: '24px' }}>
            <h3 style={{ fontSize: '1.05rem', fontWeight: 700, color: '#FFF', marginBottom: '16px', display: 'flex', alignItems: 'center', gap: '8px' }}>
              <Sliders size={18} color="var(--accent-pink)" />
              <span>Clip Extraction Criteria</span>
            </h3>

            <div style={{ marginBottom: '16px' }}>
              <label className="label">Min Duration: {minDuration}s</label>
              <input
                type="range"
                min="15"
                max="90"
                step="5"
                value={minDuration}
                onChange={(e) => setMinDuration(parseInt(e.target.value))}
                style={{ width: '100%' }}
              />
            </div>

            <div style={{ marginBottom: '16px' }}>
              <label className="label">Max Duration: {maxDuration}s</label>
              <input
                type="range"
                min="30"
                max="180"
                step="5"
                value={maxDuration}
                onChange={(e) => setMaxDuration(parseInt(e.target.value))}
                style={{ width: '100%' }}
              />
            </div>

            <div>
              <label className="label">Gemini Virality Score Cutoff: {scoreThreshold}/10</label>
              <input
                type="range"
                min="1"
                max="10"
                value={scoreThreshold}
                onChange={(e) => setScoreThreshold(parseInt(e.target.value))}
                style={{ width: '100%' }}
              />
              <span style={{ fontSize: '0.75rem', color: 'var(--text-dim)' }}>Higher score = stricter filter (only best viral clips)</span>
            </div>
          </div>

          <button
            type="submit"
            className="btn-primary"
            disabled={
              submitting ||
              uploading ||
              fetchingYt ||
              (inputSource === 'file' && !uploadedFilename) ||
              (inputSource === 'youtube' && (!youtubeUrl.trim() || !!ytError))
            }
            style={{ width: '100%', padding: '16px', fontSize: '1rem', justifyContent: 'center' }}
          >
            <Scissors size={20} />
            <span>{submitting ? 'Submitting Clip Job...' : 'Extract Viral Shorts'}</span>
          </button>
        </div>
      </form>
    </div>
  );
};
