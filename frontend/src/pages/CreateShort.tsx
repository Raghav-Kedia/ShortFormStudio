import React, { useState, useEffect } from 'react';
import { Sparkles, Mic, Film } from 'lucide-react';
import { createRenderJob, fetchVoices, fetchSegments, BrollSegmentResponse, CaptionStyleConfig } from '../api';
import { Header } from '../components/Header';
import { CaptionStyleEditor } from '../components/CaptionStyleEditor';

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
  
  const [captionStyle, setCaptionStyle] = useState<CaptionStyleConfig>({
    font_name: 'Impact',
    position: 'custom',
    vertical_pct: 78,
    highlight_color_ass: '&H0000D7FF&',
    max_words_per_line: 4,
  });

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
        caption_style: captionStyle,
      });
      onJobSubmitted();
    } catch (err: any) {
      alert(err.message || 'Failed to submit short generation job.');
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
              rows={6}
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

          {/* Style & Caption Studio */}
          <CaptionStyleEditor value={captionStyle} onChange={setCaptionStyle} />
        </div>

        {/* Controls Sidebar */}
        <div style={{ display: 'flex', flexDirection: 'column', gap: '24px' }}>
          <div className="glass-panel" style={{ padding: '24px' }}>
            <h3 style={{ fontSize: '1.05rem', fontWeight: 700, color: '#FFF', marginBottom: '16px', display: 'flex', alignItems: 'center', gap: '8px' }}>
              <Mic size={18} color="var(--accent-purple)" />
              <span>Voiceover Settings</span>
            </h3>

            <div style={{ marginBottom: '16px' }}>
              <label className="label">Kokoro Voice Model</label>
              <select
                className="select-field"
                value={voiceId}
                onChange={(e) => setVoiceId(e.target.value)}
              >
                {voices.map((v) => (
                  <option key={v} value={v}>{v}</option>
                ))}
              </select>
            </div>

            <div>
              <label className="label">Voice Speed: {voiceSpeed}x</label>
              <input
                type="range"
                min="0.75"
                max="1.5"
                step="0.05"
                value={voiceSpeed}
                onChange={(e) => setVoiceSpeed(parseFloat(e.target.value))}
                style={{ width: '100%' }}
              />
            </div>
          </div>

          <div className="glass-panel" style={{ padding: '24px' }}>
            <h3 style={{ fontSize: '1.05rem', fontWeight: 700, color: '#FFF', marginBottom: '16px', display: 'flex', alignItems: 'center', gap: '8px' }}>
              <Film size={18} color="var(--accent-pink)" />
              <span>B-Roll Background Selection</span>
            </h3>

            <div>
              <label className="label">Specific Clip Segment</label>
              <select
                className="select-field"
                value={selectedSegment}
                onChange={(e) => setSelectedSegment(e.target.value)}
              >
                <option value="">Auto-Select Random Clip Segment</option>
                {segments.map((s) => (
                  <option key={s.filename} value={s.filename}>
                    {s.filename} ({s.duration_seconds ? `${s.duration_seconds.toFixed(0)}s` : '60s'})
                  </option>
                ))}
              </select>
            </div>
          </div>

          <button
            type="submit"
            className="btn-primary"
            disabled={submitting || !scriptText.trim()}
            style={{ width: '100%', padding: '16px', fontSize: '1rem', justifyContent: 'center' }}
          >
            <Sparkles size={20} />
            <span>{submitting ? 'Submitting Short Job...' : 'Generate Short Video'}</span>
          </button>
        </div>
      </form>
    </div>
  );
};
