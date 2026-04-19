import React, { useState } from 'react';
import { TrendingUp, Bell, ChevronDown, LogOut, User, Shield, Zap } from 'lucide-react';
import { useAuth } from '../../context/AuthContext';

export default function Navbar({ onSearch, searchQuery }) {
  const { user, logout } = useAuth();
  const [dropdownOpen, setDropdownOpen] = useState(false);

  return (
    <nav className="sticky top-0 z-50 glass border-b border-electric-500/10">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="flex items-center justify-between h-16">

          {/* Logo */}
          <div className="flex items-center gap-3">
            <div className="relative">
              <div className="w-9 h-9 rounded-xl bg-gradient-to-br from-electric-500 to-indigo-600 flex items-center justify-center">
                <TrendingUp size={18} className="text-white" />
              </div>
              <div className="absolute inset-0 rounded-xl bg-gradient-to-br from-electric-500 to-indigo-600 blur-md opacity-40" />
            </div>
            <span className="font-display text-xl font-bold gradient-text hidden sm:block">StockAI</span>
            <span className="ml-1 text-xs font-mono bg-electric-500/10 text-electric-400 border border-electric-500/20 px-2 py-0.5 rounded-full hidden sm:block">PRO</span>
          </div>

          {/* Center Search */}
          <div className="flex-1 max-w-sm mx-6 hidden md:block">
            <div className="relative">
              <input
                type="text"
                placeholder="Search stocks… AAPL, TSLA, NVDA"
                value={searchQuery}
                onChange={e => onSearch && onSearch(e.target.value)}
                className="input-field py-2 text-sm"
              />
            </div>
          </div>

          {/* Right */}
          <div className="flex items-center gap-3">
            {/* Bell */}
            <button className="relative p-2 rounded-xl text-slate-400 hover:text-electric-400 hover:bg-electric-500/10 transition-all duration-200">
              <Bell size={18} />
              <span className="absolute top-1.5 right-1.5 w-2 h-2 bg-electric-500 rounded-full animate-pulse-slow" />
            </button>

            {/* Plan badge */}
            <div className="hidden sm:flex items-center gap-1.5 glass px-3 py-1.5 rounded-xl border border-electric-500/20">
              <Zap size={13} className="text-yellow-400" />
              <span className="text-xs font-display font-medium text-slate-300 capitalize">{user?.plan || 'free'}</span>
            </div>

            {/* User dropdown */}
            <div className="relative">
              <button
                onClick={() => setDropdownOpen(v => !v)}
                className="flex items-center gap-2 glass px-3 py-2 rounded-xl hover:border-electric-500/30 transition-all duration-200 border border-transparent"
              >
                <div className="w-7 h-7 rounded-lg bg-gradient-to-br from-electric-500 to-indigo-600 flex items-center justify-center text-white text-xs font-bold font-display">
                  {user?.name?.[0]?.toUpperCase() || 'U'}
                </div>
                <span className="text-sm font-medium text-slate-200 hidden sm:block font-display">
                  {user?.name?.split(' ')[0] || 'User'}
                </span>
                <ChevronDown size={14} className={`text-slate-400 transition-transform duration-200 ${dropdownOpen ? 'rotate-180' : ''}`} />
              </button>

              {dropdownOpen && (
                <>
                  <div className="fixed inset-0 z-40" onClick={() => setDropdownOpen(false)} />
                  <div className="absolute right-0 top-full mt-2 w-56 glass rounded-xl border border-electric-500/15 shadow-2xl shadow-black/50 z-50 overflow-hidden animate-slide-up">
                    {/* User info */}
                    <div className="px-4 py-3 border-b border-slate-700/50">
                      <p className="text-sm font-display font-semibold text-white truncate">{user?.name}</p>
                      <p className="text-xs text-slate-400 truncate">{user?.email}</p>
                    </div>

                    <div className="py-1.5">
                      <button className="w-full flex items-center gap-3 px-4 py-2.5 text-sm text-slate-300 hover:bg-electric-500/10 hover:text-electric-400 transition-all duration-150 font-body">
                        <User size={15} />
                        My Profile
                      </button>
                      <button className="w-full flex items-center gap-3 px-4 py-2.5 text-sm text-slate-300 hover:bg-electric-500/10 hover:text-electric-400 transition-all duration-150 font-body">
                        <Shield size={15} />
                        Security
                      </button>
                    </div>

                    <div className="border-t border-slate-700/50 py-1.5">
                      <button
                        onClick={() => { setDropdownOpen(false); logout(); }}
                        className="w-full flex items-center gap-3 px-4 py-2.5 text-sm text-red-400 hover:bg-red-500/10 transition-all duration-150 font-body"
                      >
                        <LogOut size={15} />
                        Sign Out
                      </button>
                    </div>
                  </div>
                </>
              )}
            </div>
          </div>
        </div>
      </div>
    </nav>
  );
}
