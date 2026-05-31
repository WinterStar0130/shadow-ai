import { useState } from "react";
import { login } from "../lib/api";

export default function LoginForm({ onLogin }) {
  const [email, setEmail] = useState("");
  const [phone, setPhone] = useState("");
  const [loginType, setLoginType] = useState("email");
  const [loading, setLoading] = useState(false);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);
    try {
      const data = await login({ email, phone, login_type: loginType });
      if (data.token) {
        localStorage.setItem('shadow_ai_token', data.token);
        onLogin?.(data.token);
      } else {
        alert("登录失败");
      }
    } catch (err) {
      alert(err.message || "登录失败");
    } finally {
      setLoading(false);
    }
  };

  return (
    <form onSubmit={handleSubmit} className="flex flex-col gap-3">
      <div className="flex gap-2">
        <button
          type="button"
          onClick={() => setLoginType('email')}
          className={`flex-1 rounded-full py-2 text-sm font-medium ${loginType === 'email' ? 'bg-glow text-night' : 'text-slate-400'}`}>
          邮箱
        </button>
        <button
          type="button"
          onClick={() => setLoginType('phone')}
          className={`flex-1 rounded-full py-2 text-sm font-medium ${loginType === 'phone' ? 'bg-glow text-night' : 'text-slate-400'}`}>
          手机号
        </button>
      </div>

      {loginType === 'email' && (
        <input
          placeholder="邮箱"
          value={email}
          onChange={(e) => setEmail(e.target.value)}
          className="rounded-2xl border border-white/10 bg-[#111827] px-4 py-3 text-white outline-none"
          required
        />
      )}

      {loginType === 'phone' && (
        <input
          placeholder="手机号"
          value={phone}
          onChange={(e) => setPhone(e.target.value)}
          className="rounded-2xl border border-white/10 bg-[#111827] px-4 py-3 text-white outline-none"
          required
        />
      )}

      <button
        type="submit"
        disabled={loading}
        className="rounded-2xl bg-glow px-5 py-3 font-semibold text-night disabled:opacity-60"
      >
        {loading ? '登录中...' : '登录并进入后台'}
      </button>
    </form>
  );
}
