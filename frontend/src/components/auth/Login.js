import React, { useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { Eye, EyeOff, Mail, Lock, TrendingUp, AlertCircle, Zap } from 'lucide-react';
import { useAuth } from '../../context/AuthContext';

const DEMO = { email: 'demo@stockai.com', password: 'demo123' };

export default function Login() {
  const navigate = useNavigate();
  const { login } = useAuth();

  const [form,    setForm]    = useState({ email: '', password: '' });
  const [errors,  setErrors]  = useState({});
  const [loading, setLoading] = useState(false);
  const [apiErr,  setApiErr]  = useState('');
  const [showPw,  setShowPw]  = useState(false);

  const validate = () => {
    const e = {};
    if (!form.email)                              e.email    = 'Email is required';
    else if (!/\S+@\S+\.\S+/.test(form.email))   e.email    = 'Enter a valid email';
    if (!form.password)                           e.password = 'Password is required';
    else if (form.password.length < 6)            e.password = 'Minimum 6 characters';
    setErrors(e);
    return !Object.keys(e).length;
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setApiErr('');
    if (!validate()) return;
    setLoading(true);
    try {
      const res = await login(form.email, form.password);
      if (res.success) navigate('/dashboard');
      else setApiErr(res.message || 'Login failed. Please try again.');
    } catch {
      setApiErr('Network error. Make sure the backend is running.');
    } finally {
      setLoading(false);
    }
  };

  const fillDemo = () => setForm(DEMO);

  return (
    <div className="min-h-screen bg-navy-950 bg-grid flex items-center justify-center p-4 relative overflow-hidden">
      {/* Ambient Orbs */}
      <div className="absolute top-1/4 left-1/4 w-80 h-80 bg-electric-500/10 rounded-full blur-3xl animate-float pointer-events-none" />
      <div className="absolute bottom-1/4 right-1/4 w-64 h-64 bg-indigo-500/10 rounded-full blur-3xl animate-float pointer-events-none" style={{ animationDelay: '2s' }} />

      <div className="w-full max-w-md animate-slide-up">
        {/* Logo */}
        <div className="text-center mb-8">
          <div className="inline-flex items-center gap-3 mb-4">
            <div className="relative">
              <div className="w-12 h-12 rounded-xl bg-gradient-to-br from-electric-500 to-indigo-600 flex items-center justify-center shadow-lg">
                <TrendingUp size={22} className="text-white" />
              </div>
              <div className="absolute inset-0 rounded-xl bg-gradient-to-br from-electric-500 to-indigo-600 blur-lg opacity-50" />
            </div>
            <span className="font-display text-2xl font-bold gradient-text">StockAI</span>
          </div>
          <h1 className="font-display text-3xl font-bold text-white mb-1">Welcome back</h1>
          <p className="text-slate-400 text-sm">Sign in to your premium account</p>
        </div>

        {/* Card */}
        <div className="glass rounded-2xl p-8 neon-border">
          {/* API Error */}
          {apiErr && (
            <div className="mb-5 flex items-start gap-3 bg-red-500/10 border border-red-500/30 rounded-xl p-4 animate-slide-up">
              <AlertCircle size={18} className="text-red-400 flex-shrink-0 mt-0.5" />
              <p className="text-red-400 text-sm">{apiErr}</p>
            </div>
          )}

          <form onSubmit={handleSubmit} className="space-y-5">
            {/* Email */}
            <div>
              <label className="block text-sm font-medium text-slate-300 mb-1.5 font-display">Email Address</label>
              <div className="relative">
                <Mail size={16} className="absolute left-3.5 top-1/2 -translate-y-1/2 text-slate-500" />
                <input
                  type="email"
                  className={`input-field pl-10 ${errors.email ? 'border-red-500/60' : ''}`}
                  placeholder="you@example.com"
                  value={form.email}
                  onChange={e => { setForm(f => ({ ...f, email: e.target.value })); setErrors(er => ({ ...er, email: '' })); }}
                />
              </div>
              {errors.email && <p className="text-red-400 text-xs mt-1.5">{errors.email}</p>}
            </div>

            {/* Password */}
            <div>
              <label className="block text-sm font-medium text-slate-300 mb-1.5 font-display">Password</label>
              <div className="relative">
                <Lock size={16} className="absolute left-3.5 top-1/2 -translate-y-1/2 text-slate-500" />
                <input
                  type={showPw ? 'text' : 'password'}
                  className={`input-field pl-10 pr-12 ${errors.password ? 'border-red-500/60' : ''}`}
                  placeholder="••••••••"
                  value={form.password}
                  onChange={e => { setForm(f => ({ ...f, password: e.target.value })); setErrors(er => ({ ...er, password: '' })); }}
                />
                <button type="button" onClick={() => setShowPw(v => !v)}
                  className="absolute right-3.5 top-1/2 -translate-y-1/2 text-slate-500 hover:text-electric-400 transition-colors">
                  {showPw ? <EyeOff size={16} /> : <Eye size={16} />}
                </button>
              </div>
              {errors.password && <p className="text-red-400 text-xs mt-1.5">{errors.password}</p>}
            </div>

            {/* Submit */}
            <button type="submit" disabled={loading}
              className="w-full btn-primary py-3.5 flex items-center justify-center gap-2 text-base disabled:opacity-60 disabled:cursor-not-allowed">
              {loading ? (
                <>
                  <div className="w-5 h-5 border-2 border-white/30 border-t-white rounded-full animate-spin" />
                  <span>Signing in...</span>
                </>
              ) : (
                <span>Sign In</span>
              )}
            </button>

            {/* Demo Button */}
            <button type="button" onClick={fillDemo}
              className="w-full flex items-center justify-center gap-2 py-3 rounded-xl border border-electric-500/30 text-electric-400 text-sm font-display font-medium hover:bg-electric-500/10 transition-all duration-300">
              <Zap size={15} />
              Fill Demo Credentials
            </button>
          </form>

          <p className="text-center text-slate-400 text-sm mt-6">
            Don't have an account?{' '}
            <Link to="/signup" className="text-electric-400 font-medium hover:text-electric-300 transition-colors">
              Create one free →
            </Link>
          </p>
        </div>

        {/* Footer note */}
        <p className="text-center text-slate-600 text-xs mt-6">
          Secured with JWT • AES-256 encrypted
        </p>
      </div>
    </div>
  );
}
