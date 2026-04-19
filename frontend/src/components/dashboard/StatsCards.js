import React from 'react';
import { TrendingUp, Activity, BarChart2, Zap } from 'lucide-react';

const cards = [
  {
    label:    'Portfolio Value',
    value:    '$124,530',
    change:   '+$2,340 today',
    positive: true,
    icon:     TrendingUp,
    gradient: 'from-electric-500 to-cyan-400',
  },
  {
    label:    'Total Predictions',
    value:    '142',
    change:   '89.4% accuracy',
    positive: true,
    icon:     Activity,
    gradient: 'from-purple-500 to-indigo-500',
  },
  {
    label:    'Stocks Tracked',
    value:    '27',
    change:   '5 new this week',
    positive: true,
    icon:     BarChart2,
    gradient: 'from-emerald-500 to-teal-500',
  },
  {
    label:    'AI Credits',
    value:    '98 / 100',
    change:   'Resets in 3 days',
    positive: null,
    icon:     Zap,
    gradient: 'from-amber-500 to-orange-500',
  },
];

export default function StatsCards() {
  return (
    <div className="grid grid-cols-2 lg:grid-cols-4 gap-4">
      {cards.map((card, i) => {
        const Icon = card.icon;
        return (
          <div
            key={i}
            className="glass rounded-2xl neon-border p-5 glass-hover animate-slide-up"
            style={{ animationDelay: `${i * 0.08}s`, opacity: 0, animationFillMode: 'forwards' }}
          >
            <div className="flex items-start justify-between mb-3">
              <div className={`w-9 h-9 rounded-xl bg-gradient-to-br ${card.gradient} flex items-center justify-center shadow-lg flex-shrink-0`}>
                <Icon size={17} className="text-white" />
              </div>
            </div>
            <p className="font-display text-2xl font-bold text-white mb-0.5">{card.value}</p>
            <p className="text-xs text-slate-500 font-body mb-2">{card.label}</p>
            <p className={`text-xs font-mono ${
              card.positive === true  ? 'text-green-400' :
              card.positive === false ? 'text-red-400'   : 'text-slate-400'
            }`}>
              {card.change}
            </p>
          </div>
        );
      })}
    </div>
  );
}
