import React, { useState } from 'react';
import {
  AreaChart, Area, XAxis, YAxis, CartesianGrid, Tooltip,
  ResponsiveContainer, ReferenceLine
} from 'recharts';
import { TrendingUp, TrendingDown } from 'lucide-react';

const PERIODS = ['7D', '14D', '30D', '90D'];

const CustomTooltip = ({ active, payload, label }) => {
  if (!active || !payload?.length) return null;
  const val = payload[0]?.value;
  return (
    <div className="glass rounded-xl p-3 border border-electric-500/20 shadow-xl text-sm">
      <p className="text-slate-400 text-xs mb-1 font-mono">{label}</p>
      <p className="font-display font-bold text-white text-base">${Number(val).toFixed(2)}</p>
      {payload[1] && (
        <p className="text-electric-400 text-xs">Vol: {(payload[1].value / 1e6).toFixed(1)}M</p>
      )}
    </div>
  );
};

export default function StockChart({ data = [], symbol = 'AAPL', isLoading }) {
  const [period, setPeriod] = useState('30D');

  const periodMap = { '7D': 7, '14D': 14, '30D': 30, '90D': 90 };
  const days = periodMap[period];
  const sliced = data.slice(-days);

  const prices = sliced.map(d => d.close);
  const minP    = Math.min(...prices) * 0.998;
  const maxP    = Math.max(...prices) * 1.002;
  const first   = prices[0] || 0;
  const last    = prices[prices.length - 1] || 0;
  const change  = last - first;
  const changePct = first ? (change / first * 100) : 0;
  const isUp    = change >= 0;

  const chartData = sliced.map(d => ({
    date:   d.date?.slice(5),  // MM-DD
    close:  d.close,
    volume: d.volume,
    open:   d.open,
  }));

  if (isLoading) {
    return (
      <div className="glass rounded-2xl neon-border p-6">
        <div className="h-6 w-32 bg-slate-700/50 rounded shimmer mb-4" />
        <div className="h-64 bg-slate-800/30 rounded-xl shimmer" />
      </div>
    );
  }

  return (
    <div className="glass rounded-2xl neon-border p-6 glass-hover transition-all duration-300">
      {/* Header */}
      <div className="flex items-start justify-between mb-6">
        <div>
          <div className="flex items-center gap-2 mb-1">
            <h2 className="font-display text-2xl font-bold text-white">{symbol}</h2>
            <span className={`text-xs font-mono px-2 py-0.5 rounded-full border ${
              isUp
                ? 'text-green-400 bg-green-500/10 border-green-500/20'
                : 'text-red-400 bg-red-500/10 border-red-500/20'
            }`}>
              {isUp ? '▲' : '▼'} {Math.abs(changePct).toFixed(2)}%
            </span>
          </div>
          <div className="flex items-center gap-3">
            <span className="font-mono text-3xl font-semibold text-white">
              ${last.toFixed(2)}
            </span>
            <span className={`flex items-center gap-1 text-sm font-medium ${isUp ? 'text-green-400' : 'text-red-400'}`}>
              {isUp ? <TrendingUp size={14} /> : <TrendingDown size={14} />}
              {isUp ? '+' : ''}{change.toFixed(2)}
            </span>
          </div>
        </div>

        {/* Period selector */}
        <div className="flex gap-1 bg-navy-900/60 rounded-xl p-1 border border-slate-700/40">
          {PERIODS.map(p => (
            <button key={p} onClick={() => setPeriod(p)}
              className={`text-xs font-display font-medium px-3 py-1.5 rounded-lg transition-all duration-200 ${
                period === p
                  ? 'bg-electric-500 text-white shadow-lg shadow-electric-500/30'
                  : 'text-slate-400 hover:text-white'
              }`}>
              {p}
            </button>
          ))}
        </div>
      </div>

      {/* Chart */}
      <div className="h-64">
        {chartData.length > 0 ? (
          <ResponsiveContainer width="100%" height="100%">
            <AreaChart data={chartData} margin={{ top: 5, right: 5, left: 0, bottom: 5 }}>
              <defs>
                <linearGradient id="colorClose" x1="0" y1="0" x2="0" y2="1">
                  <stop offset="5%"  stopColor={isUp ? '#00ff88' : '#ef4444'} stopOpacity={0.3} />
                  <stop offset="95%" stopColor={isUp ? '#00ff88' : '#ef4444'} stopOpacity={0} />
                </linearGradient>
              </defs>
              <CartesianGrid strokeDasharray="3 3" stroke="rgba(14,165,233,0.07)" />
              <XAxis
                dataKey="date"
                tick={{ fill: '#475569', fontSize: 11, fontFamily: 'JetBrains Mono' }}
                tickLine={false}
                axisLine={false}
                interval={Math.floor(chartData.length / 5)}
              />
              <YAxis
                domain={[minP, maxP]}
                tick={{ fill: '#475569', fontSize: 11, fontFamily: 'JetBrains Mono' }}
                tickLine={false}
                axisLine={false}
                tickFormatter={v => `$${v.toFixed(0)}`}
                width={55}
              />
              <Tooltip content={<CustomTooltip />} />
              <ReferenceLine y={first} stroke="rgba(148,163,184,0.2)" strokeDasharray="4 4" />
              <Area
                type="monotone"
                dataKey="close"
                stroke={isUp ? '#00ff88' : '#ef4444'}
                strokeWidth={2.5}
                fill="url(#colorClose)"
                dot={false}
                activeDot={{ r: 5, fill: isUp ? '#00ff88' : '#ef4444', strokeWidth: 0 }}
              />
            </AreaChart>
          </ResponsiveContainer>
        ) : (
          <div className="h-full flex flex-col items-center justify-center text-slate-600">
            <TrendingUp size={40} className="mb-3 opacity-30" />
            <p className="text-sm font-body">Search a stock to view chart</p>
          </div>
        )}
      </div>

      {/* OHLC mini strip */}
      {sliced.length > 0 && (
        <div className="mt-4 pt-4 border-t border-slate-700/30 grid grid-cols-4 gap-3">
          {[
            { label: 'Open',  val: sliced[sliced.length-1]?.open },
            { label: 'High',  val: sliced[sliced.length-1]?.high },
            { label: 'Low',   val: sliced[sliced.length-1]?.low },
            { label: 'Close', val: sliced[sliced.length-1]?.close },
          ].map(({ label, val }) => (
            <div key={label} className="text-center">
              <p className="text-xs text-slate-500 font-mono mb-0.5">{label}</p>
              <p className="text-sm font-mono font-semibold text-slate-200">${val?.toFixed(2) || '—'}</p>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
