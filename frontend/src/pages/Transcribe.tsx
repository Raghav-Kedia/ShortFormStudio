import React, { useState } from 'react';
import { FileText, Upload, Copy, Download, CheckCircle2, Globe, Languages, Sparkles, Youtube, Link as LinkIcon, AlertCircle, Clock, User } from 'lucide-react';
import { uploadFile, transcribeMedia, fetchYouTubeInfo, TranscribeResponse, YouTubeInfoResponse } from '../api';
import { Header } from '../components/Header';

export const Transcribe: React.FC = () => {
  const [inputSource, setInputSource] = useState<'file' | 'youtube'>('file');

  // File state
  const [selectedFile, setSelectedFile] = useState<File | null>(null);
  const [uploadedFilename, setUploadedFilename] = useState('');
  const [uploading, setUploading] = useState(false);

  // YouTube state
  const [youtubeUrl, setYoutubeUrl] = useState('');
  const [ytInfo, setYtInfo] = useState<YouTubeInfoResponse | null>(null);
  const [fetchingYt, setFetchingYt] = useState(false);
  const [ytError, setYtError] = useState('');

  // Transcription options & result
  const [language, setLanguage] = useState('auto');
  const [task, setTask] = useState<'transcribe' | 'translate'>('transcribe');
  const [transcribing, setTranscribing] = useState(false);
  const [result, setResult] = useState<TranscribeResponse | null>(null);
  const [copied, setCopied] = useState(false);
  const [activeTab, setActiveTab] = useState<'text' | 'segments' | 'srt'>('text');

  const handleFileChange = async (e: React.ChangeEvent<HTMLInputElement>) => {
    if (!e.target.files || e.target.files.length === 0) return;
    const file = e.target.files[0];
    setSelectedFile(file);
    setResult(null);

    setUploading(true);
    try {
      const res = await uploadFile(file);
      setUploadedFilename(res.filename);
    } catch (err) {
      alert('Failed to upload file for transcription');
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

  const handleTranscribe = async (e: React.FormEvent) => {
    e.preventDefault();
    if (inputSource === 'file' && !uploadedFilename) {
      alert('Please upload an audio or video file first.');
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

    setTranscribing(true);
    setResult(null);

    try {
      const params = inputSource === 'file'
        ? { filename: uploadedFilename }
        : { youtube_url: youtubeUrl.trim() };
      const res = await transcribeMedia(params, language, task);
      setResult(res);
    } catch (err: any) {
      alert(err.message || 'Transcription failed. Please try again.');
    } finally {
      setTranscribing(false);
    }
  };

  const downloadFile = (content: string, filename: string, type: string) => {
    const blob = new Blob([content], { type });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = filename;
    a.click();
    URL.revokeObjectURL(url);
  };

  const handleCopyText = () => {
    if (!result) return;
    navigator.clipboard.writeText(result.text);
    setCopied(true);
    setTimeout(() => setCopied(false), 2000);
  };

  return (
    <div>
      <Header
        title="AI Media Transcription & Translation Studio"
        subtitle="Extract full text transcripts, word timestamps, and SRT/VTT subtitles from local files or YouTube videos"
      />

      <div style={{ display: 'grid', gridTemplateColumns: '1fr 360px', gap: '28px', marginBottom: '40px' }}>
        <form onSubmit={handleTranscribe} style={{ display: 'flex', flexDirection: 'column', gap: '24px' }}>
          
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
                background: inputSource === 'file' ? 'var(--accent-purple)' : 'transparent',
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
              <span>Local File Upload</span>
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
              <span>YouTube Link</span>
            </button>
          </div>

          {/* Input Source Panel: File Upload */}
          {inputSource === 'file' && (
            <div className="glass-panel" style={{ padding: '36px', textAlign: 'center', position: 'relative' }}>
              <input
                type="file"
                accept="video/*,audio/*"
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
                background: 'rgba(124, 58, 237, 0.15)',
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'center',
                margin: '0 auto 16px auto',
              }}>
                {uploadedFilename ? <CheckCircle2 size={32} color="var(--accent-emerald)" /> : <Upload size={32} color="var(--accent-purple)" />}
              </div>

              {selectedFile ? (
                <div>
                  <h3 style={{ fontSize: '1.1rem', color: '#FFF' }}>{selectedFile.name}</h3>
                  <p style={{ fontSize: '0.85rem', color: 'var(--text-muted)', marginTop: '4px' }}>
                    {(selectedFile.size / (1024 * 1024)).toFixed(2)} MB — {uploading ? 'Uploading...' : 'File Ready'}
                  </p>
                </div>
              ) : (
                <div>
                  <h3 style={{ fontSize: '1.1rem', color: '#FFF', marginBottom: '4px' }}>Drop Audio or Video File Here</h3>
                  <p style={{ fontSize: '0.85rem', color: 'var(--text-muted)' }}>Supports MP4, MOV, WAV, MP3, M4A, MKV</p>
                </div>
              )}
            </div>
          )}

          {/* Input Source Panel: YouTube URL */}
          {inputSource === 'youtube' && (
            <div className="glass-panel" style={{ padding: '28px' }}>
              <label className="label" style={{ marginBottom: '8px', display: 'flex', alignItems: 'center', gap: '6px' }}>
                <LinkIcon size={16} color="#FF0000" />
                <span>Paste YouTube Video URL</span>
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

          {/* Settings Card */}
          <div className="glass-panel" style={{ padding: '24px' }}>
            <h3 style={{ fontSize: '1.05rem', fontWeight: 700, color: '#FFF', marginBottom: '16px', display: 'flex', alignItems: 'center', gap: '8px' }}>
              <Globe size={18} color="var(--accent-cyan)" />
              <span>Transcription Settings</span>
            </h3>

            <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '16px' }}>
              <div>
                <label className="label">Spoken Language</label>
                <select
                  className="select-field"
                  value={language}
                  onChange={(e) => setLanguage(e.target.value)}
                >
                  <option value="auto">Auto-Detect Language (99+ Languages)</option>
                  <option value="en">English</option>
                  <option value="hi">Hindi</option>
                  <option value="es">Spanish</option>
                  <option value="fr">French</option>
                  <option value="de">German</option>
                  <option value="ja">Japanese</option>
                  <option value="zh">Chinese (Mandarin)</option>
                  <option value="pt">Portuguese</option>
                  <option value="ar">Arabic</option>
                </select>
              </div>

              <div>
                <label className="label">Task Mode</label>
                <select
                  className="select-field"
                  value={task}
                  onChange={(e) => setTask(e.target.value as any)}
                >
                  <option value="transcribe">Transcribe Spoken Language</option>
                  <option value="translate">Auto-Translate to English</option>
                </select>
              </div>
            </div>
          </div>

          <button
            type="submit"
            className="btn-primary"
            disabled={
              transcribing ||
              uploading ||
              fetchingYt ||
              (inputSource === 'file' && !uploadedFilename) ||
              (inputSource === 'youtube' && (!youtubeUrl.trim() || !!ytError))
            }
            style={{ padding: '16px', fontSize: '1rem', justifyContent: 'center' }}
          >
            <Sparkles size={20} />
            <span>
              {transcribing
                ? inputSource === 'youtube'
                  ? 'Downloading YouTube Audio & Transcribing...'
                  : 'Processing Whisper AI Transcription...'
                : 'Start AI Transcription'}
            </span>
          </button>
        </form>

        {/* Informational Panel */}
        <div style={{ display: 'flex', flexDirection: 'column', gap: '20px' }}>
          <div className="glass-panel" style={{ padding: '24px' }}>
            <h3 style={{ fontSize: '1.05rem', fontWeight: 700, color: '#FFF', marginBottom: '12px', display: 'flex', alignItems: 'center', gap: '8px' }}>
              <Languages size={18} color="var(--accent-purple)" />
              <span>Whisper AI & YouTube Power</span>
            </h3>
            <p style={{ fontSize: '0.85rem', color: 'var(--text-muted)', lineHeight: '1.6' }}>
              Utilizes <strong>faster-whisper</strong> and direct high-speed YouTube audio streaming. Automatically deletes temporary audio files after transcription to save local disk space. Max 2-hour duration limit enforced.
            </p>
          </div>
        </div>
      </div>

      {/* Results View */}
      {result && (
        <div className="glass-panel" style={{ padding: '28px' }}>
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '20px', flexWrap: 'wrap', gap: '12px' }}>
            <div>
              <div style={{ display: 'flex', alignItems: 'center', gap: '10px', marginBottom: '4px' }}>
                <span className="badge badge-completed">
                  <Globe size={12} />
                  LANGUAGE: {result.detected_language.toUpperCase()} ({(result.language_probability * 100).toFixed(1)}%)
                </span>
                <span style={{ fontSize: '0.8rem', color: 'var(--text-dim)' }}>
                  DURATION: {result.duration}s
                </span>
              </div>
              <h2 style={{ fontSize: '1.3rem', fontWeight: 800, color: '#FFF' }}>Transcription Completed</h2>
            </div>

            <div style={{ display: 'flex', gap: '8px', flexWrap: 'wrap' }}>
              <button className="btn-secondary" onClick={handleCopyText}>
                <Copy size={16} />
                <span>{copied ? 'Copied!' : 'Copy Full Text'}</span>
              </button>
              <button className="btn-secondary" onClick={() => downloadFile(result.text, 'transcript.txt', 'text/plain')}>
                <Download size={16} />
                <span>TXT</span>
              </button>
              <button className="btn-secondary" onClick={() => downloadFile(result.srt, 'captions.srt', 'text/plain')}>
                <Download size={16} />
                <span>SRT</span>
              </button>
              <button className="btn-secondary" onClick={() => downloadFile(result.vtt, 'captions.vtt', 'text/plain')}>
                <Download size={16} />
                <span>VTT</span>
              </button>
              <button className="btn-secondary" onClick={() => downloadFile(JSON.stringify(result, null, 2), 'transcript.json', 'application/json')}>
                <Download size={16} />
                <span>JSON</span>
              </button>
            </div>
          </div>

          {/* View Tabs */}
          <div style={{ display: 'flex', gap: '12px', borderBottom: '1px solid var(--border-color)', marginBottom: '20px' }}>
            {[
              { id: 'text', label: 'Full Script Text' },
              { id: 'segments', label: 'Timestamped Segments' },
              { id: 'srt', label: 'SRT Subtitles' },
            ].map((t) => (
              <button
                key={t.id}
                onClick={() => setActiveTab(t.id as any)}
                style={{
                  padding: '10px 16px',
                  background: 'none',
                  border: 'none',
                  borderBottom: activeTab === t.id ? '2px solid var(--accent-cyan)' : '2px solid transparent',
                  color: activeTab === t.id ? '#FFF' : 'var(--text-muted)',
                  fontWeight: activeTab === t.id ? 600 : 400,
                  cursor: 'pointer',
                }}
              >
                {t.label}
              </button>
            ))}
          </div>

          {/* Tab Content */}
          {activeTab === 'text' && (
            <textarea
              className="textarea-field"
              rows={12}
              readOnly
              value={result.text}
              style={{ fontFamily: 'var(--font-body)', fontSize: '0.95rem', lineHeight: '1.7' }}
            />
          )}

          {activeTab === 'segments' && (
            <div style={{ display: 'flex', flexDirection: 'column', gap: '12px', maxHeight: '500px', overflowY: 'auto' }}>
              {result.segments.map((seg) => (
                <div key={seg.id} style={{ padding: '14px', background: 'rgba(255, 255, 255, 0.03)', borderRadius: '10px', border: '1px solid var(--border-color)' }}>
                  <div style={{ fontSize: '0.75rem', color: 'var(--accent-cyan)', fontWeight: 600, marginBottom: '4px' }}>
                    [{seg.start.toFixed(2)}s - {seg.end.toFixed(2)}s]
                  </div>
                  <p style={{ color: '#FFF', fontSize: '0.95rem' }}>{seg.text}</p>
                </div>
              ))}
            </div>
          )}

          {activeTab === 'srt' && (
            <textarea
              className="textarea-field"
              rows={12}
              readOnly
              value={result.srt}
              style={{ fontFamily: 'monospace', fontSize: '0.85rem' }}
            />
          )}
        </div>
      )}
    </div>
  );
};
