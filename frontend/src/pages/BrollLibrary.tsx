import React, { useEffect, useState } from 'react';
import { Film, Upload, Trash2, Video, CheckCircle2, Scissors, Sparkles, Sliders } from 'lucide-react';
import { fetchSegments, uploadSegments, uploadFile, splitVideoToSegments, deleteSegment, BrollSegmentResponse } from '../api';
import { Header } from '../components/Header';

export const BrollLibrary: React.FC = () => {
  const [segments, setSegments] = useState<BrollSegmentResponse[]>([]);
  const [loading, setLoading] = useState(true);
  const [activeWorkflow, setActiveWorkflow] = useState<'upload' | 'split'>('upload');

  // Bulk Upload state
  const [uploadingCount, setUploadingCount] = useState(0);

  // Split Video state
  const [selectedLongFile, setSelectedLongFile] = useState<File | null>(null);
  const [uploadedLongFilename, setUploadedLongFilename] = useState('');
  const [uploadingLong, setUploadingLong] = useState(false);
  const [segmentDuration, setSegmentDuration] = useState(60);
  const [splitting, setSplitting] = useState(false);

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

  const handleBulkUpload = async (e: React.ChangeEvent<HTMLInputElement>) => {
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

  const handleLongFileChange = async (e: React.ChangeEvent<HTMLInputElement>) => {
    if (!e.target.files || e.target.files.length === 0) return;
    const file = e.target.files[0];
    setSelectedLongFile(file);

    setUploadingLong(true);
    try {
      const res = await uploadFile(file);
      setUploadedLongFilename(res.filename);
    } catch (err) {
      alert('Failed to upload long video');
      setSelectedLongFile(null);
    } finally {
      setUploadingLong(false);
    }
  };

  const handleSplitSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!uploadedLongFilename) {
      alert('Please upload a long video file first.');
      return;
    }

    setSplitting(true);
    try {
      await splitVideoToSegments(uploadedLongFilename, segmentDuration);
      await loadSegments();
      alert(`Video split successfully! Added new ${segmentDuration}s segments to your B-roll pool.`);
      setSelectedLongFile(null);
      setUploadedLongFilename('');
    } catch (err) {
      alert('Failed to split video into segments');
    } finally {
      setSplitting(false);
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

      {/* Workflow Tabs */}
      <div style={{ display: 'flex', gap: '16px', marginBottom: '24px' }}>
        <button
          onClick={() => setActiveWorkflow('upload')}
          style={{
            flex: 1,
            padding: '16px 20px',
            borderRadius: '14px',
            border: activeWorkflow === 'upload' ? '2px solid var(--accent-emerald)' : '1px solid var(--border-color)',
            background: activeWorkflow === 'upload' ? 'rgba(16, 185, 129, 0.12)' : 'var(--bg-card)',
            color: activeWorkflow === 'upload' ? '#FFF' : 'var(--text-muted)',
            fontWeight: 600,
            cursor: 'pointer',
            display: 'flex',
            alignItems: 'center',
            gap: '12px',
            transition: 'all 0.2s ease',
          }}
        >
          <Upload size={20} color={activeWorkflow === 'upload' ? 'var(--accent-emerald)' : 'var(--text-dim)'} />
          <div style={{ textAlign: 'left' }}>
            <div style={{ fontSize: '0.95rem' }}>Option A: Bulk Upload Segments</div>
            <div style={{ fontSize: '0.75rem', color: 'var(--text-dim)', fontWeight: 400 }}>Upload pre-cut MP4/MOV clip files directly</div>
          </div>
        </button>

        <button
          onClick={() => setActiveWorkflow('split')}
          style={{
            flex: 1,
            padding: '16px 20px',
            borderRadius: '14px',
            border: activeWorkflow === 'split' ? '2px solid var(--accent-purple)' : '1px solid var(--border-color)',
            background: activeWorkflow === 'split' ? 'rgba(124, 58, 237, 0.12)' : 'var(--bg-card)',
            color: activeWorkflow === 'split' ? '#FFF' : 'var(--text-muted)',
            fontWeight: 600,
            cursor: 'pointer',
            display: 'flex',
            alignItems: 'center',
            gap: '12px',
            transition: 'all 0.2s ease',
          }}
        >
          <Scissors size={20} color={activeWorkflow === 'split' ? 'var(--accent-purple)' : 'var(--text-dim)'} />
          <div style={{ textAlign: 'left' }}>
            <div style={{ fontSize: '0.95rem' }}>Option B: Split Long Video to X-sec Segments</div>
            <div style={{ fontSize: '0.75rem', color: 'var(--text-dim)', fontWeight: 400 }}>Upload gameplay/satisfying video & auto-slice to 60s segments</div>
          </div>
        </button>
      </div>

      {/* Option A: Bulk Upload */}
      {activeWorkflow === 'upload' && (
        <div className="glass-panel" style={{ padding: '28px', marginBottom: '32px', display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: '16px' }}>
            <div style={{ width: '48px', height: '48px', borderRadius: '12px', background: 'rgba(16, 185, 129, 0.15)', display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
              <Film size={24} color="var(--accent-emerald)" />
            </div>
            <div>
              <h3 style={{ fontSize: '1.05rem', color: '#FFF' }}>Upload Pre-cut B-Roll Segment Clips</h3>
              <p style={{ fontSize: '0.85rem', color: 'var(--text-muted)' }}>Select one or multiple MP4/MOV files to add directly to clips/segments/</p>
            </div>
          </div>

          <label className="btn-primary" style={{ position: 'relative', cursor: 'pointer' }}>
            <Upload size={18} />
            <span>{uploadingCount > 0 ? `Uploading ${uploadingCount} segment(s)...` : 'Upload Segments (Bulk)'}</span>
            <input
              type="file"
              accept="video/*"
              multiple
              onChange={handleBulkUpload}
              disabled={uploadingCount > 0}
              style={{ position: 'absolute', inset: 0, opacity: 0, cursor: 'pointer' }}
            />
          </label>
        </div>
      )}

      {/* Option B: Split Long Video */}
      {activeWorkflow === 'split' && (
        <form onSubmit={handleSplitSubmit} className="glass-panel" style={{ padding: '28px', marginBottom: '32px', display: 'grid', gridTemplateColumns: '1fr 340px', gap: '24px' }}>
          <div>
            <div style={{ padding: '28px', textAlign: 'center', position: 'relative', border: '1px dashed var(--border-color)', borderRadius: '14px', background: 'rgba(15, 19, 29, 0.5)' }}>
              <input
                type="file"
                accept="video/*"
                onChange={handleLongFileChange}
                style={{
                  position: 'absolute',
                  inset: 0,
                  opacity: 0,
                  cursor: 'pointer',
                  width: '100%',
                  height: '100%',
                }}
              />
              <div style={{ width: '48px', height: '48px', borderRadius: '12px', background: 'rgba(124, 58, 237, 0.15)', display: 'flex', alignItems: 'center', justifyContent: 'center', margin: '0 auto 12px auto' }}>
                {uploadedLongFilename ? <CheckCircle2 size={24} color="var(--accent-emerald)" /> : <Upload size={24} color="var(--accent-purple)" />}
              </div>

              {selectedLongFile ? (
                <div>
                  <h4 style={{ fontSize: '1rem', color: '#FFF' }}>{selectedLongFile.name}</h4>
                  <p style={{ fontSize: '0.8rem', color: 'var(--text-muted)', marginTop: '2px' }}>
                    {(selectedLongFile.size / (1024 * 1024)).toFixed(2)} MB — {uploadingLong ? 'Uploading...' : 'Ready to Split'}
                  </p>
                </div>
              ) : (
                <div>
                  <h4 style={{ fontSize: '1rem', color: '#FFF', marginBottom: '2px' }}>Drop Long Background Video (Gameplay/Satisfying)</h4>
                  <p style={{ fontSize: '0.8rem', color: 'var(--text-muted)' }}>Supports MP4, MOV, MKV files</p>
                </div>
              )}
            </div>
          </div>

          <div style={{ display: 'flex', flexDirection: 'column', justifyContent: 'space-between' }}>
            <div>
              <label className="label" style={{ display: 'flex', alignItems: 'center', gap: '6px' }}>
                <Sliders size={14} color="var(--accent-purple)" />
                <span>Segment Length: {segmentDuration} seconds</span>
              </label>
              <input
                type="range"
                min="15"
                max="180"
                step="5"
                value={segmentDuration}
                onChange={(e) => setSegmentDuration(parseInt(e.target.value))}
                style={{ width: '100%', marginBottom: '8px' }}
              />
              <span style={{ fontSize: '0.75rem', color: 'var(--text-dim)' }}>Default: 60s (Zero re-encoding stream copy)</span>
            </div>

            <button
              type="submit"
              className="btn-primary"
              disabled={splitting || uploadingLong || !uploadedLongFilename}
              style={{ padding: '14px', justifyContent: 'center' }}
            >
              <Scissors size={18} />
              <span>{splitting ? 'Slicing Video Segments...' : 'Split & Add to Library'}</span>
            </button>
          </div>
        </form>
      )}

      {/* Segment Grid */}
      <h2 style={{ fontSize: '1.2rem', fontWeight: 700, color: '#FFF', marginBottom: '16px' }}>
        Available B-Roll Pool Clips ({segments.length})
      </h2>

      {loading ? (
        <p style={{ color: 'var(--text-muted)' }}>Loading clips library...</p>
      ) : segments.length === 0 ? (
        <div className="glass-panel" style={{ padding: '40px', textAlign: 'center' }}>
          <Video size={40} color="var(--text-dim)" style={{ marginBottom: '12px' }} />
          <h3 style={{ color: '#FFF', marginBottom: '8px' }}>No B-Roll Segments Found</h3>
          <p style={{ color: 'var(--text-muted)', fontSize: '0.9rem' }}>Upload clips or split a long video above to populate clips/segments/</p>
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
