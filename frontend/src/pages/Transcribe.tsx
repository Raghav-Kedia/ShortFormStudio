import React, { useState } from 'react';
import { FileText, Upload, Copy, Download, CheckCircle2, Globe, Languages, Sparkles } from 'lucide-react';
import { uploadFile, transcribeMedia, TranscribeResponse } from '../api';
import { Header } from '../components/Header';

export const Transcribe: React.FC = () => {
  const [selectedFile, setSelectedFile] = useState<File | null>(null);
  const [uploadedFilename, setUploadedFilename] = useState('');
  const [uploading, setUploading] = useState(false);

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

  const handleTranscribe = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!uploadedFilename) {
      alert('Please upload an audio or video file first.');
      return;
    }

    setTranscribing(true);
    setResult(null);

    try {
      const res = await transcribeMedia(uploadedFilename, language, task);
      setResult(res);
    } catch (err) {
      alert('Transcription failed. Please try again.');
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
        subtitle="Extract full text transcripts, word timestamps, and SRT/VTT subtitles from any audio or video"
      />

      <div style={{ display: 'grid', gridTemplateColumns: '1fr 360px', gap: '28px', marginBottom: '40px' }}>
        <form onSubmit={handleTranscribe} style={{ display: 'flex', flexDirection: 'column', gap: '24px' }}>
          {/* File Upload Area */}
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
            disabled={transcribing || uploading || !uploadedFilename}
            style={{ padding: '16px', fontSize: '1rem', justifyContent: 'center' }}
          >
            <Sparkles size={20} />
            <span>{transcribing ? 'Processing Whisper AI Transcription...' : 'Start AI Transcription'}</span>
          </button>
        </form>

        {/* Informational Panel */}
        <div style={{ display: 'flex', flexDirection: 'column', gap: '20px' }}>
          <div className="glass-panel" style={{ padding: '24px' }}>
            <h3 style={{ fontSize: '1.05rem', fontWeight: 700, color: '#FFF', marginBottom: '12px', display: 'flex', alignItems: 'center', gap: '8px' }}>
              <Languages size={18} color="var(--accent-purple)" />
              <span>Whisper AI Power</span>
            </h3>
            <p style={{ fontSize: '0.85rem', color: 'var(--text-muted)', lineHeight: '1.6' }}>
              Utilizes <strong>faster-whisper</strong> for high-precision speech recognition. Automatically detects spoken language or translates foreign audio directly into English script.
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
