import dynamic from 'next/dynamic';
import { useState } from 'react';

const LoginForm = dynamic(() => import('../components/LoginForm'), { ssr: false });
const UploadForm = dynamic(() => import('../components/UploadForm'), { ssr: false });
const RewriteResult = dynamic(() => import('../components/RewriteResult'), { ssr: false });

export default function Home() {
  const [token, setToken] = useState(null);
  const [fileId, setFileId] = useState(null);

  return (
    <div className="min-h-screen bg-night text-white px-6 py-10">
      <div className="mx-auto max-w-4xl">
        <h1 className="text-3xl font-semibold">Shadow AI — 中文论文AI率优化</h1>

        {!token ? (
          <div className="mt-6">
            <LoginForm onLogin={setToken} />
          </div>
        ) : (
          <div className="mt-6 space-y-6">
            <UploadForm token={token} onUploaded={(data) => setFileId(data.id ?? data.file_id)} />
            {fileId && <RewriteResult token={token} fileId={fileId} />}
          </div>
        )}
      </div>
    </div>
  );
}
