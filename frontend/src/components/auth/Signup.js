import React, { useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { Eye, EyeOff, Mail, Lock, User, TrendingUp, AlertCircle, CheckCircle2 } from 'lucide-react';
import { useAuth } from '../../context/AuthContext';

const PasswordStrength = ({ password }) => {
  const checks = [
    { label: '6+ characters', ok: password.length >= 6 },
    { label: 'Uppercase letter', ok: /[A-Z]/.test(password) },
    { label: 'Number', ok: /\d/.test(password) },
  ];
  const score = checks.filter(c => c.ok).length;
  const colors = ['bg-red-500', 'bg-yellow-500', 'bg-green-500'];
  const labels = ['Weak', 'Fair', 'Strong'];
  if (!password) return null;

  return (
    <div className="mt-2">
      <div className="flex gap-1 mb-1.5">
        {[0, 1, 2].map(i => (
          <div key={i} className={`h-1 flex-1 rounded-full transition-all duration-300 ${i < score ? colors[score - 1] : 'bg-slate-700'}`} />
        ))}
      </div>
      <div className="flex items-center justify-between">
        <div className="flex gap-3">
          {checks.map((c, i) => (
            <span key={i} className={`text-xs flex items-center gap-1 ${c.ok ? 'text-green-400' : 'text-slate-600'}`}>
              <CheckCircle2 size={10} />
              {c.label}
            </span>
          ))}
        </div>
        {score > 0 && <span className={`text-xs font-medium ${score === 3 ? 'text-green-400' : score === 2 ? 'text-yellow-400' : 'text-red-400'}`}>{labels[score - 1]}</span>}
      </div>
    </div>
  );
};

export default function Signup() {
  const navigate = useNavigate();
  const { register } = useAuth();

  const [form,    setForm]    = useState({ name: '', email: '', password: '', confirmPassword: '' });
  const [errors,  setErrors]  = useState({});
  const [loading, setLoading] = useState(false);
  const [apiErr,  setApiErr]  = useState('');
  const [showPw,  setShowPw]  = useState(false);

  const validate = () => {
    const e = {};
    if (!form.name || form.name.trim().length < 2) e.name = 'Name must be at least 2 characters';
    if (!form.email || !/\S+@\S+\.\S+/.test(form.email)) e.email = 'Enter a valid email';
    if (!form.password || form.password.length < 6)       e.password = 'Minimum 6 characters';
    if (form.password !== form.confirmPassword)            e.confirmPassword = 'Passwords do not match';
    setErrors(e);
    return !Object.keys(e).length;
  };

  const handleSubmit = async (ev) => {
    ev.preventDefault();
    setApiErr('');
    if (!validate()) return;
    setLoading(true);
    try {
      const res = await register(form.name, form.email, form.password);
      if (res.success) navigate('/dashboard');
      else setApiErr(res.message || 'Registration failed. Please try again.');
    } catch {
      setApiErr('Network error. Make sure the backend is running.');
    } finally {
      setLoading(false);
    }
  };

  const update = (field) => (e) => {
    setForm(f => ({ ...f, [field]: e.target.value }));
    setErrors(er => ({ ...er, [field]: '' }));
  };

  return (
    <div className="min-h-screen bg-navy-950 bg-grid flex items-center justify-center p-4 relative overflow-hidden">
      <div className="absolute top-1/3 right-1/4 w-72 h-72 bg-purple-500/8 rounded-full blur-3xl animate-float pointer-events-none" />
      <div className="absolute bottom-1/3 left-1/4 w-64 h-64 bg-electric-500/8 rounded-full blur-3xl animate-float pointer-events-none" style={{ animationDelay: '3s' }} />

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
          <h1 className="font-display text-3xl font-bold text-white mb-1">Create account</h1>
          <p className="text-slate-400 text-sm">Join thousands of premium traders</p>
        </div>

        {/* Benefits */}
        <div className="flex gap-3 mb-6">
          {['AI Predictions', 'Real-time Charts', 'Portfolio Track'].map((b, i) => (
            <div key={i} className="flex-1 glass rounded-xl p-2.5 text-center">
              <p className="text-xs text-electric-400 font-medium font-display">{b}</p>
            </div>
          ))}
        </div>

        {/* Card */}
        <div className="glass rounded-2xl p-8 neon-border">
          {apiErr && (
            <div className="mb-5 flex items-start gap-3 bg-red-500/10 border border-red-500/30 rounded-xl p-4 animate-slide-up">
              <AlertCircle size={18} className="text-red-400 flex-shrink-0 mt-0.5" />
              <p className="text-red-400 text-sm">{apiErr}</p>
            </div>
          )}

          <form onSubmit={handleSubmit} className="space-y-4">
            {/* Name */}
            <div>
              <label className="block text-sm font-medium text-slate-300 mb-1.5 font-display">Full Name</label>
              <div className="relative">
                <User size={16} className="absolute left-3.5 top-1/2 -translate-y-1/2 text-slate-500" />
                <input type="text" className={`input-field pl-10 ${errors.name ? 'border-red-500/60' : ''}`}
                  placeholder="Ramesh Kumar" value={form.name} onChange={update('name')} />
              </div>
              {errors.name && <p className="text-red-400 text-xs mt-1.5">{errors.name}</p>}
            </div>

            {/* Email */}
            <div>
              <label className="block text-sm font-medium text-slate-300 mb-1.5 font-display">Email Address</label>
              <div className="relative">
                <Mail size={16} className="absolute left-3.5 top-1/2 -translate-y-1/2 text-slate-500" />
                <input type="email" className={`input-field pl-10 ${errors.email ? 'border-red-500/60' : ''}`}
                  placeholder="you@example.com" value={form.email} onChange={update('email')} />
              </div>
              {errors.email && <p className="text-red-400 text-xs mt-1.5">{errors.email}</p>}
            </div>

            {/* Password */}
            <div>
              <label className="block text-sm font-medium text-slate-300 mb-1.5 font-display">Password</label>
              <div className="relative">
                <Lock size={16} className="absolute left-3.5 top-1/2 -translate-y-1/2 text-slate-500" />
                <input type={showPw ? 'text' : 'password'} className={`input-field pl-10 pr-12 ${errors.password ? 'border-red-500/60' : ''}`}
                  placeholder="••••••••" value={form.password} onChange={update('password')} />
                <button type="button" onClick={() => setShowPw(v => !v)}
                  className="absolute right-3.5 top-1/2 -translate-y-1/2 text-slate-500 hover:text-electric-400 transition-colors">
                  {showPw ? <EyeOff size={16} /> : <Eye size={16} />}
                </button>
              </div>
              {errors.password && <p className="text-red-400 text-xs mt-1.5">{errors.password}</p>}
              <PasswordStrength password={form.password} />
            </div>

            {/* Confirm Password */}
            <div>
              <label className="block text-sm font-medium text-slate-300 mb-1.5 font-display">Confirm Password</label>
              <div className="relative">
                <Lock size={16} className="absolute left-3.5 top-1/2 -translate-y-1/2 text-slate-500" />
                <input type={showPw ? 'text' : 'password'} className={`input-field pl-10 ${errors.confirmPassword ? 'border-red-500/60' : ''}`}
                  placeholder="••••••••" value={form.confirmPassword} onChange={update('confirmPassword')} />
                {form.password && form.confirmPassword && form.password === form.confirmPassword && (
                  <CheckCircle2 size={16} className="absolute right-3.5 top-1/2 -translate-y-1/2 text-green-400" />
                )}
              </div>
              {errors.confirmPassword && <p className="text-red-400 text-xs mt-1.5">{errors.confirmPassword}</p>}
            </div>

            <button type="submit" disabled={loading}
              className="w-full btn-primary py-3.5 flex items-center justify-center gap-2 text-base mt-2 disabled:opacity-60 disabled:cursor-not-allowed">
              {loading ? (
                <>
                  <div className="w-5 h-5 border-2 border-white/30 border-t-white rounded-full animate-spin" />
                  <span>Creating account...</span>
                </>
              ) : (
                <span>Create Free Account</span>
              )}
            </button>
          </form>

          <p className="text-center text-slate-400 text-sm mt-5">
            Already have an account?{' '}
            <Link to="/login" className="text-electric-400 font-medium hover:text-electric-300 transition-colors">
              Sign in →
            </Link>
          </p>
        </div>
      </div>
    </div>
  );
}
