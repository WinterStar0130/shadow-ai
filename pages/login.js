import { useState } from 'react';
import { useRouter } from 'next/router';

const apiUrl = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000/api';

export default function Login() {
  const router = useRouter();
  const [email, setEmail] = useState('');
  const [phone, setPhone] = useState('');
  const [loginType, setLoginType] = useState('email');
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);

  const handleSubmit = async (event) => {
    event.preventDefault();
    setError('');
    setLoading(true);
    const payload = {
      login_type: loginType,
      email: loginType === 'email' ? email : undefined,
      phone: loginType === 'phone' ? phone : undefined,
    };
    try {
      const resp = await fetch(`${apiUrl}/login`, {
        method: 'POST', headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(payload),
      });
      const data = await resp.json();
      if (resp.ok) {
        localStorage.setItem('shadow_ai_token', data.token);
        router.push('/dashboard');
      } else {
        setError(data.detail || '登录失败');
      }
    } catch { setError('网络错误，请重试'); }
    finally { setLoading(false); }
  };

  return (
    <div className="min-h-screen flex flex-col" style={{background:'#CC88FF'}}>
      {/* Header */}
      <header className="flex items-center justify-between px-6 py-4 bg-white border-b-2 border-gray-300">
        <div className="flex items-center gap-2.5">
          <div className="w-9 h-9 rounded-xl bg-purple-600 flex items-center justify-center"
               style={{boxShadow:'0 4px 12px rgba(124,58,237,0.35)'}}>
            <svg className="w-5 h-5 text-white" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2.5}>
              <path strokeLinecap="round" strokeLinejoin="round" d="M9.663 17h4.673M12 3v1m6.364 1.636l-.707.707M21 12h-1M4 12H3m3.343-5.657l-.707-.707m2.828 9.9a5 5 0 117.072 0l-.548.547A3.374 3.374 0 0014 18.469V19a2 2 0 11-4 0v-.531c0-.895-.356-1.754-.988-2.386l-.548-.547z" />
            </svg>
          </div>
          <span className="text-xl font-extrabold text-gray-900">Shadow AI</span>
        </div>
        <span className="text-sm font-semibold text-gray-600">中文论文 AI 率优化平台</span>
      </header>

      <main className="flex-1 flex items-center justify-center px-6 py-12">
        <div className="w-full max-w-md">
          <div className="bg-white rounded-3xl p-8 sm:p-10 page-enter"
               style={{border:'2px solid #d1d5db', boxShadow:'0 8px 30px rgba(0,0,0,0.1)'}}>

            <div className="text-center mb-8">
              <div className="inline-flex items-center justify-center w-14 h-14 rounded-2xl mb-5"
                   style={{background:'#ede9fe'}}>
                <svg className="w-7 h-7 text-purple-700" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
                  <path strokeLinecap="round" strokeLinejoin="round" d="M16 7a4 4 0 11-8 0 4 4 0 018 0zM12 14a7 7 0 00-7 7h14a7 7 0 00-7-7z" />
                </svg>
              </div>
              <h1 className="text-2xl font-extrabold text-gray-900">登录 Shadow AI</h1>
              <p className="mt-2 text-sm font-semibold text-gray-600">中文论文 AI 率优化平台</p>
            </div>

            {/* 切换 */}
            <div className="flex gap-2 p-1.5 rounded-2xl bg-gray-200 mb-7">
              {['📧 邮箱', '📱 手机', '💬 微信'].map((label, i) => {
                const keys = ['email', 'phone', 'wechat'];
                const active = loginType === keys[i];
                return (
                  <button key={keys[i]}
                    onClick={() => setLoginType(keys[i])}
                    className={`flex-1 rounded-xl py-3 text-sm font-bold transition-all ${
                      active ? 'bg-white text-gray-900 shadow border border-gray-300' : 'text-gray-900'
                    }`}>
                    {label}
                  </button>
                );
              })}
            </div>

            <form className="space-y-5" onSubmit={handleSubmit}>
              {loginType === 'email' && (
                <div>
                  <label className="block text-sm font-bold text-gray-800 mb-1.5">邮箱地址</label>
                  <input type="email" value={email} onChange={(e) => setEmail(e.target.value)}
                    className="w-full rounded-2xl border-2 border-gray-400 bg-white px-4 py-3.5 text-gray-900 font-medium outline-none placeholder:text-gray-500 focus:border-purple-500 focus:ring-4 focus:ring-purple-100"
                    placeholder="请输入邮箱地址" required />
                </div>
              )}
              {loginType === 'phone' && (
                <div>
                  <label className="block text-sm font-bold text-gray-800 mb-1.5">手机号</label>
                  <input type="tel" value={phone} onChange={(e) => setPhone(e.target.value)}
                    className="w-full rounded-2xl border-2 border-gray-400 bg-white px-4 py-3.5 text-gray-900 font-medium outline-none placeholder:text-gray-500 focus:border-purple-500 focus:ring-4 focus:ring-purple-100"
                    placeholder="请输入手机号" required />
                </div>
              )}
              {loginType === 'wechat' && (
                <div className="rounded-2xl border-2 border-dashed border-purple-400 bg-purple-50 p-8 text-center">
                  <p className="text-sm font-bold text-gray-800">微信扫码登录</p>
                  <p className="mt-1 text-sm font-medium text-gray-600">请使用微信扫描二维码登录</p>
                  <p className="mt-3 text-sm font-semibold text-gray-500">当前可使用邮箱或手机号登录体验</p>
                </div>
              )}

              {error && (
                <div className="flex items-center gap-2 rounded-2xl bg-red-50 border-2 border-red-400 px-4 py-3">
                  <span className="text-sm font-bold text-red-700">{error}</span>
                </div>
              )}

              <button
                type="submit" disabled={loading}
                className="w-full rounded-full py-3.5 text-base font-bold text-white bg-purple-600 hover:bg-purple-700 disabled:opacity-50 transition-all"
                style={{boxShadow:'0 4px 14px rgba(124,58,237,0.35)'}}>
                {loading ? '登录中...' : '登录并进入后台'}
              </button>
            </form>

            <div className="mt-7 pt-6 border-t-2 border-gray-300">
              <div className="flex justify-center gap-6 text-xs font-bold text-gray-600">
                <span>🔒 数据加密</span> <span>🛡️ 隐私保护</span> <span>⚡ 快速处理</span>
              </div>
            </div>
          </div>
          <p className="mt-6 text-center text-xs font-semibold text-gray-500">
            注册即同意 <a href="#" className="text-purple-700 font-bold">服务协议</a> 和 <a href="#" className="text-purple-700 font-bold">隐私政策</a>
          </p>
        </div>
      </main>
      <footer className="py-6 text-center text-xs font-semibold text-gray-500 bg-white border-t-2 border-gray-300">
        © 2026 Shadow AI
      </footer>
    </div>
  );
}
