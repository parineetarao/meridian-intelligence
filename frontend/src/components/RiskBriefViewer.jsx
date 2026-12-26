
import React, { useState } from 'react';

import { STABILITY_COLOR } from '../constants';

// Utility functions for color and formatting
const getRelationshipQualityInfo = (quality) => {
  switch (quality?.toUpperCase()) {
    case 'COOPERATIVE':
      return { text: 'COOPERATIVE', className: 'bg-[#22c55e]/10 text-[#22c55e] border-[#22c55e]/30' };
    case 'TENSE':
      return { text: 'TENSE', className: 'bg-[#f59e0b]/10 text-[#f59e0b] border-[#f59e0b]/30' };
    case 'HOSTILE':
      return { text: 'HOSTILE', className: 'bg-[#ef4444]/10 text-[#ef4444] border-[#ef4444]/30' };
    default:
      return { text: 'NO SCORE', className: 'bg-gray-500/10 text-gray-400 border-gray-500/30' };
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
  const relatedArticles = topArticles.related || [];
  const allArticles = [...negArticles, ...posArticles, ...relatedArticles];
  const staleAge = gdeltPayload?.stale_age_hours;

  const {
    country_a,
    country_b,
    stability_score,
    relationship_quality,
    model_score,
    background_context = [],
    context_reviewed,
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
  const escProb = escalation_probability_90d == null ? null : Math.round(escalation_probability_90d * 100);
  const genTime = generated_at ? new Date(generated_at).toLocaleString() : 'N/A';
  const showConflict = negArticles.length > 0;
  const showCooperative = posArticles.length > 0;
  const showBothSides = showConflict && showCooperative;
  const showRelated = relatedArticles.length > 0;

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
            <span className={`font-mono ${stability_score == null ? 'text-[16px]' : 'text-[42px]'} leading-none font-bold `} style={{ color: STABILITY_COLOR(stability_score) }}>
              {stability_score == null ? 'INSUFFICIENT DATA' : Math.round(stability_score)}
            </span>
            <span className={`mt-1.5 px-2.5 py-1 rounded-[6px] text-[10px] font-bold tracking-widest uppercase border ${qualityInfo.className}`}>
              {qualityInfo.text}
            </span>
            {model_score != null && (
              <span className="mt-1.5 text-[11px] font-mono text-[#94a3b8]">
                Model score: {Math.round(model_score)} · analyst adjustment applied
              </span>
            )}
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

          {/* ECONOMIC AND DIPLOMATIC ANALYSIS */}
          {revealedSections >= 2 && [
            ['Economic Leverage', brief.economic_leverage_analysis],
            ['Diplomatic Trajectory', brief.diplomatic_tone_trajectory],
          ].filter(([, text]) => text).map(([title, text]) => (
            <div key={title} className="section-fade-in w-full border border-[#2a2b30] bg-[#0f1118] rounded-[8px] p-5">
              <div className="tracking-[0.2em] uppercase text-[11px] text-[#8b91a0] font-mono font-bold mb-3">{title}</div>
              <div className="text-[#cbd5e1] text-sm leading-relaxed">{text}</div>
            </div>
          ))}

          {/* KEY SIGNAL SOURCES */}
          {revealedSections >= 3 && allArticles.length > 0 && (
            <div className="section-fade-in w-full" style={{ padding: '12px 8px', borderBottom: '1px solid rgba(255,255,255,0.06)' }}>
              <div className="flex items-center justify-between mb-3">
                <span className="text-[13px] tracking-widest uppercase font-mono text-[#94a3b8]">Key Signal Sources</span>
                <span className="text-[11px] font-mono text-[#94a3b8]/50">GDELT DOC 2.0 · {allArticles.length} articles{staleAge != null ? ` · STALE (${staleAge}h old)` : ''}</span>
              </div>
                <>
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
                {showRelated && (
                  <div style={{ borderLeft: '2px solid #64748b', paddingLeft: 10, marginTop: 8 }}>
                    <div className="text-[12px] font-mono text-[#94a3b8] tracking-widest uppercase mb-2">Related Coverage</div>
                    {relatedArticles.slice(0, 4).map((article) => (
                      <div key={article.url} style={{ marginBottom: 12 }}>
                        <div className="text-[13px] font-mono text-[#94a3b8]">
                          {article.source?.toUpperCase() || 'UNKNOWN'} · {formatDate(article.date)}
                        </div>
                        <a href={article.url} target="_blank" rel="noopener noreferrer" className="block text-[15px] font-mono text-[#e2e8f0]">
                          {article.title}
                        </a>
                      </div>
                    ))}
                  </div>
                )}
                </>
            </div>
          )}

          {/* FLASHPOINTS — THREAT MATRIX */}
          {revealedSections >= 3 && (
            <div className="section-fade-in w-full">
              <div className="flex items-center justify-between mb-4">
                <span className="tracking-[0.2em] uppercase text-[11px] font-mono font-bold text-[#8b91a0]">Threat Assessment</span>
                <span className="px-2.5 py-1 rounded-[6px] font-mono text-[10px] font-bold bg-[#ef4444]/20 text-[#ef4444] border border-[#ef4444]/30">{escProb == null ? 'ESCALATION UNAVAILABLE' : `${escProb}% ESCALATION`}</span>
              </div>
              <div className="flex flex-col gap-3">
                {top_flashpoints.length === 0 && (
                  <div className="text-[12px] font-mono text-[#64748b] italic">No flashpoint is supported by the available data.</div>
                )}
                {top_flashpoints.map((fp, idx) => {
                  const riskInfo = getEscalationRiskInfo(fp.escalation_risk);
                  const expanded = expandedFlashpoint === idx;
                  return (
                    <div key={idx} className="bg-[#0f1118] border border-[#2a2b30] rounded-[8px] overflow-hidden flex flex-col">
                        <div className={`h-[3px] w-full ${riskInfo.text === 'CRITICAL' ? 'bg-[#ef4444]' : riskInfo.text === 'HIGH' ? 'bg-[#f97316]' : riskInfo.text === 'MEDIUM' ? 'bg-[#f59e0b]' : 'bg-[#3b82f6]'}`}></div>
                        <div className="flex items-start p-4">
                          <span className={`min-w-[65px] px-2 py-1 mr-4 text-[9px] font-bold tracking-widest uppercase text-center rounded-[4px] border ${riskInfo.className}`}>{riskInfo.text}</span>
                          <div className="flex-1">
                              <div className="font-bold text-[#e2e8f0] text-[13px] mb-1.5">{fp.title}</div>
                              <div className="text-[#94a3b8] text-sm leading-relaxed" style={{display: '-webkit-box', WebkitLineClamp: expanded ? 'unset' : 2, WebkitBoxOrient: 'vertical', overflow: 'hidden'}}>{fp.description}</div>
                              {fp.description && fp.description.length > 120 && (
                                  <button className="mt-2 text-[#3b82f6] text-[10px] font-mono uppercase tracking-widest" onClick={() => setExpandedFlashpoint(expanded ? null : idx)}>{expanded ? 'Collapse' : 'Expand Details'}</button>
                              )}
                              <div className="mt-2 text-[10px] font-mono uppercase tracking-widest text-[#64748b]">Confidence: {fp.confidence} · {fp.evidence_type === 'context' ? 'Context-based' : 'GDELT headline'}</div>
                              {fp.key_indicators?.length > 0 && (
                                <ul className="mt-1 text-[11px] font-mono text-[#94a3b8] list-disc pl-4">
                                  {fp.key_indicators.map((item, i) => <li key={i}>{item}</li>)}
                                </ul>
                              )}
                              {fp.sources?.length > 0 && (
                                <div className="mt-1 flex gap-3 text-[10px] font-mono">
                                  {fp.sources.map((url, i) => (
                                    <a key={url} href={url} target="_blank" rel="noopener noreferrer" className="text-[#3b82f6]">Source {i + 1}</a>
                                  ))}
                                </div>
                              )}
                          </div>
                        </div>
                    </div>
                  );
                })}
              </div>
            </div>
          )}

          {/* BACKGROUND: hand-written, kept apart from the live signals */}
          {revealedSections >= 3 && background_context.length > 0 && (
            <div className="section-fade-in w-full border border-[#2a2b30] rounded-[8px] p-5">
              <div className="flex items-center justify-between mb-3">
                <span className="tracking-[0.2em] uppercase text-[11px] text-[#8b91a0] font-mono font-bold">Background context</span>
                <span className="text-[10px] font-mono text-[#64748b]">Last reviewed: {context_reviewed || 'not yet reviewed'}</span>
              </div>
              <ul className="flex flex-col gap-1 list-disc pl-4">
                {background_context.map((line) => <li key={line} className="text-[#94a3b8] text-sm leading-relaxed">{line}</li>)}
              </ul>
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
                    {escalation_signals.length === 0 && <li className="text-[#64748b] text-[10px] italic">No pair-specific signals available.</li>}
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
                    {de_escalation_signals.length === 0 && <li className="text-[#64748b] text-[10px] italic">No pair-specific signals available.</li>}
                  </ul>
                </div>
              </div>
              {/* ESCALATION PROBABILITY */}
              <div className="w-full flex flex-col items-center mt-2" style={{ borderTop: '1px solid rgba(255,255,255,0.06)', paddingTop: '16px' }}>
                <span className="text-[10px] tracking-widest uppercase font-mono text-[#94a3b8] mb-4">90-Day Escalation Risk (rule-based)</span>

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
                      strokeDashoffset={2 * Math.PI * 30 - ((escProb ?? 0) / 100) * (2 * Math.PI * 30)}
                      strokeLinecap="round"
                    />
                  </svg>
                  <span
                    className="absolute font-mono font-bold text-[28px]"
                    style={{ color: escProb > 60 ? '#ef4444' : escProb > 30 ? '#f59e0b' : '#00d4aa' }}
                  >
                    {escProb == null ? 'N/A' : `${escProb}%`}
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
