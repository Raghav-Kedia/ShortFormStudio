import React, { useState } from 'react';
import { Subtitles, Upload, Film, CheckCircle2 } from 'lucide-react';
import { uploadFile, createCaptionJob } from '../api';
import { Header } from '../components/Header';

interface AutoCaptionProps {
  onJobSubmitted: () => void;
}

export const AutoCaption: React.FC<AutoCaptionProps> = ({ onJobSubmitted }) => {
  const [selectedFile, setSelectedFile] = useState<File | null>(null);
  const [uploadedFilename, setUploadedFilename] = useState('');
  const [uploading, setUploading] = useState(false);
  const [position, setPosition] = useState<'bottom' | 'middle' | 'center' | 'top'>('bottom');
  const [highlightColor, setHighlightColor] = useState('&H0000D7FF&');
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
      await createCaptionJob({
        video_filename: uploadedFilename,
        caption_style: {
          position,
          highlight_color_ass: highlightColor,
          font_name: 'Impact',
          max_words_per_line: 4,
        },
      });
      onJobSubmitted();
    } catch (err) {
      alert('Failed to submit auto-caption job');
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <div>
      <Header
        title="Video Auto Captioning"
        subtitle="Upload any video (9:16 vertical or landscape) to transcribe & burn animated word-level subtitles"
      />

      <form onSubmit={handleSubmit} style={{ maxWidth: '700px', display: 'flex', flexDirection: 'column', gap: '24px' }}>
        {/* Drag and Drop File Upload Area */}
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
            background: 'rgba(6, 182, 212, 0.15)',
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'center',
            margin: '0 auto 16px auto',
          }}>
            {uploadedFilename ? <CheckCircle2 size={32} color="var(--accent-emerald)" /> : <Upload size={32} color="var(--accent-cyan)" />}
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
              <h3 style={{ fontSize: '1.1rem', color: '#FFF', marginBottom: '4px' }}>Drop Video File Here or Click to Browse</h3>
              <p style={{ fontSize: '0.85rem', color: 'var(--text-muted)' }}>Supports MP4, MOV, MKV, AVI files</p>
            </div>
          )}
        </div>

        {/* Caption Customization Options */}
        <div className="glass-panel" style={{ padding: '24px' }}>
          <h3 style={{ fontSize: '1.05rem', fontWeight: 700, color: '#FFF', marginBottom: '16px' }}>Caption Style Configuration</h3>

          <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '16px' }}>
            <div>
              <label className="label">Subtitles Position</label>
              <select
                className="select-field"
                value={position}
                onChange={(e) => setPosition(e.target.value as any)}
              >
                <option value="bottom">Bottom (Standard)</option>
                <option value="middle">Middle / Speaker Level</option>
                <option value="top">Top</option>
              </select>
            </div>

            <div>
              <label className="label">Active Word Highlight Color</label>
              <select
                className="select-field"
                value={highlightColor}
                onChange={(e) => setHighlightColor(e.target.value)}
              >
                <option value="&H0000D7FF&">Yellow (&H0000D7FF&)</option>
                <option value="&H00FF9000&">Cyan (&H00FF9000&)</option>
                <option value="&H0000FF00&">Green (&H0000FF00&)</option>
                <option value="&H000000FF&">Red (&H000000FF&)</option>
              </select>
            </div>
          </div>
        </div>

        {/* Action button */}
        <button
          type="submit"
          className="btn-primary"
          disabled={submitting || uploading || !uploadedFilename}
          style={{ padding: '16px', fontSize: '1rem', justifyContent: 'center' }}
        >
          <Subtitles size={20} />
          <span>{submitting ? 'Submitting Caption Job...' : 'Start Auto-Captioning'}</span>
        </button>
      </form>
    </div>
  );
};
