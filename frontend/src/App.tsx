import React, { useState } from 'react';
import { Sidebar } from './components/Sidebar';
import { Dashboard } from './pages/Dashboard';
import { CreateShort } from './pages/CreateShort';
import { AutoCaption } from './pages/AutoCaption';
import { AutoClip } from './pages/AutoClip';
import { Transcribe } from './pages/Transcribe';
import { BrollLibrary } from './pages/BrollLibrary';
import { Settings } from './pages/Settings';
import { VideoModal } from './components/VideoModal';

export const App: React.FC = () => {
  const [activeTab, setActiveTab] = useState('dashboard');
  const [previewModal, setPreviewModal] = useState<{ isOpen: boolean; url: string; filename: string }>({
    isOpen: false,
    url: '',
    filename: '',
  });

  const handleOpenPreview = (url: string, filename: string) => {
    setPreviewModal({
      isOpen: true,
      url,
      filename,
    });
  };

  const handleClosePreview = () => {
    setPreviewModal((prev) => ({ ...prev, isOpen: false }));
  };

  const handleJobSubmitted = () => {
    setActiveTab('dashboard');
  };

  return (
    <div className="app-container">
      <Sidebar activeTab={activeTab} setActiveTab={setActiveTab} />

      <main className="main-content">
        {activeTab === 'dashboard' && (
          <Dashboard setActiveTab={setActiveTab} onPreview={handleOpenPreview} />
        )}
        {activeTab === 'create' && (
          <CreateShort onJobSubmitted={handleJobSubmitted} />
        )}
        {activeTab === 'caption' && (
          <AutoCaption onJobSubmitted={handleJobSubmitted} />
        )}
        {activeTab === 'clip' && (
          <AutoClip onJobSubmitted={handleJobSubmitted} />
        )}
        {activeTab === 'transcribe' && (
          <Transcribe />
        )}
        {activeTab === 'library' && (
          <BrollLibrary />
        )}
        {activeTab === 'settings' && (
          <Settings />
        )}
      </main>

      <VideoModal
        isOpen={previewModal.isOpen}
        onClose={handleClosePreview}
        videoUrl={previewModal.url}
        filename={previewModal.filename}
      />
    </div>
  );
};

export default App;
