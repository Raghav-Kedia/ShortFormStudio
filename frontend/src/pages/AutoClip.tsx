import React, { useState } from 'react';
import { Scissors, Upload, CheckCircle2, Sliders } from 'lucide-react';
import { uploadFile, createClipJob } from '../api';
import { Header } from '../components/Header';

interface AutoClipProps {
  onJobSubmitted: () => void;
}

export const AutoClip: React.FC<AutoClipProps> = ({ onJobSubmitted }) => {
  const [selectedFile, setSelectedFile] = useState<File | null>(null);
  const [uploadedFilename, setUploadedFilename] = useState('');
  const [uploading, setUploading] = useState(false);

  const [minDuration, setMinDuration] = useState(30);
  const [maxDuration, setMaxDuration] = useState(60);
  const [scoreThreshold, setScoreThreshold] = useState(6);
  const [reframeStrategy, setReframeStrategy] = useState<'fit_blur' | 'fit' | 'face' | 'center'>('fit_blur');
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

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!uploadedFilename) {
      alert('Please upload a video file first.');
      return;
    }

    setSubmitting(true);
    try {
      await createClipJob({
        video_filename: uploadedFilename,
        min_duration: minDuration,
        max_duration: maxDuration,
        score_threshold: scoreThreshold,
        reframe_strategy: reframeStrategy,
      });
      onJobSubmitted();
    } catch (err) {
      alert('Failed to submit auto-clip job');
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <div>
      <Header
        title="AI Auto Clip & Reframe"
        subtitle="Extract viral standalone 9:16 shorts from long podcasts/interviews using Gemini AI scoring"
      />

      <form onSubmit={handleSubmit} style={{ display: 'grid', gridTemplateColumns: '1fr 360px', gap: '28px' }}>
        <div style={{ display: 'flex', flexDirection: 'column', gap: '24px' }}>
          {/* File Drop Area */}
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
            disabled={submitting || uploading || !uploadedFilename}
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
