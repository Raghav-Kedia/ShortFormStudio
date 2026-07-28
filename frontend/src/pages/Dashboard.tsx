import React, { useEffect, useState } from 'react';
import { Sparkles, Subtitles, Scissors, Film, RefreshCw, Activity, CheckCircle, Clock } from 'lucide-react';
import { fetchJobs, JobResponse } from '../api';
import { JobCard } from '../components/JobCard';
import { Header } from '../components/Header';

interface DashboardProps {
  setActiveTab: (tab: string) => void;
  onPreview: (url: string, filename: string) => void;
}

export const Dashboard: React.FC<DashboardProps> = ({ setActiveTab, onPreview }) => {
  const [jobs, setJobs] = useState<JobResponse[]>([]);
  const [loading, setLoading] = useState(true);

  const loadJobs = async () => {
    try {
      const data = await fetchJobs();
      setJobs(data);
    } catch (err) {
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadJobs();
    const interval = setInterval(loadJobs, 5000);
    return () => clearInterval(interval);
  }, []);

  const completedJobs = jobs.filter((j) => j.status === 'completed');
  const activeJobs = jobs.filter((j) => j.status !== 'completed' && j.status !== 'failed');

  return (
    <div>
      <Header
        title="Pipeline Studio Dashboard"
        subtitle="AI-powered YouTube Shorts, TikToks & Reels automation suite"
        onNewJobClick={() => setActiveTab('create')}
      />

      {/* Hero Stat Cards */}
      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(240px, 1fr))', gap: '20px', marginBottom: '32px' }}>
        <div className="glass-panel" style={{ padding: '20px' }}>
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '12px' }}>
            <span style={{ color: 'var(--text-muted)', fontSize: '0.85rem', fontWeight: 600 }}>TOTAL GENERATED</span>
            <CheckCircle size={20} color="var(--accent-emerald)" />
          </div>
          <h2 style={{ fontSize: '2.2rem', fontWeight: 800, color: '#FFF' }}>{completedJobs.length}</h2>
          <p style={{ fontSize: '0.8rem', color: 'var(--accent-emerald)', marginTop: '4px' }}>Ready to export & publish</p>
        </div>

        <div className="glass-panel" style={{ padding: '20px' }}>
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '12px' }}>
            <span style={{ color: 'var(--text-muted)', fontSize: '0.85rem', fontWeight: 600 }}>ACTIVE JOBS</span>
            <Clock size={20} color="var(--accent-cyan)" />
          </div>
          <h2 style={{ fontSize: '2.2rem', fontWeight: 800, color: '#FFF' }}>{activeJobs.length}</h2>
          <p style={{ fontSize: '0.8rem', color: 'var(--accent-cyan)', marginTop: '4px' }}>Processing in queue</p>
        </div>

        <div className="glass-panel" style={{ padding: '20px' }}>
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '12px' }}>
            <span style={{ color: 'var(--text-muted)', fontSize: '0.85rem', fontWeight: 600 }}>HARDWARE EFFICIENCY</span>
            <Activity size={20} color="var(--accent-purple)" />
          </div>
          <h2 style={{ fontSize: '2.2rem', fontWeight: 800, color: '#FFF' }}>NVENC GPU</h2>
          <p style={{ fontSize: '0.8rem', color: 'var(--accent-purple)', marginTop: '4px' }}>Kokoro CPU + NVENC HW</p>
        </div>
      </div>

      {/* Quick Workflows Grid */}
      <h2 style={{ fontSize: '1.2rem', fontWeight: 700, marginBottom: '16px', color: '#FFF' }}>Quick Creation Pipelines</h2>
      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(280px, 1fr))', gap: '20px', marginBottom: '40px' }}>
        <div className="glass-panel glass-panel-interactive" style={{ padding: '24px', cursor: 'pointer' }} onClick={() => setActiveTab('create')}>
          <div style={{ width: '48px', height: '48px', borderRadius: '12px', background: 'rgba(124, 58, 237, 0.2)', display: 'flex', alignItems: 'center', justifyContent: 'center', marginBottom: '16px' }}>
            <Sparkles size={24} color="var(--accent-purple)" />
          </div>
          <h3 style={{ fontSize: '1.1rem', fontWeight: 700, color: '#FFF', marginBottom: '6px' }}>Script to Short</h3>
          <p style={{ fontSize: '0.85rem', color: 'var(--text-muted)' }}>Generate high-retention vertical short from plain text script using Kokoro voiceover & ASS captions.</p>
        </div>

        <div className="glass-panel glass-panel-interactive" style={{ padding: '24px', cursor: 'pointer' }} onClick={() => setActiveTab('caption')}>
          <div style={{ width: '48px', height: '48px', borderRadius: '12px', background: 'rgba(6, 182, 212, 0.2)', display: 'flex', alignItems: 'center', justifyContent: 'center', marginBottom: '16px' }}>
            <Subtitles size={24} color="var(--accent-cyan)" />
          </div>
          <h3 style={{ fontSize: '1.1rem', fontWeight: 700, color: '#FFF', marginBottom: '6px' }}>Auto Captioning</h3>
          <p style={{ fontSize: '0.85rem', color: 'var(--text-muted)' }}>Upload any existing video to automatically transcribe & burn animated word-level subtitles.</p>
        </div>

        <div className="glass-panel glass-panel-interactive" style={{ padding: '24px', cursor: 'pointer' }} onClick={() => setActiveTab('clip')}>
          <div style={{ width: '48px', height: '48px', borderRadius: '12px', background: 'rgba(236, 72, 153, 0.2)', display: 'flex', alignItems: 'center', justifyContent: 'center', marginBottom: '16px' }}>
            <Scissors size={24} color="var(--accent-pink)" />
          </div>
          <h3 style={{ fontSize: '1.1rem', fontWeight: 700, color: '#FFF', marginBottom: '6px' }}>Auto Clip & Reframe</h3>
          <p style={{ fontSize: '0.85rem', color: 'var(--text-muted)' }}>Extract viral short clips from long podcasts or YouTube videos using Gemini AI scoring.</p>
        </div>
      </div>

      {/* Recent Jobs Section */}
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '16px' }}>
        <h2 style={{ fontSize: '1.2rem', fontWeight: 700, color: '#FFF' }}>Recent Render Jobs</h2>
        <button className="btn-secondary" style={{ padding: '6px 12px', fontSize: '0.8rem' }} onClick={loadJobs}>
          <RefreshCw size={14} />
          <span>Refresh</span>
        </button>
      </div>

      {loading ? (
        <p style={{ color: 'var(--text-muted)' }}>Loading pipeline jobs...</p>
      ) : jobs.length === 0 ? (
        <div className="glass-panel" style={{ padding: '40px', textAlign: 'center' }}>
          <Film size={40} color="var(--text-dim)" style={{ marginBottom: '12px' }} />
          <h3 style={{ color: '#FFF', marginBottom: '8px' }}>No Render Jobs Yet</h3>
          <p style={{ color: 'var(--text-muted)', fontSize: '0.9rem', marginBottom: '20px' }}>Start by creating your first short video from a text script or long video.</p>
          <button className="btn-primary" onClick={() => setActiveTab('create')}>Create First Short</button>
        </div>
      ) : (
        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fill, minmax(340px, 1fr))', gap: '20px' }}>
          {jobs.map((job) => (
            <JobCard key={job.job_id} job={job} onRefresh={loadJobs} onPreview={onPreview} />
          ))}
        </div>
      )}
    </div>
  );
};
