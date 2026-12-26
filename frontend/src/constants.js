// Design system — use these values everywhere, never hardcode colors

export const COLORS = {
  background:  '#050510',
  teal:        '#00d4aa',
  amber:       '#f59e0b',
  danger:      '#ef4444',
  textPrimary: '#e2e8f0',
  textMuted:   '#94a3b8',
  panel:       'rgba(10, 15, 40, 0.85)',
  border:      'rgba(255, 255, 255, 0.1)',
}

// Same bands as the backend classification: 65+ cooperative, 42-64 tense, below 42 hostile
export const STABILITY_COLOR = (score, palette = [COLORS.teal, COLORS.amber, COLORS.danger]) => {
  if (score == null) return COLORS.textMuted
  if (score >= 65) return palette[0]
  if (score >= 42) return palette[1]
  return palette[2]
}

export const WS_URL = import.meta.env.VITE_WS_URL 
  || "ws://localhost:8000/ws/analyze";

export const AGENT_NAMES = [
  'gdelt_monitor',
  'un_voting',
  'trade_analyser',
  'sentiment_analyser',
]