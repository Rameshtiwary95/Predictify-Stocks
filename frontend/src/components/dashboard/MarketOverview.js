import React, { useEffect, useState } from 'react';
import { TrendingUp, TrendingDown } from 'lucide-react';

const ML_API = 'http://localhost:5001/api';

const FALLBACK = [
  { symbol: 'AAPL',  price: 178.50, change_pct:  1.23, trending: false },
  { symbol: 'NVDA',  price: 875.20, change_pct:  3.41, trending: true  },
  { symbol: 'TSLA',  price: 245.70, change_pct: -2.10, trending: true  },
  { symbol: 'MSFT',  price: 415.30, change_pct:  0.87, trending: false },
  { symbol: 'GOOGL', price: 141.20, change_pct:  1.65, trending: false },
  { symbol: 'META',  price: 503.10, change_pct:  2.88, trending: true  },
  { symbol: 'AMZN',  price: 185.40, change_pct:  0.44, trending: false },
  { symbol: 'AMD',   price: 168.30, change_pct: -1.30, trending: false },
];

export default function MarketOverview({ onSelectSymbol }) {
  const [market,  setMarket]  = useState(FALLBACK);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const fetchMarket = async () => {
      try {
        const res  = await fetch(`${ML_API}/market-overview`);
        const data = await res.json();
        if (data.success) setMarket(data.market);
      } catch {
        // use fallback
      } finally {
        setLoading(false);
      }
    };
    fetchMarket();
    const iv = setInterval(fetchMarket, 30000);
    return () => clearInterval(iv);
  }, []);

  return (
    <div className="glass rounded-2xl neon-border p-5">
      <div className="flex items-center justify-between mb-4">
        <h3 className="font-display font-bold text-white text-sm tracking-wide">MARKET OVERVIEW</h3>
        <span className="flex items-center gap-1.5 text-xs text-green-400 font-mono">
          <span className="w-2 h-2 rounded-full bg-green-400 animate-pulse-slow" />
          LIVE
        </span>
      </div>

      <div className="grid grid-cols-2 sm:grid-cols-4 gap-2">
        {market.map((s, i) => {
          const isUp = s.change_pct >= 0;
          return (
            <button
              key={s.symbol}
              onClick={() => onSelectSymbol && onSelectSymbol(s.symbol)}
              className={`
                relative glass-hover rounded-xl p-3 text-left border transition-all duration-200 cursor-pointer group
                ${s.trending
                  ? 'border-electric-500/30 bg-electric-500/5'
                  : 'border-slate-700/30'
                }
              `}
              style={{ animationDelay: `${i * 0.05}s` }}
            >
              {s.trending && (
                <span className="absolute top-1.5 right-1.5 text-[9px] font-mono bg-electric-500/20 text-electric-400 px-1 rounded">HOT</span>
              )}
              <p className="font-display font-bold text-white text-sm mb-1 group-hover:text-electric-400 transition-colors">{s.symbol}</p>
              <p className="font-mono text-xs text-slate-300">${Number(s.price).toFixed(2)}</p>
              <div className={`flex items-center gap-1 mt-1 ${isUp ? 'text-green-400' : 'text-red-400'}`}>
                {isUp ? <TrendingUp size={10} /> : <TrendingDown size={10} />}
                <span className="text-xs font-mono font-medium">
                  {isUp ? '+' : ''}{Number(s.change_pct).toFixed(2)}%
                </span>
              </div>
            </button>
          );
        })}
      </div>
    </div>
  );
}
