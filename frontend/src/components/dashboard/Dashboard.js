import React, { useState, useCallback } from 'react';
import { Search, X } from 'lucide-react';
import Navbar        from './Navbar';
import StockChart    from './StockChart';
import PredictionPanel from './PredictionPanel';
import MarketOverview  from './MarketOverview';
import StatsCards      from './StatsCards';
import { useAuth } from '../../context/AuthContext';

const ML_API   = 'http://localhost:5001/api';
const NODE_API = 'http://localhost:5000/api';

const POPULAR = ['AAPL', 'NVDA', 'TSLA', 'MSFT', 'GOOGL', 'META', 'AMZN', 'AMD'];

export default function Dashboard() {
  const { user, token } = useAuth();

  const [searchQuery,  setSearchQuery]  = useState('');
  const [symbol,       setSymbol]       = useState('');
  const [chartData,    setChartData]    = useState([]);
  const [prediction,   setPrediction]   = useState(null);
  const [chartLoading, setChartLoading] = useState(false);
  const [predLoading,  setPredLoading]  = useState(false);
  const [error,        setError]        = useState('');

  // ── Load chart data ──────────────────────────────────────────
  const loadChartData = useCallback(async (sym) => {
    setChartLoading(true);
    setError('');
    try {
      const res  = await fetch(`${ML_API}/chart-data?symbol=${sym}&period=90`);
      const data = await res.json();
      if (data.success) setChartData(data.data);
    } catch {
      setError('Could not load chart data. Is the ML backend running on port 5001?');
      // Fallback: generate basic chart
      setChartData([]);
    } finally {
      setChartLoading(false);
    }
  }, []);

  // ── Select symbol ────────────────────────────────────────────
  const handleSelectSymbol = useCallback((sym) => {
    setSymbol(sym.toUpperCase());
    setSearchQuery('');
    setPrediction(null);
    loadChartData(sym.toUpperCase());
  }, [loadChartData]);

  // ── Search submit ────────────────────────────────────────────
  const handleSearch = (e) => {
    e.preventDefault();
    if (searchQuery.trim()) handleSelectSymbol(searchQuery.trim());
  };

  // ── Predict ──────────────────────────────────────────────────
  const handlePredict = useCallback(async () => {
    if (!symbol) return;
    setPredLoading(true);
    setPrediction(null);
    setError('');
    try {
      const res  = await fetch(`${ML_API}/predict`, {
        method:  'POST',
        headers: { 'Content-Type': 'application/json' },
        body:    JSON.stringify({ symbol }),
      });
      const data = await res.json();
      if (data.success) {
        setPrediction(data.prediction);
        if (data.price_history?.length) setChartData(data.price_history);

        // Save to Node backend (if authenticated)
        if (token) {
          fetch(`${NODE_API}/stocks/save-prediction`, {
            method:  'POST',
            headers: { 'Content-Type': 'application/json', Authorization: `Bearer ${token}` },
            body:    JSON.stringify({
              symbol,
              prediction: data.prediction.direction,
              confidence: data.prediction.confidence,
            }),
          }).catch(() => {});
        }
      } else {
        setError(data.message || 'Prediction failed.');
      }
    } catch {
      setError('ML Backend unreachable. Run `python app.py` in ml-backend/.');
    } finally {
      setPredLoading(false);
    }
  }, [symbol, token]);

  return (
    <div className="min-h-screen bg-navy-950 bg-grid">
      <Navbar onSearch={setSearchQuery} searchQuery={searchQuery} />

      <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8 space-y-6">

        {/* ── Welcome Banner ─────────────────────────────────── */}
        <div className="animate-slide-up">
          <h1 className="font-display text-2xl font-bold text-white">
            Good {new Date().getHours() < 12 ? 'morning' : new Date().getHours() < 18 ? 'afternoon' : 'evening'},{' '}
            <span className="gradient-text">{user?.name?.split(' ')[0]} 👋</span>
          </h1>
          <p className="text-slate-400 text-sm mt-0.5 font-body">Here's your AI-powered market dashboard</p>
        </div>

        {/* ── Stats Row ─────────────────────────────────────── */}
        <StatsCards />

        {/* ── Search Bar (mobile) ───────────────────────────── */}
        <form onSubmit={handleSearch} className="relative md:hidden animate-slide-up stagger-2">
          <Search size={16} className="absolute left-3.5 top-1/2 -translate-y-1/2 text-slate-500" />
          <input
            type="text"
            value={searchQuery}
            onChange={e => setSearchQuery(e.target.value)}
            placeholder="Search stocks… AAPL, TSLA"
            className="input-field pl-10 pr-10"
          />
          {searchQuery && (
            <button type="button" onClick={() => setSearchQuery('')}
              className="absolute right-3.5 top-1/2 -translate-y-1/2 text-slate-500 hover:text-white">
              <X size={15} />
            </button>
          )}
        </form>

        {/* ── Popular Chips ─────────────────────────────────── */}
        <div className="flex flex-wrap gap-2 animate-slide-up stagger-3">
          <span className="text-xs text-slate-500 font-mono self-center mr-1">Popular:</span>
          {POPULAR.map(s => (
            <button key={s} onClick={() => handleSelectSymbol(s)}
              className={`text-xs font-mono px-3 py-1.5 rounded-full border transition-all duration-200
                ${symbol === s
                  ? 'bg-electric-500/20 border-electric-500/50 text-electric-400'
                  : 'border-slate-700/50 text-slate-400 hover:border-electric-500/30 hover:text-electric-400'
                }`}>
              {s}
            </button>
          ))}
        </div>

        {/* ── Error Banner ─────────────────────────────────── */}
        {error && (
          <div className="flex items-center gap-3 bg-amber-500/10 border border-amber-500/30 rounded-xl px-4 py-3 text-amber-400 text-sm animate-slide-up">
            <span>⚠</span>
            <span className="font-body">{error}</span>
            <button onClick={() => setError('')} className="ml-auto text-amber-500 hover:text-amber-300"><X size={14} /></button>
          </div>
        )}

        {/* ── Market Overview ───────────────────────────────── */}
        <div className="animate-slide-up stagger-4">
          <MarketOverview onSelectSymbol={handleSelectSymbol} />
        </div>

        {/* ── Chart + Prediction ───────────────────────────── */}
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6 animate-slide-up stagger-5">
          <div className="lg:col-span-2">
            <StockChart
              data={chartData}
              symbol={symbol || 'Select a stock'}
              isLoading={chartLoading}
            />
          </div>
          <div className="lg:col-span-1">
            <PredictionPanel
              prediction={prediction}
              isLoading={predLoading}
              onPredict={handlePredict}
              symbol={symbol}
            />
          </div>
        </div>

        {/* ── Empty state ───────────────────────────────────── */}
        {!symbol && !chartLoading && (
          <div className="glass rounded-2xl neon-border p-12 text-center animate-slide-up">
            <div className="w-16 h-16 rounded-2xl bg-gradient-to-br from-electric-500/20 to-indigo-500/20 flex items-center justify-center mx-auto mb-4 border border-electric-500/20">
              <Search size={28} className="text-electric-400 opacity-70" />
            </div>
            <h3 className="font-display text-lg font-bold text-white mb-2">Search for a Stock</h3>
            <p className="text-slate-500 text-sm font-body max-w-xs mx-auto">
              Enter any stock symbol or click one of the popular tickers above to load real-time chart data and AI predictions.
            </p>
          </div>
        )}

        {/* Footer */}
        <div className="text-center py-4 text-slate-700 text-xs font-mono">
          StockAI v3.2.1 • Predictions are for educational use only • Not financial advice
        </div>
      </main>
    </div>
  );
}
