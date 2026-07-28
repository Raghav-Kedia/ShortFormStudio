import React, { useEffect, useState } from 'react';
import { Film, Upload, Trash2, Video, CheckCircle2 } from 'lucide-react';
import { fetchSegments, uploadSegments, deleteSegment, BrollSegmentResponse } from '../api';
import { Header } from '../components/Header';

export const BrollLibrary: React.FC = () => {
  const [segments, setSegments] = useState<BrollSegmentResponse[]>([]);
  const [loading, setLoading] = useState(true);
  const [uploadingCount, setUploadingCount] = useState(0);

  const loadSegments = async () => {
    try {
      const data = await fetchSegments();
      setSegments(data);
    } catch (err) {
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadSegments();
  }, []);

  const handleUpload = async (e: React.ChangeEvent<HTMLInputElement>) => {
    if (!e.target.files || e.target.files.length === 0) return;
    const files = Array.from(e.target.files);

    setUploadingCount(files.length);
    try {
      await uploadSegments(files);
      await loadSegments();
    } catch (err) {
      alert('Failed to upload B-roll segments');
    } finally {
      setUploadingCount(0);
    }
  };

  const handleDelete = async (filename: string) => {
    if (confirm(`Delete B-roll segment '${filename}'?`)) {
      try {
        await deleteSegment(filename);
        await loadSegments();
      } catch (err) {
        alert('Failed to delete segment');
      }
    }
  };

  return (
    <div>
      <Header
        title="B-Roll Footage Library"
        subtitle="Manage background video clips used for random B-roll selection in Script-to-Short generation"
      />

      {/* Upload New Segment Section */}
      <div className="glass-panel" style={{ padding: '24px', marginBottom: '32px', display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: '16px' }}>
          <div style={{ width: '48px', height: '48px', borderRadius: '12px', background: 'rgba(16, 185, 129, 0.15)', display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
            <Film size={24} color="var(--accent-emerald)" />
          </div>
          <div>
            <h3 style={{ fontSize: '1.05rem', color: '#FFF' }}>Add B-Roll Footage Segments (Bulk Upload Enabled)</h3>
            <p style={{ fontSize: '0.85rem', color: 'var(--text-muted)' }}>Select one or multiple MP4/MOV files to add to clips/segments/</p>
          </div>
        </div>

        <label className="btn-primary" style={{ position: 'relative', cursor: 'pointer' }}>
          <Upload size={18} />
          <span>{uploadingCount > 0 ? `Uploading ${uploadingCount} segment(s)...` : 'Upload Segments (Bulk)'}</span>
          <input
            type="file"
            accept="video/*"
            multiple
            onChange={handleUpload}
            disabled={uploadingCount > 0}
            style={{ position: 'absolute', inset: 0, opacity: 0, cursor: 'pointer' }}
          />
        </label>
      </div>

      {/* Segment Grid */}
      <h2 style={{ fontSize: '1.2rem', fontWeight: 700, color: '#FFF', marginBottom: '16px' }}>
        Available Clips ({segments.length})
      </h2>

      {loading ? (
        <p style={{ color: 'var(--text-muted)' }}>Loading clips library...</p>
      ) : segments.length === 0 ? (
        <div className="glass-panel" style={{ padding: '40px', textAlign: 'center' }}>
          <Video size={40} color="var(--text-dim)" style={{ marginBottom: '12px' }} />
          <h3 style={{ color: '#FFF', marginBottom: '8px' }}>No B-Roll Segments Found</h3>
          <p style={{ color: 'var(--text-muted)', fontSize: '0.9rem' }}>Upload video clips above or place MP4 files in clips/segments/</p>
        </div>
      ) : (
        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fill, minmax(280px, 1fr))', gap: '20px' }}>
          {segments.map((seg) => (
            <div key={seg.filename} className="glass-panel" style={{ padding: '20px', display: 'flex', flexDirection: 'column', justifyContent: 'space-between' }}>
              <div>
                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', marginBottom: '12px' }}>
                  <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
                    <Film size={18} color="var(--accent-purple)" />
                    <h4 style={{ fontSize: '0.95rem', color: '#FFF', wordBreak: 'break-all' }}>{seg.filename}</h4>
                  </div>
                  <button
                    onClick={() => handleDelete(seg.filename)}
                    style={{ background: 'none', border: 'none', color: 'var(--accent-rose)', cursor: 'pointer' }}
                    title="Delete segment"
                  >
                    <Trash2 size={16} />
                  </button>
                </div>
                <div style={{ fontSize: '0.8rem', color: 'var(--text-muted)', display: 'flex', flexDirection: 'column', gap: '4px' }}>
                  <span>Size: {(seg.size_bytes / (1024 * 1024)).toFixed(2)} MB</span>
                  {seg.width && seg.height && <span>Resolution: {seg.width}x{seg.height}</span>}
                </div>
              </div>

              <div style={{ marginTop: '16px', paddingTop: '12px', borderTop: '1px solid var(--border-color)', display: 'flex', alignItems: 'center', gap: '6px' }}>
                <CheckCircle2 size={14} color="var(--accent-emerald)" />
                <span style={{ fontSize: '0.75rem', color: 'var(--accent-emerald)', fontWeight: 600 }}>Active in B-Roll Pool</span>
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
};
