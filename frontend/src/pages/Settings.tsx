import React, { useEffect, useState } from 'react';
import { Settings as SettingsIcon, Key, Cpu, CheckCircle2, XCircle, Save, Mic } from 'lucide-react';
import { fetchSettings, updateSettings, fetchVoices, SettingsResponse } from '../api';
import { Header } from '../components/Header';

export const Settings: React.FC = () => {
  const [settingsData, setSettingsData] = useState<SettingsResponse | null>(null);
  const [geminiKey, setGeminiKey] = useState('');
  const [defaultVoice, setDefaultVoice] = useState('af_heart');
  const [voices, setVoices] = useState<string[]>([]);
  const [saving, setSaving] = useState(false);
  const [savedMsg, setSavedMsg] = useState('');

  useEffect(() => {
    fetchSettings().then((data) => {
      setSettingsData(data);
      setDefaultVoice(data.default_voice);
    }).catch(console.error);

    fetchVoices().then(setVoices).catch(console.error);
  }, []);

  const handleSave = async (e: React.FormEvent) => {
    e.preventDefault();
    setSaving(true);
    setSavedMsg('');

    try {
      const updated = await updateSettings({
        gemini_api_key: geminiKey || undefined,
        default_voice: defaultVoice,
      });
      setSettingsData(updated);
      setSavedMsg('Settings saved successfully!');
      setGeminiKey('');
    } catch (err) {
      alert('Failed to save settings');
    } finally {
      setSaving(false);
    }
  };

  return (
    <div>
      <Header
        title="Engine Settings & Diagnostics"
        subtitle="Configure API keys, default voices, and inspect hardware execution status"
      />

      <form onSubmit={handleSave} style={{ maxWidth: '700px', display: 'flex', flexDirection: 'column', gap: '24px' }}>
        {/* Gemini API Key Settings Card */}
        <div className="glass-panel" style={{ padding: '24px' }}>
          <h3 style={{ fontSize: '1.05rem', fontWeight: 700, color: '#FFF', marginBottom: '16px', display: 'flex', alignItems: 'center', gap: '8px' }}>
            <Key size={18} color="var(--accent-cyan)" />
            <span>Google Gemini API Configuration</span>
          </h3>

          <div style={{ marginBottom: '12px' }}>
            <label className="label">Gemini API Key (Required for Auto Clip Virality Scoring)</label>
            <input
              type="password"
              className="input-field"
              placeholder={settingsData?.gemini_api_key_set ? "•••••••••••••••••••••••• (API Key is set in .env)" : "Enter GEMINI_API_KEY"}
              value={geminiKey}
              onChange={(e) => setGeminiKey(e.target.value)}
            />
          </div>

          <div style={{ display: 'flex', alignItems: 'center', gap: '8px', fontSize: '0.85rem' }}>
            {settingsData?.gemini_api_key_set ? (
              <>
                <CheckCircle2 size={16} color="var(--accent-emerald)" />
                <span style={{ color: 'var(--accent-emerald)' }}>Gemini API key is active</span>
              </>
            ) : (
              <>
                <XCircle size={16} color="var(--accent-rose)" />
                <span style={{ color: 'var(--accent-rose)' }}>Gemini API key missing — required for Auto Clip mode</span>
              </>
            )}
          </div>
        </div>

        {/* Voice Defaults */}
        <div className="glass-panel" style={{ padding: '24px' }}>
          <h3 style={{ fontSize: '1.05rem', fontWeight: 700, color: '#FFF', marginBottom: '16px', display: 'flex', alignItems: 'center', gap: '8px' }}>
            <Mic size={18} color="var(--accent-purple)" />
            <span>Default Kokoro Voice</span>
          </h3>

          <div>
            <label className="label">Default Voice Model</label>
            <select
              className="select-field"
              value={defaultVoice}
              onChange={(e) => setDefaultVoice(e.target.value)}
            >
              {voices.map((v) => (
                <option key={v} value={v}>{v}</option>
              ))}
            </select>
          </div>
        </div>

        {/* Engine Diagnostics Card */}
        <div className="glass-panel" style={{ padding: '24px' }}>
          <h3 style={{ fontSize: '1.05rem', fontWeight: 700, color: '#FFF', marginBottom: '16px', display: 'flex', alignItems: 'center', gap: '8px' }}>
            <Cpu size={18} color="var(--accent-emerald)" />
            <span>System Diagnostics</span>
          </h3>

          <div style={{ display: 'flex', flexDirection: 'column', gap: '12px', fontSize: '0.9rem' }}>
            <div style={{ display: 'flex', justifyContent: 'space-between', paddingBottom: '8px', borderBottom: '1px solid var(--border-color)' }}>
              <span style={{ color: 'var(--text-muted)' }}>Kokoro ONNX Model Binary</span>
              <span style={{ color: settingsData?.kokoro_model_exists ? 'var(--accent-emerald)' : 'var(--accent-rose)', fontWeight: 600 }}>
                {settingsData?.kokoro_model_exists ? 'Installed' : 'Missing'}
              </span>
            </div>

            <div style={{ display: 'flex', justifyContent: 'space-between', paddingBottom: '8px', borderBottom: '1px solid var(--border-color)' }}>
              <span style={{ color: 'var(--text-muted)' }}>Kokoro Voice Embeddings Binary</span>
              <span style={{ color: settingsData?.kokoro_voices_exists ? 'var(--accent-emerald)' : 'var(--accent-rose)', fontWeight: 600 }}>
                {settingsData?.kokoro_voices_exists ? 'Installed' : 'Missing'}
              </span>
            </div>

            <div style={{ display: 'flex', justifyContent: 'space-between', paddingBottom: '8px', borderBottom: '1px solid var(--border-color)' }}>
              <span style={{ color: 'var(--text-muted)' }}>Whisper Caption Model</span>
              <span style={{ color: '#FFF', fontWeight: 600 }}>faster-whisper ({settingsData?.whisper_model_size})</span>
            </div>

            <div style={{ display: 'flex', justifyContent: 'space-between' }}>
              <span style={{ color: 'var(--text-muted)' }}>NVIDIA NVENC Hardware Video Encoder</span>
              <span style={{ color: settingsData?.nvenc_available ? 'var(--accent-emerald)' : 'var(--accent-amber)', fontWeight: 600 }}>
                {settingsData?.nvenc_available ? 'Active (h264_nvenc)' : 'CPU Fallback (libx264)'}
              </span>
            </div>
          </div>
        </div>

        {savedMsg && (
          <div style={{ padding: '12px', background: 'rgba(16, 185, 129, 0.15)', border: '1px solid rgba(16, 185, 129, 0.3)', borderRadius: '10px', color: 'var(--accent-emerald)', fontSize: '0.9rem' }}>
            {savedMsg}
          </div>
        )}

        <button
          type="submit"
          className="btn-primary"
          disabled={saving}
          style={{ padding: '14px', fontSize: '1rem', justifyContent: 'center' }}
        >
          <Save size={18} />
          <span>{saving ? 'Saving Settings...' : 'Save Settings'}</span>
        </button>
      </form>
    </div>
  );
};
