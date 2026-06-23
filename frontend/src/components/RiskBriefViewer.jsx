
import React, { useState } from 'react';

// Utility functions for color and formatting
const getStabilityScoreColor = (score) => {
  if (score >= 75) return 'text-[#22c55e]'; // Clear/Green
  if (score >= 40) return 'text-[#f59e0b]'; // Severe/Yellow-Orange
  return 'text-[#ef4444]'; // Catastrophic/Red
};
const getRelationshipQualityInfo = (quality) => {
  switch (quality?.toUpperCase()) {
    case 'COOPERATIVE':
      return { text: 'COOPERATIVE', className: 'bg-[#22c55e]/10 text-[#22c55e] border-[#22c55e]/30' };
    case 'TENSE':
      return { text: 'TENSE', className: 'bg-[#f59e0b]/10 text-[#f59e0b] border-[#f59e0b]/30' };
    case 'HOSTILE':
      return { text: 'HOSTILE', className: 'bg-[#ef4444]/10 text-[#ef4444] border-[#ef4444]/30' };
    default:
      return { text: 'NEUTRAL', className: 'bg-gray-500/10 text-gray-400 border-gray-500/30' };
  }
};
const getEscalationRiskInfo = (risk) => {
  switch (risk?.toUpperCase()) {
    case 'CRITICAL':
      return { text: 'CRITICAL', className: 'bg-[#ef4444] text-white' };
    case 'HIGH':
      return { text: 'HIGH', className: 'bg-[#f97316]/20 text-[#f97316]' };
    case 'MEDIUM':
      return { text: 'MEDIUM', className: 'bg-[#f59e0b]/20 text-[#f59e0b]' };
    case 'LOW':
      return { text: 'LOW', className: 'bg-[#3b82f6]/20 text-[#a5b4fc]' };
    default:
      return { text: 'N/A', className: 'bg-[#2a2b30] text-[#64748b]' };
  }
};
const getTrendArrow = (trend) => {
  if (trend > 0) return <span className="text-[#22c55e] ml-1">▲</span>;
  if (trend < 0) return <span className="text-[#ef4444] ml-1">▼</span>;
  return <span className="text-[#64748b] ml-1">→</span>;
};

const formatDate = (dateStr) => {
  if (!dateStr || dateStr.length < 8) return '';
  return `${dateStr.slice(0, 4)}-${dateStr.slice(4, 6)}-${dateStr.slice(6, 8)}`;
};

// Main component
const RiskBriefViewer = ({ brief, agentStatuses, revealedSections = 5 }) => {
  const [expandedFlashpoint, setExpandedFlashpoint] = useState(null);
  if (!brief) return null;

  // Extract agent payloads for data grid
  const gdeltPayload = agentStatuses?.gdelt_monitor?.payload || {};
  const topArticles = gdeltPayload?.top_articles || {};
  const negArticles = topArticles.most_negative || [];
  const posArticles = topArticles.most_positive || [];
  const allArticles = [...negArticles, ...posArticles];

  const unPayload = agentStatuses?.un_voting?.payload || {};
  const tradePayload = agentStatuses?.trade_analyser?.payload || {
    trade_volume_usd: brief?.trade_volume_usd,
    leverage_holder: brief?.leverage_holder,
  };
  const sentimentPayload = agentStatuses?.sentiment_analyser?.payload || {
    overall_sentiment: brief?.overall_sentiment,
    sentiment_by_domain: {},
  };

  const gdelt = gdeltPayload;
  const unVoting = unPayload;
  const trade = tradePayload;
  const sentiment = sentimentPayload;

  const event_intensity_score = gdelt.event_intensity_score ?? brief.gdelt_summary?.event_intensity_score ?? 0;
  const trend_direction = gdelt.trend_direction ?? brief.gdelt_summary?.trend_direction ?? 'stable';
  const alignment_score = unVoting.alignment_score ?? brief.un_voting_summary?.alignment_score ?? 0;
  const alignment_trend = unVoting.alignment_trend ?? brief.un_voting_summary?.alignment_trend ?? 0;
  const trade_volume_usd = trade.trade_volume_usd ?? brief.trade_summary?.trade_volume_usd ?? 0;
  const leverage_holder = trade.leverage_holder ?? brief.trade_summary?.leverage_holder ?? '';
  const overall_sentiment = sentiment.overall_sentiment ?? brief.sentiment_summary?.overall_sentiment ?? 0;
  const sentiment_by_domain = sentiment.sentiment_by_domain ?? brief.sentiment_summary?.sentiment_by_domain ?? {};

  let dominantDomain = '';
  let maxSent = 0;
  for (const [domain, value] of Object.entries(sentiment_by_domain || {})) {
    if (Math.abs(value) > Math.abs(maxSent)) {
      maxSent = value;
      dominantDomain = domain;
    }
  }

  const formatUSD = (n) => {
    if (!n) return '$0bn';
    return `$${(n / 1e9).toFixed(1)}bn`;
  };
  const formatSentiment = (n) => (n >= 0 ? `+${n.toFixed(2)}` : n.toFixed(2));

  const {
    country_a,
    country_b,
    stability_score,
    relationship_quality,
    executive_summary,
    top_flashpoints = [],
    escalation_signals = [],
    de_escalation_signals = [],
    escalation_probability_90d,
    data_availability = {},
    data_freshness = {},
    generated_at,
  } = brief;

  

  const qualityInfo = getRelationshipQualityInfo(relationship_quality);
  const escProb = Math.round((escalation_probability_90d || 0) * 100);
  const genTime = generated_at ? new Date(generated_at).toLocaleString() : 'N/A';
  const showConflict = negArticles.length > 0;
  const showCooperative = posArticles.length > 0;
  const showBothSides = showConflict && showCooperative;

  return (
    <div className="w-full h-full flex flex-col font-['Space_Grotesk'] text-[#e2e8f0] bg-transparent pl-4">
      {/* HEADER BAR */}
      {revealedSections >= 1 && (
        <div className="section-fade-in w-full flex items-center justify-between px-6 py-4 bg-[#0a0c10] border-b border-[#2a2b30]">
          <div className="flex flex-col gap-1.5">
            <span className="tracking-[0.2em] uppercase text-[11px] text-[#64748b] font-bold font-mono">Unclassified // Briefing Document</span>
            <span className="tracking-wider uppercase text-2xl font-bold text-white">{country_a} — {country_b}</span>
            <span className="text-[10px] text-[#64748b] font-mono capitalize">Generated {genTime}</span>
          </div>
          <div className="flex flex-col items-end">
            <span className={`font-mono text-[42px] leading-none font-bold ${getStabilityScoreColor(stability_score)}`}>
              {Math.round(stability_score)}
            </span>
            <span className={`mt-1.5 px-2.5 py-1 rounded-[6px] text-[10px] font-bold tracking-widest uppercase border ${qualityInfo.className}`}>
              {qualityInfo.text}
            </span>
          </div>
        </div>
      )}

      <div className="flex flex-col w-full p-4 gap-6">

        {/* NARRATIVE INTELLIGENCE */}
        <div className="w-full flex flex-col gap-4">
          {/* EXECUTIVE SUMMARY */}
          {revealedSections >= 2 && (
            <div className="section-fade-in w-full">
              <div className="border border-[#2a2b30] bg-[#0f1118] rounded-[8px] p-5">
                  <div className="tracking-[0.2em] uppercase text-[11px] text-[#8b91a0] font-mono font-bold mb-3">Executive Summary</div>
                  <div className="text-[#cbd5e1] text-base leading-relaxed">{executive_summary}</div>
              </div>
            </div>
          )}

          {/* KEY SIGNAL SOURCES */}
          {revealedSections >= 3 && (
            <div className="section-fade-in w-full" style={{ padding: '12px 8px', borderBottom: '1px solid rgba(255,255,255,0.06)' }}>
              <div className="flex items-center justify-between mb-3">
                <span className="text-[13px] tracking-widest uppercase font-mono text-[#94a3b8]">Key Signal Sources</span>
                <span className="text-[11px] font-mono text-[#94a3b8]/50">GDELT DOC 2.0 · {allArticles.length} articles</span>
              </div>
              {allArticles.length > 0 ? (
                <div className={`grid ${showBothSides ? 'grid-cols-2' : 'grid-cols-1'} gap-4`} style={{width: '100%'}}>
                  {showConflict && (
                    <div style={{ borderLeft: '2px solid #ef4444', paddingLeft: 10 }}>
                      <div className="text-[12px] font-mono text-[#ef4444] tracking-widest uppercase mb-2">Conflict Signals</div>
                      {negArticles.slice(0, 4).map((article, idx) => (
                        <div key={idx} style={{ marginBottom: 12 }}>
                          <div style={{ display: 'flex', alignItems: 'center', gap: 7, marginBottom: 3 }}>
                            <span
                              style={{
                                width: 10,
                                height: 10,
                                borderRadius: '50%',
                                background: article.tone < -3 ? '#ef4444' : '#f59e0b',
                                flexShrink: 0,
                              }}
                            />
                            <span style={{ fontSize: 13, fontFamily: 'monospace', color: '#94a3b8', letterSpacing: '0.08em' }}>
                              {article.source?.toUpperCase() || 'UNKNOWN'} · {formatDate(article.date)}
                            </span>
                          </div>
                          {article.url ? (
                            <a
                              href={article.url}
                              target="_blank"
                              rel="noopener noreferrer"
                              style={{
                                fontSize: 15,
                                fontFamily: 'monospace',
                                color: '#e2e8f0',
                                lineHeight: 1.6,
                                display: 'block',
                                textDecoration: 'none',
                                cursor: 'pointer',
                              }}
                              onMouseEnter={(e) => {
                                e.target.style.color = '#ef4444';
                              }}
                              onMouseLeave={(e) => {
                                e.target.style.color = '#e2e8f0';
                              }}
                            >
                              {article.title}
                            </a>
                          ) : (
                            <p style={{ fontSize: 15, fontFamily: 'monospace', color: '#e2e8f0', lineHeight: 1.6, margin: 0 }}>
                              {article.title}
                            </p>
                          )}
                        </div>
                      ))}
                    </div>
                  )}
                  {showCooperative && (
                    <div style={{ borderLeft: '2px solid #00d4aa', paddingLeft: 10 }}>
                      <div className="text-[12px] font-mono text-[#00d4aa] tracking-widest uppercase mb-2">Cooperative Signals</div>
                      {posArticles.slice(0, 4).map((article, idx) => (
                        <div key={idx} style={{ marginBottom: 12 }}>
                          <div style={{ display: 'flex', alignItems: 'center', gap: 7, marginBottom: 3 }}>
                            <span
                              style={{
                                width: 10,
                                height: 10,
                                borderRadius: '50%',
                                background: article.tone > 2 ? '#00d4aa' : '#f59e0b',
                                flexShrink: 0,
                              }}
                            />
                            <span style={{ fontSize: 13, fontFamily: 'monospace', color: '#94a3b8', letterSpacing: '0.08em' }}>
                              {article.source?.toUpperCase() || 'UNKNOWN'} · {formatDate(article.date)}
                            </span>
                          </div>
                          {article.url ? (
                            <a
                              href={article.url}
                              target="_blank"
                              rel="noopener noreferrer"
                              style={{
                                fontSize: 15,
                                fontFamily: 'monospace',
                                color: '#e2e8f0',
                                lineHeight: 1.6,
                                display: 'block',
                                textDecoration: 'none',
                                cursor: 'pointer',
                              }}
                              onMouseEnter={(e) => {
                                e.target.style.color = '#00d4aa';
                              }}
                              onMouseLeave={(e) => {
                                e.target.style.color = '#e2e8f0';
                              }}
                            >
                              {article.title}
                            </a>
                          ) : (
                            <p style={{ fontSize: 15, fontFamily: 'monospace', color: '#e2e8f0', lineHeight: 1.6, margin: 0 }}>
                              {article.title}
                            </p>
                          )}
                        </div>
                      ))}
                    </div>
                  )}
                </div>
              ) : (
                <div className="text-[12px] font-mono text-[#64748b] italic py-2">
                  No significant articles found for this period.
                </div>
              )}
            </div>
          )}

          {/* FLASHPOINTS — THREAT MATRIX */}
          {revealedSections >= 3 && (
            <div className="section-fade-in w-full">
              <div className="flex items-center justify-between mb-4">
                <span className="tracking-[0.2em] uppercase text-[11px] font-mono font-bold text-[#8b91a0]">Threat Assessment</span>
                <span className="px-2.5 py-1 rounded-[6px] font-mono text-[10px] font-bold bg-[#ef4444]/20 text-[#ef4444] border border-[#ef4444]/30">{escProb}% ESCALATION</span>
              </div>
              <div className="flex flex-col gap-3">
                {top_flashpoints.map((fp, idx) => {
                  const riskInfo = getEscalationRiskInfo(fp.escalation_risk);
                  const expanded = expandedFlashpoint === idx;
                  return (
                    <div key={idx} className="bg-[#0f1118] border border-[#2a2b30] rounded-[8px] overflow-hidden flex flex-col">
                        <div className={`h-[3px] w-full ${fp.escalation_risk === 'CRITICAL' ? 'bg-[#ef4444]' : fp.escalation_risk === 'HIGH' ? 'bg-[#f97316]' : fp.escalation_risk === 'MEDIUM' ? 'bg-[#f59e0b]' : 'bg-[#3b82f6]'}`}></div>
                        <div className="flex items-start p-4">
                          <span className={`min-w-[65px] px-2 py-1 mr-4 text-[9px] font-bold tracking-widest uppercase text-center rounded-[4px] border ${riskInfo.className}`}>{riskInfo.text}</span>
                          <div className="flex-1">
                              <div className="font-bold text-[#e2e8f0] text-[13px] mb-1.5">{fp.title}</div>
                              <div className="text-[#94a3b8] text-sm leading-relaxed" style={{display: '-webkit-box', WebkitLineClamp: expanded ? 'unset' : 2, WebkitBoxOrient: 'vertical', overflow: 'hidden'}}>{fp.description}</div>
                              {fp.description && fp.description.length > 120 && (
                                  <button className="mt-2 text-[#3b82f6] text-[10px] font-mono uppercase tracking-widest" onClick={() => setExpandedFlashpoint(expanded ? null : idx)}>{expanded ? 'Collapse' : 'Expand Details'}</button>
                              )}
                          </div>
                        </div>
                    </div>
                  );
                })}
              </div>
            </div>
          )}

          {/* TRADING/STABILISATION SIGNALS */}
          {revealedSections >= 4 && (
            <div className="section-fade-in">
              <div className="w-full flex gap-4">
                <div className="flex-1 bg-[#2a0e0e]/50 border border-[#7f1d1d]/50 rounded-[8px] p-4">
                  <div className="tracking-[0.2em] uppercase text-[11px] text-[#ef4444] font-mono font-bold mb-3 flex items-center">
                    <span className="w-1.5 h-1.5 rounded-full bg-[#ef4444] mr-2"></span>
                    Escalation Triggers
                  </div>
                  <ul className="flex flex-col gap-2">
                    {escalation_signals.map((sig, i) => (
                      <li key={i} className="text-[#cbd5e1] text-sm leading-relaxed pl-3 relative before:content-[''] before:absolute before:left-0 before:top-2 before:w-1 before:h-1 before:bg-[#ef4444] before:rounded-full">{sig}</li>
                    ))}
                    {escalation_signals.length === 0 && <li className="text-[#64748b] text-[10px] italic">No active triggers detected.</li>}
                  </ul>
                </div>
                <div className="flex-1 bg-[#061f14]/50 border border-[#14532d]/50 rounded-[8px] p-4">
                  <div className="tracking-[0.2em] uppercase text-[11px] text-[#22c55e] font-mono font-bold mb-3 flex items-center">
                    <span className="w-1.5 h-1.5 rounded-full bg-[#22c55e] mr-2"></span>
                    Stabilisation Signals
                  </div>
                  <ul className="flex flex-col gap-2">
                    {de_escalation_signals.map((sig, i) => (
                      <li key={i} className="text-[#cbd5e1] text-sm leading-relaxed pl-3 relative before:content-[''] before:absolute before:left-0 before:top-2 before:w-1 before:h-1 before:bg-[#22c55e] before:rounded-full">{sig}</li>
                    ))}
                    {de_escalation_signals.length === 0 && <li className="text-[#64748b] text-[10px] italic">No active signals detected.</li>}
                  </ul>
                </div>
              </div>
              {/* ESCALATION PROBABILITY */}
              <div className="w-full flex flex-col items-center mt-2" style={{ borderTop: '1px solid rgba(255,255,255,0.06)', paddingTop: '16px' }}>
                <span className="text-[10px] tracking-widest uppercase font-mono text-[#94a3b8] mb-4">90-Day Escalation Risk</span>

                <div className="relative flex items-center justify-center mb-4">
                  <svg width="80" height="80" viewBox="0 0 80 80" className="-rotate-90">
                    <circle
                      cx="40"
                      cy="40"
                      r={30}
                      fill="transparent"
                      stroke="rgba(255,255,255,0.08)"
                      strokeWidth="4"
                    />
                    <circle
                      cx="40"
                      cy="40"
                      r={30}
                      fill="transparent"
                      stroke={escProb > 60 ? '#ef4444' : escProb > 30 ? '#f59e0b' : '#00d4aa'}
                      strokeWidth="4"
                      strokeDasharray={2 * Math.PI * 30}
                      strokeDashoffset={2 * Math.PI * 30 - (escProb / 100) * (2 * Math.PI * 30)}
                      strokeLinecap="round"
                    />
                  </svg>
                  <span
                    className="absolute font-mono font-bold text-[28px]"
                    style={{ color: escProb > 60 ? '#ef4444' : escProb > 30 ? '#f59e0b' : '#00d4aa' }}
                  >
                    {escProb}%
                  </span>
                </div>

                <div className="w-full flex flex-col gap-1 max-w-[80%] mx-auto">
                  {escalation_signals.slice(0, 3).map((sig, i) => (
                    <div key={i} className="text-[10px] font-mono text-[#64748b] truncate w-full flex items-center gap-2">
                      <span className="text-[#8b91a0] opacity-50">{i + 1}.</span> {sig}
                    </div>
                  ))}
                </div>
              </div>
            </div>
          )}

        </div>
      </div>

      {/* FOOTER BAR */}
      {revealedSections >= 5 && (
        <div className="section-fade-in w-full flex items-center justify-between px-6 py-4 bg-[#0a0c10] border-t border-[#2a2b30] mt-auto">
          <div className="flex items-center gap-4">
            {Object.entries(data_availability).map(([agent, available]) => (
              <div key={agent} className="flex items-center gap-1.5 opacity-80 hover:opacity-100">
                <span className={`w-1.5 h-1.5 rounded-full ${available ? 'bg-[#22c55e]' : 'bg-[#ef4444]'}`}></span>
                <span className={`text-[9px] font-mono font-bold tracking-wider ${available ? 'text-[#e2e8f0]' : 'text-[#ef4444] line-through'}`}>{agent.toUpperCase()}</span>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
};

export default RiskBriefViewer;
