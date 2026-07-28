import React from 'react';

interface ProgressBarProps {
  progress: number;
  message?: string;
  stage?: string;
}

export const ProgressBar: React.FC<ProgressBarProps> = ({ progress, message, stage }) => {
  const safeProgress = Math.min(100, Math.max(0, progress));

  return (
    <div style={{ width: '100%' }}>
      <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: '6px', fontSize: '0.85rem' }}>
        <span style={{ color: 'var(--text-muted)', fontWeight: 500 }}>
          {stage ? stage.toUpperCase().replace(/_/g, ' ') : 'PROCESSING'}
        </span>
        <span style={{ color: 'var(--accent-cyan)', fontWeight: 700 }}>{safeProgress.toFixed(0)}%</span>
      </div>

      <div style={{
        height: '8px',
        width: '100%',
        background: 'rgba(255, 255, 255, 0.08)',
        borderRadius: '4px',
        overflow: 'hidden',
        position: 'relative',
      }}>
        <div style={{
          height: '100%',
          width: `${safeProgress}%`,
          background: 'var(--gradient-primary)',
          borderRadius: '4px',
          transition: 'width 0.4s ease-out',
          boxShadow: '0 0 12px rgba(6, 182, 212, 0.5)',
        }} />
      </div>

      {message && (
        <p style={{ fontSize: '0.8rem', color: 'var(--text-dim)', marginTop: '6px' }}>{message}</p>
      )}
    </div>
  );
};
