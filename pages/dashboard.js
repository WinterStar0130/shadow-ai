import { useEffect, useState } from 'react';
import { useRouter } from 'next/router';

const apiUrl = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000/api';

export default function Dashboard() {
  const router = useRouter();
  const [token, setToken] = useState('');
  const [user, setUser] = useState(null);
  const [paper, setPaper] = useState('');
  const [report, setReport] = useState('');
  const [result, setResult] = useState('');
  const [analysis, setAnalysis] = useState([]);
  const [uploadStatus, setUploadStatus] = useState('');
  const [rewriteStatus, setRewriteStatus] = useState('');
  const [activeStep, setActiveStep] = useState(1);

  useEffect(() => {
    const saved = localStorage.getItem('shadow_ai_token');
    if (!saved) { router.push('/login'); return; }
    setToken(saved); fetchUser(saved);
  }, [router]);

  const fetchUser = async (t) => {
    try {
      const r = await fetch(`${apiUrl}/user/quota`, { headers: { Authorization: `Bearer ${t}` } });
      if (!r.ok) { router.push('/login'); return; }
      setUser(await r.json());
    } catch {}
  };

  const handleUpload = async (e) => {
    e.preventDefault(); setUploadStatus('loading');
    try {
      const fd = new FormData(e.target);
      const r = await fetch(`${apiUrl}/upload`, { method: 'POST', headers: { Authorization: `Bearer ${token}` }, body: fd });
      const d = await r.json();
      if (r.ok) { setUploadStatus('success'); fetchUser(token); setActiveStep(2); }
      else setUploadStatus(d.detail || '上传失败');
    } catch { setUploadStatus('网络错误'); }
  };

  const handleRewrite = async () => {
    if (!paper.trim() && !report.trim()) return;
    setRewriteStatus('loading');
    try {
      const r = await fetch(`${apiUrl}/ai/rewrite`, {
        method: 'POST', headers: { 'Content-Type': 'application/json', Authorization: `Bearer ${token}` },
        body: JSON.stringify({ text: paper || report }),
      });
      const d = await r.json();
      if (r.ok) { setResult(d.optimized_text); setAnalysis(d.analysis || []); setRewriteStatus('success'); fetchUser(token); setActiveStep(3); }
      else setRewriteStatus(d.detail || '优化失败');
    } catch { setRewriteStatus('网络错误'); }
  };

  const download = () => {
    const b = new Blob([result], { type: 'text/plain;charset=utf-8' });
    const u = URL.createObjectURL(b);
    const a = document.createElement('a'); a.href = u; a.download = 'ShadowAI_优化结果.txt'; a.click();
    URL.revokeObjectURL(u);
  };

  const steps = [
    { n:1, icon:'📄', title:'粘贴论文', desc:'输入文本' },
    { n:2, icon:'🔄', title:'智能优化', desc:'降低AI痕迹' },
    { n:3, icon:'📥', title:'下载结果', desc:'获取文本' },
  ];

  return (
    <div className="min-h-screen page-enter" style={{background:'#CC88FF'}}>
      {/* ===== Header ===== */}
      <header className="bg-white border-b-2 border-gray-300 sticky top-0 z-50">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex items-center justify-between h-16">
            <div className="flex items-center gap-3">
              <div className="w-9 h-9 rounded-xl bg-purple-600 flex items-center justify-center"
                   style={{boxShadow:'0 4px 12px rgba(124,58,237,0.35)'}}>
                <svg className="w-5 h-5 text-white" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2.5}>
                  <path strokeLinecap="round" strokeLinejoin="round" d="M9.663 17h4.673M12 3v1m6.364 1.636l-.707.707M21 12h-1M4 12H3m3.343-5.657l-.707-.707m2.828 9.9a5 5 0 117.072 0l-.548.547A3.374 3.374 0 0014 18.469V19a2 2 0 11-4 0v-.531c0-.895-.356-1.754-.988-2.386l-.548-.547z" />
                </svg>
              </div>
              <span className="text-xl font-extrabold text-gray-900 hidden sm:inline">Shadow AI</span>
            </div>
            <div className="flex items-center gap-3">
              {/* 字数 */}
              <div className="hidden sm:flex items-center gap-2 px-3 py-2 rounded-full border-2 border-purple-400"
                   style={{background:'#f5f3ff'}}>
                <svg className="w-4 h-4 text-purple-700" fill="currentColor" viewBox="0 0 20 20">
                  <path fillRule="evenodd" d="M10 18a8 8 0 100-16 8 8 0 000 16zm1-13a1 1 0 10-2 0v.092a4.535 4.535 0 00-1.676.662C6.602 6.234 6 7.009 6 8c0 .99.602 1.765 1.324 2.246.48.32 1.054.545 1.676.662v1.941c-.391-.127-.68-.317-.843-.504a1 1 0 10-1.51 1.31c.562.649 1.413 1.076 2.353 1.253V15a1 1 0 102 0v-.092a4.535 4.535 0 001.676-.662C13.398 13.766 14 12.991 14 12c0-.99-.602-1.765-1.324-2.246A4.535 4.535 0 0011 9.092V7.151c.391.127.68.317.843.504a1 1 0 101.511-1.31c-.563-.649-1.413-1.076-2.354-1.253V5z" clipRule="evenodd" />
                </svg>
                <span className="text-lg font-extrabold text-purple-800 stat-number">
                  {user?.remaining_chars != null ? user.remaining_chars.toLocaleString() : '--'}
                </span>
                <span className="text-xs font-bold text-purple-700">剩余字数</span>
              </div>
              <span className="sm:hidden text-sm font-extrabold text-purple-800 bg-purple-50 border-2 border-purple-400 px-2.5 py-1.5 rounded-full">
                {user?.remaining_chars != null ? user.remaining_chars.toLocaleString() : '--'} 字
              </span>
              <button
                onClick={() => { localStorage.removeItem('shadow_ai_token'); router.push('/login'); }}
                className="flex items-center gap-1.5 px-4 py-2 rounded-full text-sm font-bold text-gray-700 hover:text-gray-900 hover:bg-gray-200 transition-all">
                <svg className="w-4 h-4" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2.5}>
                  <path strokeLinecap="round" strokeLinejoin="round" d="M17 16l4-4m0 0l-4-4m4 4H7m6 4v1a3 3 0 01-3 3H6a3 3 0 01-3-3V7a3 3 0 013-3h4a3 3 0 013 3v1" />
                </svg>
                <span className="hidden sm:inline">退出</span>
              </button>
            </div>
          </div>
        </div>
      </header>

      <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        {/* 标题 */}
        <div className="mb-8">
          <p className="text-sm font-bold text-gray-600 mb-1">控制台</p>
          <h1 className="text-3xl font-extrabold text-gray-900">AI 论文优化管理</h1>
          <p className="mt-2 font-semibold text-gray-600">上传论文或检测报告，一键降低 AIGC 检测率</p>
        </div>

        {/* 三步流程 */}
        <div className="mb-10">
          <div className="flex items-center gap-2 sm:gap-3">
            {steps.map((s) => (
              <div key={s.n} className="flex-1 flex items-center gap-2 sm:gap-3">
                <div className={`flex items-center gap-3 flex-1 rounded-2xl p-3 sm:p-4 transition-all font-bold ${
                  activeStep === s.n
                    ? 'bg-purple-600 text-white border-2 border-purple-700'
                    : activeStep > s.n
                    ? 'bg-green-100 text-green-800 border-2 border-green-500'
                    : 'bg-white text-gray-600 border-2 border-gray-400'
                }`} style={activeStep===s.n?{boxShadow:'0 4px 14px rgba(124,58,237,0.3)'}:{}}>
                  <span className="text-xl sm:text-2xl">{s.icon}</span>
                  <div className="min-w-0">
                    <p className="text-sm sm:text-base truncate">{s.title}</p>
                    <p className="text-xs opacity-80 hidden sm:block">{s.desc}</p>
                  </div>
                </div>
                {s.n < 3 && (
                  <svg className={`w-5 h-5 flex-shrink-0 ${activeStep > s.n ? 'text-green-600' : 'text-gray-400'}`}
                       fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={3}>
                    <path strokeLinecap="round" strokeLinejoin="round" d="M13 5l7 7-7 7M5 5l7 7-7 7" />
                  </svg>
                )}
              </div>
            ))}
          </div>
        </div>

        <div className="grid gap-8 lg:grid-cols-[1fr_420px]">
          {/* 左栏：上传 + 改写 */}
          <div className="space-y-6">
            {/* 上传 */}
            <div className="bg-white rounded-3xl p-6 sm:p-8 border-2 border-gray-300" style={{boxShadow:'0 2px 8px rgba(0,0,0,0.08)'}}>
              <div className="flex items-center gap-3 mb-5">
                <div className="w-10 h-10 rounded-xl bg-purple-100 flex items-center justify-center">
                  <svg className="w-5 h-5 text-purple-700" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2.5}>
                    <path strokeLinecap="round" strokeLinejoin="round" d="M4 16v1a3 3 0 003 3h10a3 3 0 003-3v-1m-4-8l-4-4m0 0L8 8m4-4v12" />
                  </svg>
                </div>
                <div>
                  <h2 className="text-lg font-extrabold text-gray-900">上传内容</h2>
                  <p className="text-sm font-semibold text-gray-600">粘贴论文正文或 AIGC 检测报告</p>
                </div>
              </div>
              <form className="space-y-4" onSubmit={handleUpload}>
                <div>
                  <label className="block text-sm font-bold text-gray-800 mb-1.5">论文内容</label>
                  <textarea name="paper" value={paper} onChange={(e) => setPaper(e.target.value)}
                    rows={6}
                    className="w-full rounded-2xl border-2 border-gray-400 bg-white px-4 py-3.5 text-gray-900 font-medium outline-none resize-y placeholder:text-gray-500 focus:border-purple-500 focus:ring-4 focus:ring-purple-100"
                    placeholder="直接粘贴论文正文内容，系统将对其进行智能人性化改写..." />
                </div>
                <div>
                  <label className="block text-sm font-bold text-gray-800 mb-1.5">
                    AIGC 检测报告 <span className="text-gray-500 font-semibold">（可选）</span>
                  </label>
                  <textarea name="report" value={report} onChange={(e) => setReport(e.target.value)}
                    rows={4}
                    className="w-full rounded-2xl border-2 border-gray-400 bg-white px-4 py-3.5 text-gray-900 font-medium outline-none resize-y placeholder:text-gray-500 focus:border-purple-500 focus:ring-4 focus:ring-purple-100"
                    placeholder="粘贴知网 / 维普等平台的检测报告，帮助系统精准定位高风险段落..." />
                </div>
                <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-3 pt-1">
                  <button type="submit" disabled={uploadStatus === 'loading'}
                    className="rounded-full px-6 py-3 font-bold text-white bg-purple-600 hover:bg-purple-700 disabled:opacity-50 transition-all"
                    style={{boxShadow:'0 4px 14px rgba(124,58,237,0.3)'}}>
                    {uploadStatus === 'loading' ? '保存中...' : '保存上传记录'}
                  </button>
                  {uploadStatus === 'success' && <span className="badge-green text-sm">✓ 上传成功</span>}
                  {uploadStatus && uploadStatus !== 'loading' && uploadStatus !== 'success' && (
                    <span className="text-sm font-bold text-red-700 bg-red-50 border-2 border-red-400 rounded-xl px-4 py-2">{uploadStatus}</span>
                  )}
                </div>
              </form>
            </div>

            {/* AI改写 */}
            <div className="bg-white rounded-3xl p-6 sm:p-8 border-2 border-gray-300" style={{boxShadow:'0 2px 8px rgba(0,0,0,0.08)'}}>
              <div className="flex items-center gap-3 mb-5">
                <div className="w-10 h-10 rounded-xl bg-green-100 flex items-center justify-center">
                  <svg className="w-5 h-5 text-green-700" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2.5}>
                    <path strokeLinecap="round" strokeLinejoin="round" d="M13 10V3L4 14h7v7l9-11h-7z" />
                  </svg>
                </div>
                <div>
                  <h2 className="text-lg font-extrabold text-gray-900">AI 自动优化</h2>
                  <p className="text-sm font-semibold text-gray-600">语义深层重构，降低 AIGC 检测率</p>
                </div>
              </div>
              <div className="space-y-2.5 mb-5">
                {['避免近义词汇重复，丰富词汇多样性','去除模板化顺序词与过渡标记','逗号长句连接，打破规律性断句','段落间自然过渡，去结构化标记'].map((t,i)=>(
                  <div key={i} className="flex items-center gap-2.5 text-sm font-bold text-gray-700">
                    <span className="w-5 h-5 rounded-full bg-green-100 flex items-center justify-center text-green-700 text-xs font-extrabold">✓</span>
                    {t}
                  </div>
                ))}
              </div>
              <button
                onClick={handleRewrite}
                disabled={rewriteStatus === 'loading' || (!paper.trim() && !report.trim())}
                className="w-full rounded-full py-3.5 font-bold text-white bg-purple-600 hover:bg-purple-700 disabled:opacity-50 transition-all"
                style={{boxShadow:'0 4px 14px rgba(124,58,237,0.3)'}}>
                {rewriteStatus === 'loading' ? '🔄 优化中...' : '🚀 开始优化'}
              </button>
              {rewriteStatus === 'success' && (
                <div className="mt-3 flex items-center gap-2 rounded-2xl bg-green-100 border-2 border-green-500 px-4 py-3">
                  <span className="font-extrabold text-green-800">✓</span>
                  <span className="text-sm font-bold text-green-800">优化完成！查看右侧结果</span>
                </div>
              )}
              {rewriteStatus && rewriteStatus !== 'loading' && rewriteStatus !== 'success' && (
                <div className="mt-3 rounded-2xl bg-red-50 border-2 border-red-400 px-4 py-3 text-sm font-bold text-red-700">{rewriteStatus}</div>
              )}
            </div>
          </div>

          {/* 右栏：结果 + 分析 */}
          <div className="space-y-6">
            <div className="bg-white rounded-3xl p-6 sm:p-8 border-2 border-gray-300" style={{boxShadow:'0 2px 8px rgba(0,0,0,0.08)'}}>
              <div className="flex items-center justify-between mb-4">
                <h2 className="text-lg font-extrabold text-gray-900">优化结果</h2>
                {result && (
                  <button onClick={download}
                    className="flex items-center gap-1.5 rounded-full px-4 py-2 text-sm font-bold text-white bg-purple-600 hover:bg-purple-700 transition-all">
                    <svg className="w-3.5 h-3.5" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={3}>
                      <path strokeLinecap="round" strokeLinejoin="round" d="M4 16v1a3 3 0 003 3h10a3 3 0 003-3v-1m-4-4l-4 4m0 0l-4-4m4 4V4" />
                    </svg>
                    下载 TXT
                  </button>
                )}
              </div>
              <textarea value={result} readOnly rows={12}
                className="w-full rounded-2xl border-2 border-gray-400 bg-gray-50 px-4 py-3.5 text-gray-900 font-medium outline-none resize-y text-sm"
                placeholder="优化后的文本将显示在这里..." />
              {result && (
                <p className="mt-2 text-xs font-bold text-gray-600">
                  共 {result.replace(/[^一-鿿]/g, '').length} 个汉字
                </p>
              )}
            </div>

            <div className="bg-white rounded-3xl p-6 sm:p-8 border-2 border-gray-300" style={{boxShadow:'0 2px 8px rgba(0,0,0,0.08)'}}>
              <div className="flex items-center gap-3 mb-4">
                <div className="w-10 h-10 rounded-xl bg-purple-100 flex items-center justify-center">
                  <svg className="w-5 h-5 text-purple-700" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2.5}>
                    <path strokeLinecap="round" strokeLinejoin="round" d="M9 19v-6a2 2 0 00-2-2H5a2 2 0 00-2 2v6a2 2 0 002 2h2a2 2 0 002-2zm0 0V9a2 2 0 012-2h2a2 2 0 012 2v10m-6 0a2 2 0 002 2h2a2 2 0 002-2m0 0V5a2 2 0 012-2h2a2 2 0 012 2v14a2 2 0 01-2 2h-2a2 2 0 01-2-2z" />
                  </svg>
                </div>
                <div>
                  <h2 className="text-lg font-extrabold text-gray-900">分析报告</h2>
                  <p className="text-sm font-semibold text-gray-600">改写效果统计</p>
                </div>
              </div>
              {analysis.length === 0 ? (
                <div className="text-center py-10">
                  <div className="w-12 h-12 mx-auto rounded-full bg-gray-300 flex items-center justify-center mb-3">
                    <svg className="w-6 h-6 text-gray-500" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
                      <path strokeLinecap="round" strokeLinejoin="round" d="M9 17v-2m3 2v-4m3 4v-6m2 10H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z" />
                    </svg>
                  </div>
                  <p className="text-sm font-bold text-gray-600">暂无分析结果</p>
                  <p className="text-xs font-semibold text-gray-500 mt-1">点击左侧「开始优化」获取详细报告</p>
                </div>
              ) : (
                <div className="space-y-3">
                  {analysis.map((item, i) => (
                    <div key={i} className="rounded-2xl border-2 border-gray-300 bg-gray-100 p-4">
                      <div className="flex items-start gap-2.5">
                        <span className="w-5 h-5 rounded-full bg-purple-200 flex items-center justify-center text-purple-800 text-xs font-extrabold flex-shrink-0 mt-0.5">
                          {i + 1}
                        </span>
                        <p className="text-sm font-bold text-gray-700 leading-relaxed">{item}</p>
                      </div>
                    </div>
                  ))}
                </div>
              )}
            </div>
          </div>
        </div>
      </main>

      <footer className="border-t-2 border-gray-300 bg-white mt-12 py-8 text-center">
        <p className="text-sm font-bold text-gray-700">© 2026 Shadow AI · 中文论文 AI 率优化平台</p>
        <div className="flex justify-center gap-6 mt-3 text-xs font-bold text-gray-600">
          <span>🔒 数据加密保护</span> <span className="text-gray-400">·</span> <span>不存储原文</span> <span className="text-gray-400">·</span> <span>处理后自动删除</span>
        </div>
      </footer>
    </div>
  );
}
