import React, { useState, useEffect } from 'react';
import { Play, Download, Trash2, AlertCircle, CheckCircle2, Clock } from 'lucide-react';
import { JobResponse, deleteJob } from '../api';
import { ProgressBar } from './ProgressBar';
import { useJobSocket } from '../hooks/useJobSocket';

interface JobCardProps {
  job: JobResponse;
  onRefresh: () => void;
  onPreview: (videoUrl: string, filename: string) => void;
}

export const JobCard: React.FC<JobCardProps> = ({ job: initialJob, onRefresh, onPreview }) => {
  const [currentJob, setCurrentJob] = useState<JobResponse>(initialJob);

  useEffect(() => {
    setCurrentJob(initialJob);
  }, [initialJob]);

  useJobSocket(initialJob.job_id, (evt) => {
    setCurrentJob((prev) => ({
      ...prev,
      status: evt.stage,
      progress: evt.progress,
      message: evt.message,
      error: evt.error || prev.error,
    }));
    if (evt.stage === 'completed' || evt.stage === 'failed') {
      onRefresh();
    }
  });

  const isFinished = currentJob.status === 'completed';
  const isFailed = currentJob.status === 'failed';
  const isRunning = !isFinished && !isFailed;

  const handleDelete = async () => {
    if (confirm(`Are you sure you want to delete job ${currentJob.job_id}?`)) {
      try {
        await deleteJob(currentJob.job_id);
        onRefresh();
      } catch (err) {
        alert('Failed to delete job');
      }
    }
  };

  const getBadgeClass = () => {
    if (isFinished) return 'badge-completed';
    if (isFailed) return 'badge-failed';
    return 'badge-running';
  };

  return (
    <div className="glass-panel" style={{ padding: '20px', position: 'relative' }}>
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', marginBottom: '12px' }}>
        <div>
          <div style={{ display: 'flex', alignItems: 'center', gap: '8px', marginBottom: '4px' }}>
            <span className={`badge ${getBadgeClass()}`}>
              {isFinished && <CheckCircle2 size={12} />}
              {isFailed && <AlertCircle size={12} />}
              {isRunning && <Clock size={12} />}
              {currentJob.status}
            </span>
            <span style={{ fontSize: '0.75rem', color: 'var(--text-dim)' }}>
              TYPE: {currentJob.job_type.toUpperCase()}
            </span>
          </div>
          <h3 style={{ fontSize: '1rem', fontWeight: 600, color: '#FFF' }}>{currentJob.job_id}</h3>
        </div>

        <button
          onClick={handleDelete}
          style={{ background: 'none', border: 'none', color: 'var(--text-dim)', cursor: 'pointer' }}
          title="Delete Job"
        >
          <Trash2 size={16} />
        </button>
      </div>

      <div style={{ margin: '16px 0' }}>
        <ProgressBar
          progress={currentJob.progress}
          stage={currentJob.status}
          message={currentJob.message}
        />
      </div>

      {isFailed && currentJob.error && (
        <div style={{
          padding: '10px 14px',
          background: 'rgba(244, 63, 94, 0.1)',
          border: '1px solid rgba(244, 63, 94, 0.3)',
          borderRadius: '8px',
          color: 'var(--accent-rose)',
          fontSize: '0.8rem',
          marginBottom: '12px',
        }}>
          {currentJob.error}
        </div>
      )}

      {isFinished && currentJob.output_files && currentJob.output_files.length > 0 && (
        <div style={{ display: 'flex', flexDirection: 'column', gap: '12px', marginTop: '16px' }}>
          {currentJob.output_files.length > 1 && (
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', background: 'rgba(124, 58, 237, 0.12)', padding: '10px 14px', borderRadius: '10px', border: '1px solid rgba(124, 58, 237, 0.3)' }}>
              <span style={{ fontSize: '0.85rem', fontWeight: 600, color: '#FFF' }}>
                {currentJob.output_files.length} Clips Extracted
              </span>
              <a
                href={`/api/downloads/zip/${currentJob.job_id}`}
                download={`${currentJob.job_id}_all_clips.zip`}
                className="btn-primary"
                style={{ padding: '6px 14px', fontSize: '0.8rem', textDecoration: 'none' }}
              >
                <Download size={14} />
                <span>Download All (.ZIP)</span>
              </a>
            </div>
          )}

          <div style={{ display: 'flex', gap: '8px', flexWrap: 'wrap' }}>
            {currentJob.output_files.map((file) => {
              const downloadUrl = `/api/downloads/${encodeURIComponent(file)}`;
              return (
                <div key={file} style={{ display: 'flex', gap: '6px', alignItems: 'center' }}>
                  <button
                    className="btn-primary"
                    style={{ padding: '6px 14px', fontSize: '0.8rem' }}
                    onClick={() => onPreview(downloadUrl, file)}
                  >
                    <Play size={14} />
                    <span>Preview</span>
                  </button>
                  <a
                    href={downloadUrl}
                    download={file}
                    className="btn-secondary"
                    style={{ padding: '6px 12px', fontSize: '0.8rem', textDecoration: 'none' }}
                  >
                    <Download size={14} />
                    <span>Download</span>
                  </a>
                </div>
              );
            })}
          </div>
        </div>
      )}

      <div style={{ marginTop: '12px', fontSize: '0.75rem', color: 'var(--text-dim)', display: 'flex', justifyContent: 'space-between' }}>
        <span>Created: {new Date(currentJob.created_at).toLocaleTimeString()}</span>
        <span>Updated: {new Date(currentJob.updated_at).toLocaleTimeString()}</span>
      </div>
    </div>
  );
};
