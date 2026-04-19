import React from 'react';
import {
  Brain, TrendingUp, TrendingDown, Minus,
  AlertTriangle, BarChart2, Activity, Target, Cpu
} from 'lucide-react';

const Meter = ({ label, value, color }) => (
  <div>
    <div className="flex justify-between items-center mb-1">
      <span className="text-xs text-slate-400 font-body">{label}</span>
      <span className="text-xs font-mono font-semibold text-white">{value.toFixed(1)}%</span>
    </div>
    <div className="h-1.5 bg-slate-800 rounded-full overflow-hidden">
      <div
        className={`h-full rounded-full transition-all duration-1000 ${color}`}
        style={{ width: `${value}%` }}
      />
    </div>
  </div>
);

const Indicator = ({ label, value, unit = '', positive = true }) => (
  <div className="glass rounded-xl p-3 border border-slate-700/30">
    <p className="text-xs text-slate-500 font-mono mb-1">{label}</p>
    <p className={`text-sm font-mono font-bold ${positive ? 'text-white' : 'text-slate-300'}`}>
      {value}{unit}
    </p>
  </div>
);

export default function PredictionPanel({ prediction, isLoading, onPredict, symbol }) {
  const directionConfig = {
    UP:   { icon: TrendingUp,   color: 'text-green-400',  bg: 'bg-green-500/10',  border: 'border-green-500/30',  label: 'BULLISH',  glow: 'shadow-green-500/20'  },
    DOWN: { icon: TrendingDown, color: 'text-red-400',    bg: 'bg-red-500/10',    border: 'border-red-500/30',    label: 'BEARISH',  glow: 'shadow-red-500/20'    },
    HOLD: { icon: Minus,        color: 'text-yellow-400', bg: 'bg-yellow-500/10', border: 'border-yellow-500/30', label: 'NEUTRAL',  glow: 'shadow-yellow-500/20' },
  };
  const cfg = directionConfig[prediction?.direction] || directionConfig['HOLD'];
  const Icon = cfg.icon;

  return (
    <div className="glass rounded-2xl neon-border p-6 glass-hover transition-all duration-300">
      <div className="flex items-center gap-2 mb-5">
        <div className="w-8 h-8 rounded-lg bg-gradient-to-br from-purple-500 to-indigo-600 flex items-center justify-center">
          <Brain size={16} className="text-white" />
        </div>
        <h3 className="font-display font-bold text-white text-lg">AI Prediction</h3>
        <span className="ml-auto text-xs font-mono text-slate-500">StockAI v3.2</span>
      </div>

      {/* Predict Button */}
      <button
        onClick={onPredict}
        disabled={isLoading || !symbol}
        className={`
          w-full relative overflow-hidden rounded-xl py-4 mb-6
          font-display font-bold text-base
          flex items-center justify-center gap-3
          transition-all duration-300
          ${isLoading
            ? 'bg-indigo-600/60 cursor-not-allowed text-white/60'
            : !symbol
            ? 'bg-slate-700/40 cursor-not-allowed text-slate-500'
            : 'bg-gradient-to-r from-purple-600 via-indigo-600 to-electric-500 text-white hover:scale-[1.02] hover:shadow-2xl hover:shadow-indigo-500/30 active:scale-[0.98]'
          }
        `}
      >
        {/* Animated background sweep */}
        {!isLoading && symbol && (
          <span className="absolute inset-0 bg-gradient-to-r from-transparent via-white/10 to-transparent -translate-x-full hover:translate-x-full transition-transform duration-700" />
        )}

        {isLoading ? (
          <>
            <div className="w-5 h-5 border-2 border-white/20 border-t-white rounded-full animate-spin" />
            <span>Analyzing Market Data…</span>
            <div className="flex gap-0.5 ml-1">
              {[0,1,2].map(i => (
                <div key={i} className="w-1 h-4 bg-white/30 rounded-full animate-bounce"
                     style={{ animationDelay: `${i * 0.15}s` }} />
              ))}
            </div>
          </>
        ) : (
          <>
            <Cpu size={18} />
            <span>{symbol ? `Predict ${symbol} Trend` : 'Select a Stock First'}</span>
          </>
        )}
      </button>

      {/* Results */}
      {prediction && !isLoading && (
        <div className="space-y-5 animate-slide-up">
          {/* Direction Card */}
          <div className={`rounded-xl p-4 ${cfg.bg} border ${cfg.border} shadow-lg ${cfg.glow}`}>
            <div className="flex items-center justify-between mb-3">
              <div className="flex items-center gap-2">
                <Icon size={20} className={cfg.color} />
                <span className={`font-display font-bold text-lg ${cfg.color}`}>{cfg.label}</span>
              </div>
              <span className={`font-mono text-sm font-bold px-2.5 py-1 rounded-lg ${cfg.bg} ${cfg.color} border ${cfg.border}`}>
                {prediction.signal}
              </span>
            </div>

            {/* Confidence Meters */}
            <div className="space-y-2.5">
              <Meter
                label="AI Confidence"
                value={prediction.confidence}
                color={prediction.confidence > 80 ? 'bg-green-500' : prediction.confidence > 65 ? 'bg-yellow-500' : 'bg-red-500'}
              />
              <Meter label="Market Strength" value={Math.random() * 30 + 55} color="bg-electric-500" />
              <Meter label="Signal Clarity"  value={Math.random() * 25 + 60} color="bg-purple-500" />
            </div>
          </div>

          {/* Price Targets */}
          <div className="grid grid-cols-2 gap-3">
            <div className="glass rounded-xl p-4 border border-slate-700/30 text-center">
              <div className="flex items-center justify-center gap-1 mb-1">
                <Target size={12} className="text-electric-400" />
                <p className="text-xs text-slate-400 font-mono">7-Day Target</p>
              </div>
              <p className="font-mono font-bold text-xl text-white">${prediction.target_7d}</p>
              <p className={`text-xs font-mono mt-0.5 ${prediction.price_change_pct >= 0 ? 'text-green-400' : 'text-red-400'}`}>
                {prediction.price_change_pct >= 0 ? '+' : ''}{prediction.price_change_pct}%
              </p>
            </div>
            <div className="glass rounded-xl p-4 border border-slate-700/30 text-center">
              <div className="flex items-center justify-center gap-1 mb-1">
                <Activity size={12} className="text-purple-400" />
                <p className="text-xs text-slate-400 font-mono">30-Day Target</p>
              </div>
              <p className="font-mono font-bold text-xl text-white">${prediction.target_30d}</p>
              <p className="text-xs font-mono mt-0.5 text-slate-400">Long-term</p>
            </div>
          </div>

          {/* Technical Indicators */}
          <div>
            <p className="text-xs text-slate-500 font-display font-medium mb-2 flex items-center gap-1.5">
              <BarChart2 size={12} />
              TECHNICAL INDICATORS
            </p>
            <div className="grid grid-cols-2 gap-2">
              <Indicator label="RSI"    value={`${prediction.indicators?.rsi}`} />
              <Indicator label="MACD"   value={prediction.indicators?.macd > 0 ? `+${prediction.indicators?.macd}` : prediction.indicators?.macd} />
              <Indicator label="MA-50"  value={`$${prediction.indicators?.ma_50}`} />
              <Indicator label="MA-200" value={`$${prediction.indicators?.ma_200}`} />
            </div>
          </div>

          {/* Risk */}
          <div className={`flex items-center gap-2 text-xs px-3 py-2 rounded-lg border ${
            prediction.risk_level === 'HIGH'
              ? 'bg-red-500/10 border-red-500/20 text-red-400'
              : prediction.risk_level === 'MEDIUM'
              ? 'bg-yellow-500/10 border-yellow-500/20 text-yellow-400'
              : 'bg-green-500/10 border-green-500/20 text-green-400'
          }`}>
            <AlertTriangle size={12} />
            <span className="font-mono font-medium">Risk Level: {prediction.risk_level}</span>
            <span className="ml-auto text-slate-500">{prediction.sector}</span>
          </div>
        </div>
      )}

      {!prediction && !isLoading && (
        <div className="text-center py-8 text-slate-600">
          <Brain size={40} className="mx-auto mb-3 opacity-30" />
          <p className="text-sm font-body">Run a prediction to see AI analysis</p>
        </div>
      )}
    </div>
  );
}
