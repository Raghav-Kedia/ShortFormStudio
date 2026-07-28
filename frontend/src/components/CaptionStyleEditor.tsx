import React, { useState, useRef, useEffect } from 'react';
import { Sliders, Type, Palette, MoveVertical, Sparkles } from 'lucide-react';
import { CaptionStyleConfig } from '../api';

interface CaptionStyleEditorProps {
  value: CaptionStyleConfig;
  onChange: (newStyle: CaptionStyleConfig) => void;
}

const COLOR_PRESETS = [
  { name: 'Yellow', ass: '&H0000D7FF&', hex: '#FFD700' },
  { name: 'Cyan', ass: '&H00FFFF00&', hex: '#00FFFF' },
  { name: 'Emerald', ass: '&H0000FF00&', hex: '#00FF00' },
  { name: 'Pink', ass: '&H008000FF&', hex: '#FF0080' },
  { name: 'Red', ass: '&H000000FF&', hex: '#FF0000' },
  { name: 'White', ass: '&H00FFFFFF&', hex: '#FFFFFF' },
];

const FONT_OPTIONS = [
  'Impact',
  'Arial Black',
  'Trebuchet MS',
  'Montserrat',
  'Roboto',
  'Outfit',
  'Comic Sans MS',
  'Courier New',
];

export const CaptionStyleEditor: React.FC<CaptionStyleEditorProps> = ({ value, onChange }) => {
  const canvasRef = useRef<HTMLDivElement>(null);
  const [isDragging, setIsDragging] = useState(false);

  const verticalPct = value.vertical_pct ?? (
    value.position === 'top' ? 15 :
    value.position === 'middle' || value.position === 'center' ? 50 : 78
  );

  const handleUpdate = (updates: Partial<CaptionStyleConfig>) => {
    onChange({
      ...value,
      ...updates,
    });
  };

  const calculatePctFromY = (clientY: number) => {
    if (!canvasRef.current) return;
    const rect = canvasRef.current.getBoundingClientRect();
    const relativeY = clientY - rect.top;
    const pct = (relativeY / rect.height) * 100;
    const clampedPct = Math.min(92, Math.max(8, Math.round(pct * 10) / 10));
    handleUpdate({ vertical_pct: clampedPct, position: 'custom' });
  };

  const handleMouseDown = (e: React.MouseEvent) => {
    setIsDragging(true);
    calculatePctFromY(e.clientY);
  };

  const handleMouseMove = (e: React.MouseEvent) => {
    if (isDragging) {
      calculatePctFromY(e.clientY);
    }
  };

  const handleMouseUp = () => {
    setIsDragging(false);
  };

  useEffect(() => {
    const handleGlobalMouseUp = () => setIsDragging(false);
    const handleGlobalMouseMove = (e: MouseEvent) => {
      if (isDragging) {
        calculatePctFromY(e.clientY);
      }
    };

    if (isDragging) {
      window.addEventListener('mousemove', handleGlobalMouseMove);
      window.addEventListener('mouseup', handleGlobalMouseUp);
    }
    return () => {
      window.removeEventListener('mousemove', handleGlobalMouseMove);
      window.removeEventListener('mouseup', handleGlobalMouseUp);
    };
  }, [isDragging]);

  const activeColorObj = COLOR_PRESETS.find(c => c.ass === value.highlight_color_ass) || COLOR_PRESETS[0];

  return (
    <div className="glass-panel" style={{ padding: '24px' }}>
      <h3 style={{ fontSize: '1.05rem', fontWeight: 700, color: '#FFF', marginBottom: '16px', display: 'flex', alignItems: 'center', gap: '8px' }}>
        <Sliders size={18} color="var(--accent-cyan)" />
        <span>Caption Style & Position Studio</span>
      </h3>

      <div style={{ display: 'grid', gridTemplateColumns: '200px 1fr', gap: '24px', alignItems: 'start' }}>
        {/* Interactive 9:16 Canvas Preview */}
        <div style={{ display: 'flex', flexDirection: 'column', alignItems: 'center', gap: '8px' }}>
          <div
            ref={canvasRef}
            onMouseDown={handleMouseDown}
            onMouseMove={handleMouseMove}
            onMouseUp={handleMouseUp}
            style={{
              width: '180px',
              height: '320px',
              borderRadius: '16px',
              background: 'linear-gradient(180deg, #181825 0%, #0F0F17 100%)',
              border: isDragging ? '2px solid var(--accent-cyan)' : '2px solid var(--border-color)',
              position: 'relative',
              overflow: 'hidden',
              cursor: isDragging ? 'grabbing' : 'grab',
              userSelect: 'none',
              boxShadow: '0 8px 32px rgba(0,0,0,0.4)',
              transition: isDragging ? 'none' : 'border-color 0.2s ease',
            }}
          >
            {/* Grid Guidelines */}
            <div style={{ position: 'absolute', top: '15%', left: 0, right: 0, borderTop: '1px dashed rgba(255,255,255,0.08)' }} />
            <div style={{ position: 'absolute', top: '50%', left: 0, right: 0, borderTop: '1px dashed rgba(255,255,255,0.08)' }} />
            <div style={{ position: 'absolute', top: '78%', left: 0, right: 0, borderTop: '1px dashed rgba(255,255,255,0.08)' }} />

            {/* Drag Handle Indicator */}
            <div style={{
              position: 'absolute',
              top: `${verticalPct}%`,
              left: 0,
              right: 0,
              transform: 'translateY(-50%)',
              display: 'flex',
              flexDirection: 'column',
              alignItems: 'center',
              pointerEvents: 'none',
              padding: '0 8px',
            }}>
              {/* Active Subtitle Box */}
              <div style={{
                background: 'rgba(0, 0, 0, 0.75)',
                padding: '6px 10px',
                borderRadius: '8px',
                border: '1px solid rgba(255,255,255,0.15)',
                textAlign: 'center',
                fontFamily: value.font_name || 'Impact',
                fontWeight: 900,
                fontSize: '0.85rem',
                color: '#FFF',
                letterSpacing: '0.5px',
                textTransform: 'uppercase',
                boxShadow: '0 4px 12px rgba(0,0,0,0.5)',
                whiteSpace: 'nowrap',
              }}>
                VIRAL <span style={{ color: activeColorObj.hex, textShadow: `0 0 8px ${activeColorObj.hex}` }}>CAPTION</span> PREVIEW
              </div>
            </div>

            {/* Position Percentage Badge */}
            <div style={{
              position: 'absolute',
              bottom: '8px',
              right: '8px',
              background: 'rgba(0,0,0,0.6)',
              padding: '2px 8px',
              borderRadius: '6px',
              fontSize: '0.7rem',
              color: 'var(--accent-cyan)',
              fontWeight: 600,
              pointerEvents: 'none',
            }}>
              {verticalPct.toFixed(0)}%
            </div>
          </div>
          <span style={{ fontSize: '0.75rem', color: 'var(--text-dim)', textAlign: 'center' }}>
            Click & drag caption up/down
          </span>
        </div>

        {/* Customization Controls */}
        <div style={{ display: 'flex', flexDirection: 'column', gap: '20px' }}>
          
          {/* Vertical Position Slider & Presets */}
          <div>
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '8px' }}>
              <label className="label" style={{ display: 'flex', alignItems: 'center', gap: '6px' }}>
                <MoveVertical size={16} color="var(--accent-cyan)" />
                <span>Vertical Position ({verticalPct.toFixed(0)}% from Top)</span>
              </label>
            </div>
            
            <input
              type="range"
              min="10"
              max="90"
              step="1"
              value={verticalPct}
              onChange={(e) => handleUpdate({ vertical_pct: parseFloat(e.target.value), position: 'custom' })}
              style={{ width: '100%', marginBottom: '12px' }}
            />

            {/* Preset Buttons */}
            <div style={{ display: 'flex', gap: '8px', flexWrap: 'wrap' }}>
              {[
                { label: 'Top (15%)', pct: 15 },
                { label: 'Middle (50%)', pct: 50 },
                { label: 'Lower (78%)', pct: 78 },
                { label: 'Bottom (88%)', pct: 88 },
              ].map((p) => (
                <button
                  key={p.label}
                  type="button"
                  onClick={() => handleUpdate({ vertical_pct: p.pct, position: 'custom' })}
                  style={{
                    padding: '6px 12px',
                    borderRadius: '8px',
                    border: Math.abs(verticalPct - p.pct) < 3 ? '1px solid var(--accent-cyan)' : '1px solid var(--border-color)',
                    background: Math.abs(verticalPct - p.pct) < 3 ? 'rgba(0, 255, 255, 0.12)' : 'rgba(255, 255, 255, 0.03)',
                    color: Math.abs(verticalPct - p.pct) < 3 ? '#FFF' : 'var(--text-muted)',
                    fontSize: '0.75rem',
                    fontWeight: 600,
                    cursor: 'pointer',
                    transition: 'all 0.2s ease',
                  }}
                >
                  {p.label}
                </button>
              ))}
            </div>
          </div>

          {/* Font & Word Highlight Color Row */}
          <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '16px' }}>
            {/* Font Family Select */}
            <div>
              <label className="label" style={{ display: 'flex', alignItems: 'center', gap: '6px', marginBottom: '8px' }}>
                <Type size={16} color="var(--accent-purple)" />
                <span>Font Style</span>
              </label>
              <select
                className="select-field"
                value={value.font_name || 'Impact'}
                onChange={(e) => handleUpdate({ font_name: e.target.value })}
              >
                {FONT_OPTIONS.map((f) => (
                  <option key={f} value={f}>{f}</option>
                ))}
              </select>
            </div>

            {/* Active Word Highlight Color */}
            <div>
              <label className="label" style={{ display: 'flex', alignItems: 'center', gap: '6px', marginBottom: '8px' }}>
                <Palette size={16} color="var(--accent-pink)" />
                <span>Active Word Color</span>
              </label>
              <div style={{ display: 'flex', gap: '8px', alignItems: 'center' }}>
                {COLOR_PRESETS.map((c) => (
                  <button
                    key={c.name}
                    type="button"
                    title={c.name}
                    onClick={() => handleUpdate({ highlight_color_ass: c.ass })}
                    style={{
                      width: '28px',
                      height: '28px',
                      borderRadius: '50%',
                      background: c.hex,
                      border: value.highlight_color_ass === c.ass ? '3px solid #FFF' : '1px solid rgba(255,255,255,0.2)',
                      boxShadow: value.highlight_color_ass === c.ass ? `0 0 10px ${c.hex}` : 'none',
                      cursor: 'pointer',
                      transition: 'transform 0.2s ease',
                      transform: value.highlight_color_ass === c.ass ? 'scale(1.15)' : 'scale(1)',
                    }}
                  />
                ))}
              </div>
            </div>
          </div>

          {/* Words Per Line Slider */}
          <div>
            <label className="label" style={{ marginBottom: '8px', display: 'flex', justifyContent: 'space-between' }}>
              <span>Max Words Per Line: {value.max_words_per_line || 4}</span>
            </label>
            <input
              type="range"
              min="1"
              max="10"
              value={value.max_words_per_line || 4}
              onChange={(e) => handleUpdate({ max_words_per_line: parseInt(e.target.value) })}
              style={{ width: '100%' }}
            />
          </div>

        </div>
      </div>
    </div>
  );
};
