import { useState } from "react";
import { uploadFile } from "../lib/api";

export default function UploadForm({ token, onUploaded }) {
  const [file, setFile] = useState(null);
  const [loading, setLoading] = useState(false);

  const handleUpload = async () => {
    if (!file) return;
    setLoading(true);
    try {
      const data = await uploadFile(file, "", "", token);
      onUploaded?.(data);
    } catch (err) {
      alert(err.message || "上传失败");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="flex flex-col gap-3">
      <input
        type="file"
        onChange={(e) => setFile(e.target.files[0])}
        className="text-sm text-slate-300"
      />
      <button
        onClick={handleUpload}
        disabled={loading}
        className="rounded-2xl bg-glow px-4 py-2 font-medium text-night disabled:opacity-60"
      >
        {loading ? '上传中...' : '上传文件'}
      </button>
    </div>
  );
}
