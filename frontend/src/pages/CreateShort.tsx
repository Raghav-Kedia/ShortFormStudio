import React, { useState, useEffect } from 'react';
import { Sparkles, Mic, Palette, Film, Play } from 'lucide-react';
import { createRenderJob, fetchVoices, fetchSegments, BrollSegmentResponse } from '../api';
import { Header } from '../components/Header';

interface CreateShortProps {
  onJobSubmitted: () => void;
}

export const CreateShort: React.FC<CreateShortProps> = ({ onJobSubmitted }) => {
  const [scriptText, setScriptText] = useState('');
  const [voiceId, setVoiceId] = useState('af_heart');
  const [voiceSpeed, setVoiceSpeed] = useState(1.0);
  const [voices, setVoices] = useState<string[]>([]);
  const [segments, setSegments] = useState<BrollSegmentResponse[]>([]);
  const [selectedSegment, setSelectedSegment] = useState('');
  const [position, setPosition] = useState<'bottom' | 'middle' | 'center' | 'top'>('bottom');
  const [highlightColor, setHighlightColor] = useState('&H0000D7FF&');
  const [submitting, setSubmitting] = useState(false);

  useEffect(() => {
    fetchVoices().then(setVoices).catch(console.error);
    fetchSegments().then(setSegments).catch(console.error);
  }, []);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!scriptText.trim()) {
      alert('Please enter a script text.');
      return;
    }

    setSubmitting(true);
    try {
      await createRenderJob({
        script_text: scriptText,
        voice_id: voiceId,
        voice_speed: voiceSpeed,
        segment_file: selectedSegment || undefined,
        caption_style: {
          position,
          highlight_color_ass: highlightColor,
          font_name: 'Impact',
          max_words_per_line: 4,
        },
      });
      onJobSubmitted();
    } catch (err) {
      alert('Failed to submit short generation job.');
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <div>
      <Header
        title="Script to Short Generator"
        subtitle="Turn plain narration text into complete, professionally captioned 9:16 vertical short videos"
      />

      <form onSubmit={handleSubmit} style={{ display: 'grid', gridTemplateColumns: '1fr 340px', gap: '28px' }}>
        <div style={{ display: 'flex', flexDirection: 'column', gap: '24px' }}>
          {/* Script Input Card */}
          <div className="glass-panel" style={{ padding: '24px' }}>
            <label className="label" style={{ fontSize: '1rem', fontWeight: 600, color: '#FFF', marginBottom: '10px' }}>
              Narration Script (.TXT content)
            </label>
            <textarea
              className="textarea-field"
              rows={8}
              placeholder="Paste your viral script here... E.g., 'Did you know that honey never spoils? Archaeologists found 3000 year old honey in Egyptian tombs!'"
              value={scriptText}
              onChange={(e) => setScriptText(e.target.value)}
              style={{ resize: 'vertical' }}
            />
            <div style={{ display: 'flex', justifyContent: 'space-between', marginTop: '8px', fontSize: '0.8rem', color: 'var(--text-dim)' }}>
              <span>Word count: {scriptText.trim().split(/\s+/).filter(Boolean).length} words</span>
              <span>Estimated duration: ~{Math.ceil(scriptText.trim().split(/\s+/).filter(Boolean).length / 2.5)}s</span>
            </div>
          </div>

          {/* Style & Caption Settings */}
          <div className="glass-panel" style={{ padding: '24px' }}>
            <h3 style={{ fontSize: '1.05rem', fontWeight: 700, color: '#FFF', marginBottom: '16px', display: 'flex', alignItems: 'center', gap: '8px' }}>
              <Palette size={18} color="var(--accent-cyan)" />
              <span>Animated Caption Style</span>
            </h3>

            <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '16px' }}>
              <div>
                <label className="label">Caption Position</label>
                <select
                  className="select-field"
                  value={position}
                  onChange={(e) => setPosition(e.target.value as any)}
                >
                  <option value="bottom">Bottom (Default)</option>
                  <option value="middle">Middle / Center</option>
                  <option value="top">Top</option>
                </select>
              </div>

              <div>
                <label className="label">Highlight Active Word Color</label>
                <select
                  className="select-field"
                  value={highlightColor}
                  onChange={(e) => setHighlightColor(e.target.value)}
                >
                  <option value="&H0000D7FF&">Electric Yellow (&H0000D7FF&)</option>
                  <option value="&H00FF9000&">Cyan Glow (&H00FF9000&)</option>
                  <option value="&H0000FF00&">Neon Green (&H0000FF00&)</option>
                  <option value="&H000000FF&">Hot Red (&H000000FF&)</option>
                </select>
              </div>
            </div>
          </div>
        </div>

        {/* Sidebar Controls */}
        <div style={{ display: 'flex', flexDirection: 'column', gap: '24px' }}>
          {/* Voice Settings Card */}
          <div className="glass-panel" style={{ padding: '24px' }}>
            <h3 style={{ fontSize: '1.05rem', fontWeight: 700, color: '#FFF', marginBottom: '16px', display: 'flex', alignItems: 'center', gap: '8px' }}>
              <Mic size={18} color="var(--accent-purple)" />
              <span>Kokoro Voice Synthesis</span>
            </h3>

            <div style={{ marginBottom: '16px' }}>
              <label className="label">Voice Model</label>
              <select
                className="select-field"
                value={voiceId}
                onChange={(e) => setVoiceId(e.target.value)}
              >
                {voices.map((v) => (
                  <option key={v} value={v}>
                    {v} {v.startsWith('af_') ? '(Female US)' : v.startsWith('am_') ? '(Male US)' : '(UK)'}
                  </option>
                ))}
              </select>
            </div>

            <div>
              <label className="label">Speech Speed: {voiceSpeed}x</label>
              <input
                type="range"
                min="0.8"
                max="1.5"
                step="0.05"
                value={voiceSpeed}
                onChange={(e) => setVoiceSpeed(parseFloat(e.target.value))}
                style={{ width: '100%' }}
              />
            </div>
          </div>

          {/* Footage Segment Selector Card */}
          <div className="glass-panel" style={{ padding: '24px' }}>
            <h3 style={{ fontSize: '1.05rem', fontWeight: 700, color: '#FFF', marginBottom: '16px', display: 'flex', alignItems: 'center', gap: '8px' }}>
              <Film size={18} color="var(--accent-pink)" />
              <span>Background B-Roll</span>
            </h3>

            <div>
              <label className="label">Select Segment Clip</label>
              <select
                className="select-field"
                value={selectedSegment}
                onChange={(e) => setSelectedSegment(e.target.value)}
              >
                <option value="">Random Segment Pick (Recommended)</option>
                {segments.map((seg) => (
                  <option key={seg.filename} value={seg.filename}>
                    {seg.filename} ({(seg.size_bytes / (1024 * 1024)).toFixed(1)} MB)
                  </option>
                ))}
              </select>
            </div>
          </div>

          {/* Submit Action */}
          <button
            type="submit"
            className="btn-primary"
            disabled={submitting || !scriptText.trim()}
            style={{ width: '100%', padding: '16px', fontSize: '1rem', justifyContent: 'center' }}
          >
            <Sparkles size={20} />
            <span>{submitting ? 'Submitting Job...' : 'Generate Short Video'}</span>
          </button>
        </div>
      </form>
    </div>
  );
};
