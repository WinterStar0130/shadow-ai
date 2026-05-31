import { useState } from "react";
import { rewriteText } from "../lib/api";

export default function RewriteResult({ token, fileId }) {
  const [mode, setMode] = useState("academic");
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);

  const handleRewrite = async () => {
    setLoading(true);
    try {
      const data = await rewriteText({ file_id: fileId, mode }, token);
      setResult(data);
    } catch (err) {
      alert(err.message || '改写失败');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="flex flex-col gap-3">
      <select value={mode} onChange={(e) => setMode(e.target.value)} className="rounded-2xl border border-white/10 bg-[#111827] px-3 py-2 text-white outline-none">
        <option value="academic">学术模式</option>
        <option value="concise">简洁模式</option>
      </select>
      <button onClick={handleRewrite} disabled={loading} className="rounded-2xl bg-glow px-4 py-2 font-medium text-night disabled:opacity-60">
        {loading ? '改写中...' : '改写文本'}
      </button>
      {result && (
        <pre className="whitespace-pre-wrap rounded-2xl border border-white/10 bg-[#0B1221] p-4 text-slate-300 mt-2">
          {JSON.stringify(result, null, 2)}
        </pre>
      )}
    </div>
  );
}
