import React from 'react';
import { Sparkles } from 'lucide-react';

interface HeaderProps {
  title: string;
  subtitle: string;
  onNewJobClick?: () => void;
}

export const Header: React.FC<HeaderProps> = ({ title, subtitle, onNewJobClick }) => {
  return (
    <header style={{
      display: 'flex',
      alignItems: 'center',
      justifyContent: 'space-between',
      marginBottom: '32px',
      paddingBottom: '20px',
      borderBottom: '1px solid var(--border-color)',
    }}>
      <div>
        <h1 style={{ fontSize: '2rem', fontWeight: 800, color: '#FFF' }}>{title}</h1>
        <p style={{ color: 'var(--text-muted)', fontSize: '0.95rem' }}>{subtitle}</p>
      </div>

      {onNewJobClick && (
        <button className="btn-primary" onClick={onNewJobClick}>
          <Sparkles size={18} />
          <span>New Short</span>
        </button>
      )}
    </header>
  );
};
