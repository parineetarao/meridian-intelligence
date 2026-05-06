import React, { useState } from 'react';
import PropTypes from 'prop-types';

const getDomainValue = (domains, domainName) => {
  if (!domains || typeof domains !== 'object') return 0;
  const normalizedTarget = domainName.toLowerCase();
  const entry = Object.entries(domains).find(([key]) => key.toLowerCase() === normalizedTarget);
  const value = entry ? Number(entry[1]) : 0;
  return Number.isFinite(value) ? value : 0;
};

const getAgentStatus = (agentStatuses, name) => agentStatuses?.[name]?.status || 'idle';

const isAgentLoading = (status) => status !== 'complete' && status !== 'error';

const LeftSidebar = ({ finalBrief, agentStatuses, countryA, countryB }) => {
  const safeBrief = finalBrief || {};
  const briefData = finalBrief;
  const [expandedCard, setExpandedCard] = useState(null);

  const gdeltStatus = getAgentStatus(agentStatuses, 'gdelt_monitor');
  const unStatus = getAgentStatus(agentStatuses, 'un_voting');
  const tradeStatus = getAgentStatus(agentStatuses, 'trade_analyser');
  const sentimentStatus = getAgentStatus(agentStatuses, 'sentiment_analyser');

  const gdeltLoading = isAgentLoading(gdeltStatus);
  const unLoading = isAgentLoading(unStatus);
  const tradeLoading = isAgentLoading(tradeStatus);
  const sentimentLoading = isAgentLoading(sentimentStatus);
  const anyLoading = gdeltLoading || unLoading || tradeLoading || sentimentLoading;

  const renderSkeleton = (width, height) => (
    <div className="metric-skeleton" style={{ width, height }} />
  );

  const toggleCard = (id) => {
    setExpandedCard((prev) => (prev === id ? null : id));
  };

  const formatSentiment = (n) => (n >= 0 ? `+${n.toFixed(2)}` : n.toFixed(2));

  // Extract agent payloads for data grid
  const gdeltPayload = agentStatuses?.gdelt_monitor?.payload || {};
  const unPayload = agentStatuses?.un_voting?.payload || {};
  const tradePayload = agentStatuses?.trade_analyser?.payload || safeBrief?.trade_summary || {};
  const sentimentPayload = agentStatuses?.sentiment_analyser?.payload || safeBrief?.sentiment_summary || {
    overall_sentiment: safeBrief?.overall_sentiment,
    sentiment_by_domain: {},
  };

  // const sentiment_by_domain = sentimentPayload.sentiment_by_domain ?? safeBrief.sentiment_summary?.sentiment_by_domain ?? {}; // not used

  const gdeltScore = gdeltPayload?.event_intensity_score;
  const gdeltScoreValue = Number.isFinite(Number(gdeltScore)) ? Number(gdeltScore) : null;
  const gdeltHasData = gdeltPayload?.gdelt_has_data !== false && gdeltScoreValue != null;
  const intensityDisplay = gdeltHasData ? `${gdeltScoreValue.toFixed(1)}/100` : '';
  const intensityColor = gdeltHasData
    ? gdeltScoreValue > 60 ? '#ef4444' : gdeltScoreValue > 30 ? '#f59e0b' : '#00d4aa'
    : '#94a3b8';

  const rawTrend = gdeltPayload?.trend_direction || '';
  const trendClean = rawTrend
    .replace('TrendDirection.', '')
    .replace('DE_ESCALATING', 'DE-ESCALATING')
    .replace('_', ' ')
    .toUpperCase()
    .trim();
  const trendDisplay = trendClean || 'STABLE';

  const trendColor = 
    trendDisplay === 'ESCALATING'    ? '#ef4444'
    : trendDisplay === 'DE-ESCALATING' ? '#00d4aa'
    : '#f59e0b';
  const alignment_score_raw = unPayload.alignment_score ?? safeBrief.un_voting_summary?.alignment_score;
  const alignment_score = Number.isFinite(Number(alignment_score_raw)) ? Number(alignment_score_raw) : undefined;
  const rawLeverage = tradePayload?.leverage_holder || '';
  const leverageDisplay = rawLeverage === 'BALANCED'
    ? 'BALANCED'
    : rawLeverage || 'N/A';
  const leverageColor = rawLeverage === 'BALANCED'
    ? '#94a3b8'
    : rawLeverage ? '#f59e0b'
    : '#94a3b8';

  const scRisk = tradePayload?.supply_chain_risk || 'N/A';
  const scRiskColor = scRisk === 'HIGH' ? '#ef4444'
    : scRisk === 'MEDIUM' ? '#f59e0b'
    : scRisk === 'LOW' ? '#00d4aa'
    : '#94a3b8';

  const dataYearDisplay = tradePayload?.data_year ? String(tradePayload.data_year) : '';

  const overall_sentiment_raw = sentimentPayload.overall_sentiment ?? safeBrief.sentiment_summary?.overall_sentiment;
  const overall_sentiment = Number.isFinite(Number(overall_sentiment_raw)) ? Number(overall_sentiment_raw) : undefined;
  // const sentiment_by_domain = sentimentPayload.sentiment_by_domain ?? safeBrief.sentiment_summary?.sentiment_by_domain ?? {}; // not used

  const alignTrend = unPayload?.alignment_trend;
  const trendText = alignTrend !== undefined
    ? (alignTrend >= 0 ? '+' : '') + alignTrend?.toFixed(1) + 'pp'
    : 'N/A';
  const alignTrendColor = !alignTrend ? '#94a3b8'
    : alignTrend > 0 ? '#00d4aa'
    : alignTrend > -5 ? '#f59e0b'
    : '#ef4444';

  const sentimentVelocityRaw = sentimentPayload?.sentiment_velocity ?? safeBrief.sentiment_summary?.sentiment_velocity;
  const sentimentVelocityValue = Number.isFinite(Number(sentimentVelocityRaw)) ? Number(sentimentVelocityRaw) : null;
  const sentimentVelocityDisplay = sentimentVelocityValue != null
    ? `${sentimentVelocityValue >= 0 ? '+' : ''}${sentimentVelocityValue.toFixed(3)}`
    : '';
  const sentimentVelocityColor = sentimentVelocityValue != null
    ? sentimentVelocityValue > 0
      ? '#00d4aa'
      : sentimentVelocityValue < 0
        ? '#ef4444'
        : '#f59e0b'
    : '#94a3b8';

  const articleCountRaw = sentimentPayload?.article_count ?? safeBrief.sentiment_summary?.article_count;
  const articleCount = Number.isFinite(Number(articleCountRaw)) ? Number(articleCountRaw) : null;
  const articleCountDisplay = articleCount != null ? `${articleCount} articles` : '';
  const articleCountColor = articleCount != null
    ? articleCount > 80 ? '#00d4aa' : articleCount > 40 ? '#f59e0b' : '#ef4444'
    : '#94a3b8';

  const dataAvailability = briefData?.data_availability || {};
  const dataAvailabilityKeys = ['gdelt', 'un_voting', 'trade', 'sentiment'];
  const dataAvailabilityReady = dataAvailabilityKeys.some((key) => dataAvailability?.[key] !== undefined);
  const availableCount = dataAvailabilityKeys.filter((key) => dataAvailability?.[key]).length;
  const dataQualityDisplay = dataAvailabilityReady ? `${availableCount}/4 SOURCES` : '';
  const dataQualityColor = dataAvailabilityReady
    ? availableCount === 4 ? '#00d4aa' : availableCount === 3 ? '#f59e0b' : '#ef4444'
    : '#94a3b8';
  const dataQualityLoading = !dataAvailabilityReady && anyLoading;
  const failedAgents = dataAvailabilityKeys
    .filter((key) => dataAvailability?.[key] === false)
    .map((key) => `${key.replace('_', ' ')} unavailable`);
  const failedAgentsDisplay = dataQualityLoading ? '' : failedAgents.length > 0 ? failedAgents.join(' · ') : 'All sources available';

  const domains = sentimentPayload?.sentiment_by_domain || {};
  const dominantDomain = Object.entries(domains)
    .reduce((max, [k, v]) =>
      Math.abs(v) > Math.abs(max[1]) ? [k, v] : max,
    ['', 0]);
  const dominantLabel = dominantDomain[0]?.toUpperCase() || 'N/A';
  const dominantValue = dominantDomain[1];
  const dominantColor = !dominantValue ? '#94a3b8'
    : dominantValue > 0 ? '#00d4aa'
    : Math.abs(dominantValue) > 0.3 ? '#ef4444'
    : '#f59e0b';

  const formatBillions = (value) => {
    const numeric = Number(value);
    if (!Number.isFinite(numeric)) return '';
    const abs = Math.abs(numeric);
    if (abs >= 1_000_000_000) {
      return `$${(abs / 1_000_000_000).toFixed(1)}B`;
    }
    return `$${(abs / 1_000_000).toFixed(0)}M`;
  };

  const formatSignedBillions = (value) => {
    const numeric = Number(value);
    if (!Number.isFinite(numeric)) return '';
    return `${numeric >= 0 ? '+' : '-'}${formatBillions(Math.abs(numeric))}`;
  };

  const cameoSignal = gdeltPayload?.cameo_signal || {};
  const conflictRatio = cameoSignal.conflict_ratio || 0;
  const coopRatio = cameoSignal.cooperation_ratio || 0;
  const neutralRatio = cameoSignal.neutral_ratio || 0;
  const totalEvents = cameoSignal.total_events || 0;
  const signalType = cameoSignal.signal || 'NO_DATA';

  const gdeltArticleCount = gdeltPayload?.article_count || 0;
  const trendConfidence = gdeltArticleCount > 150
    ? 'HIGH'
    : gdeltArticleCount > 75
      ? 'MEDIUM'
      : gdeltArticleCount > 0
        ? 'LOW'
        : 'NO DATA';

  const topicBreakdown = unPayload?.topic_breakdown || {};
  const topicEntries = Object.entries(topicBreakdown);

  const divergences = Array.isArray(unPayload?.notable_divergences)
    ? unPayload.notable_divergences
    : [];

  const tradeVolumeRaw = tradePayload?.trade_volume_usd;
  const tradeBalanceRaw = tradePayload?.trade_balance_usd;
  const asymmetryRaw = tradePayload?.dependency_asymmetry_score;
  const tradeVolumeValue = Number.isFinite(Number(tradeVolumeRaw)) ? Number(tradeVolumeRaw) : null;
  const tradeBalanceValue = Number.isFinite(Number(tradeBalanceRaw)) ? Number(tradeBalanceRaw) : null;
  const asymmetryScore = Number.isFinite(Number(asymmetryRaw)) ? Number(asymmetryRaw) : null;
  // const asymmetryAbs = asymmetryScore != null ? Math.abs(asymmetryScore) : null;
  const tradeHasData = tradeVolumeValue != null && tradeVolumeValue > 0;
  const gdeltFallback = !gdeltLoading && !intensityDisplay;
  const gdeltTrendUnavailable = !gdeltLoading
    && (gdeltStatus === 'error' || !gdeltHasData || !trendDisplay);
  const diplomacyFallback = !unLoading && alignment_score === undefined;
  const tradeFallback = !tradeLoading && !tradeHasData;
  const sentimentFallback = !sentimentLoading && overall_sentiment === undefined;
  const mediaCoverageFallback = !sentimentLoading && articleCount == null;
  const dataQualityFallback = !dataQualityLoading && !dataAvailabilityReady;

  const SANCTIONED_COUNTRIES = [
    'IRAN', 'NORTH KOREA', 'RUSSIA', 'SYRIA',
    'CUBA', 'VENEZUELA', 'MYANMAR', 'BELARUS',
    'AFGHANISTAN', 'SUDAN', 'LIBYA', 'YEMEN'
  ];

  const isSanctionedPair =
    SANCTIONED_COUNTRIES.includes(countryA?.toUpperCase()) ||
    SANCTIONED_COUNTRIES.includes(countryB?.toUpperCase());

  const sanctionedTriggers = [countryA, countryB]
    .filter(Boolean)
    .map((name) => name.toUpperCase())
    .filter((name) => SANCTIONED_COUNTRIES.includes(name));

  const SWIFT_BLOCKED = ['IRAN', 'NORTH KOREA', 'RUSSIA', 'SYRIA'];
  const isSwiftBlocked =
    SWIFT_BLOCKED.includes(countryA?.toUpperCase()) ||
    SWIFT_BLOCKED.includes(countryB?.toUpperCase());

  const getSanctionsConstraint = () => {
    if (!isSanctionedPair) return 'No bilateral trade corridor identified';
    if (isSwiftBlocked) return 'Sanctions regime with SWIFT restrictions';
    return 'Sanctions regime active';
  };

  const sentimentTopicSalience = Array.isArray(sentimentPayload?.topic_salience)
    ? sentimentPayload.topic_salience
    : [];

  const sentimentDomainEntries = sentimentPayload?.sentiment_by_domain || {};

  

  return (
    <aside className="w-full h-full flex flex-col pointer-events-none p-6 text-[#e2e8f0] overflow-y-auto overflow-x-hidden">
      {/* NUMERICAL INTELLIGENCE GRID */}
      <div className="pointer-events-auto flex flex-col gap-4">
        <h2 className="text-[10px] font-mono uppercase tracking-[0.15em] text-[#8b91a0] font-semibold border-b border-[#2a2b30] pb-2 mb-2">Metrics Feed</h2>
        
        {/* DATA GRID */}
        <div className="w-full flex flex-col">
          {/* Card 1: Conflict Intensity */}
          <div
            className="border border-[rgba(255,255,255,0.06)] bg-[rgba(0,0,0,0.25)] mb-2 cursor-pointer transition-all duration-300 hover:bg-[rgba(255,255,255,0.03)]"
            style={{
              borderLeftWidth: 2,
              borderLeftColor: expandedCard === 'conflict' ? '#ef4444' : 'rgba(255,255,255,0.06)'
            }}
          >
            <div onClick={() => toggleCard('conflict')} className="p-3 flex items-start justify-between gap-3">
              <div className="flex flex-col">
                <span className="tracking-widest uppercase text-[13px] text-[#8b91a0] mb-1 font-mono font-semibold">Conflict Intensity</span>
                <span className="text-[10px] font-mono text-[#94a3b8]/50">GDELT DOC 2.0 · Live</span>
                <div className="mt-2" style={{ color: intensityColor }}>
                  {gdeltLoading
                    ? renderSkeleton('72%', '24px')
                    : intensityDisplay
                      ? <span className="font-mono font-bold text-[28px]">{intensityDisplay}</span>
                      : gdeltFallback
                        ? <span className="text-[12px] font-mono text-[#94a3b8]">No reliable conflict signal detected</span>
                        : <div className="h-[24px]" />}
                </div>
                <div className="mt-1">
                  {gdeltLoading
                    ? renderSkeleton('44%', '10px')
                    : trendDisplay
                      ? <span className="text-[11px] font-mono" style={{ color: trendColor }}>{trendDisplay}</span>
                      : gdeltFallback
                        ? <div className="h-[10px]" />
                        : <div className="h-[10px]" />}
                </div>
              </div>
              <span
                className="text-[#94a3b8] text-xs"
                style={{
                  transform: expandedCard === 'conflict' ? 'rotate(180deg)' : 'rotate(0deg)',
                  transition: 'transform 0.3s ease',
                  display: 'inline-block'
                }}
              >
                ▼
              </span>
            </div>
            <div
              style={{
                maxHeight: expandedCard === 'conflict' ? '600px' : '0',
                overflow: 'hidden',
                opacity: expandedCard === 'conflict' ? 1 : 0,
                transition: 'max-height 0.35s ease, opacity 0.25s ease'
              }}
            >
              <div className="px-3 pb-3 pt-0">
                <div>
                  <div className="text-[13px] tracking-[0.15em] uppercase font-mono font-semibold text-[#94a3b8] mb-2.5">Score Construction</div>
                  <div className="flex flex-col gap-1">
                    <div className="flex justify-between items-center gap-4 h-5">
                      <span className="text-[13px] leading-tight font-mono text-[#94a3b8]">Event Intensity</span>
                      {gdeltLoading
                        ? renderSkeleton('56px', '12px')
                        : gdeltScoreValue != null
                          ? <span className="text-[14px] leading-tight font-mono font-bold tabular-nums" style={{ color: intensityColor }}>
                              {`${gdeltScoreValue.toFixed(1)}/100`}
                            </span>
                          : <div className="h-[12px]" />}
                    </div>
                    <div className="flex justify-between items-center gap-4 h-5">
                      <span className="text-[13px] leading-tight font-mono text-[#94a3b8]">Trend Direction</span>
                      {gdeltLoading
                        ? renderSkeleton('72px', '12px')
                        : trendDisplay
                          ? <span className="text-[14px] leading-tight font-mono font-bold tabular-nums" style={{ color: trendColor }}>
                              {trendDisplay}
                            </span>
                          : <div className="h-[12px]" />}
                    </div>
                    <div className="flex justify-between items-center gap-4 h-5">
                      <span className="text-[13px] leading-tight font-mono text-[#94a3b8]">Articles Analysed</span>
                      {gdeltLoading
                        ? renderSkeleton('64px', '12px')
                        : gdeltPayload?.data_period_days
                          ? <span className="text-[14px] leading-tight font-mono font-bold tabular-nums text-[#e2e8f0]">
                              {`${gdeltPayload.data_period_days}d window`}
                            </span>
                          : <div className="h-[12px]" />}
                    </div>
                    <div className="flex justify-between items-center gap-4 h-5">
                      <span className="text-[13px] leading-tight font-mono text-[#94a3b8]">Data Source</span>
                      <span className="text-[14px] leading-tight font-mono font-bold tabular-nums text-[#e2e8f0]">GDELT DOC 2.0 · Live</span>
                    </div>
                  </div>
                </div>

                <div className="border-t border-[rgba(255,255,255,0.06)] mt-3.5 pt-3.5">
                  <div className="text-[13px] tracking-[0.15em] uppercase font-mono font-semibold text-[#94a3b8] mb-2.5">CAMEO SIGNAL ANALYSIS</div>
                  {gdeltLoading ? (
                    <div className="flex flex-col gap-2">
                      {renderSkeleton('84%', '10px')}
                      {renderSkeleton('70%', '10px')}
                      {renderSkeleton('62%', '10px')}
                    </div>
                  ) : totalEvents === 0 ? (
                    <div className="text-[10px] font-mono text-[#94a3b8]/60 italic">
                      GDELT returned no event data for this analysis period.
                    </div>
                  ) : (
                    <div className="flex flex-col gap-2">
                      <div className="flex items-center gap-2 h-5">
                        {signalType === 'NO_DATA' ? (
                          <span className="text-[10px] font-mono text-[#94a3b8]/50">INSUFFICIENT DATA</span>
                        ) : (
                          <span
                            className="text-[10px] font-mono uppercase tracking-[0.15em] px-2 py-[2px] rounded-full border"
                            style={{
                              color: signalType === 'ACTIVE_HOSTILITY'
                                ? '#ef4444'
                                : signalType === 'ELEVATED_TENSION'
                                  ? '#f59e0b'
                                  : signalType === 'MODERATE_TENSION'
                                    ? 'rgba(245, 158, 11, 0.7)'
                                    : signalType === 'COOPERATIVE'
                                      ? '#00d4aa'
                                      : '#94a3b8',
                              borderColor: signalType === 'ACTIVE_HOSTILITY'
                                ? 'rgba(239, 68, 68, 0.4)'
                                : signalType === 'ELEVATED_TENSION'
                                  ? 'rgba(245, 158, 11, 0.4)'
                                  : signalType === 'MODERATE_TENSION'
                                    ? 'rgba(245, 158, 11, 0.2)'
                                    : signalType === 'COOPERATIVE'
                                      ? 'rgba(0, 212, 170, 0.4)'
                                      : 'rgba(148, 163, 184, 0.2)',
                              backgroundColor: signalType === 'ACTIVE_HOSTILITY'
                                ? 'rgba(239, 68, 68, 0.2)'
                                : signalType === 'ELEVATED_TENSION'
                                  ? 'rgba(245, 158, 11, 0.2)'
                                  : signalType === 'MODERATE_TENSION'
                                    ? 'rgba(245, 158, 11, 0.1)'
                                    : signalType === 'COOPERATIVE'
                                      ? 'rgba(0, 212, 170, 0.2)'
                                      : 'rgba(148, 163, 184, 0.1)',
                            }}
                          >
                            {signalType.replace(/_/g, ' ')}
                          </span>
                        )}
                      </div>

                      <div className="flex flex-col gap-1">
                        <div className="flex justify-between items-center gap-4">
                          <span className="text-[10px] leading-tight font-mono text-[#94a3b8]">CONFLICT EVENTS</span>
                          <span
                            className="text-[12px] leading-tight font-mono font-bold tabular-nums"
                            style={{
                              color: conflictRatio > 0.5 ? '#ef4444' : conflictRatio > 0.3 ? '#f59e0b' : '#94a3b8'
                            }}
                          >
                            {`${(conflictRatio * 100).toFixed(0)}%`}
                          </span>
                        </div>
                        <div className="h-[2px] w-full bg-[rgba(255,255,255,0.06)]">
                          <div
                            style={{
                              width: `${Math.min(100, conflictRatio * 100)}%`,
                              height: '2px',
                              backgroundColor: conflictRatio > 0.5 ? '#ef4444' : conflictRatio > 0.3 ? '#f59e0b' : '#94a3b8'
                            }}
                          />
                        </div>
                      </div>

                      <div className="flex flex-col gap-1">
                        <div className="flex justify-between items-center gap-4">
                          <span className="text-[10px] leading-tight font-mono text-[#94a3b8]">COOPERATIVE EVENTS</span>
                          <span
                            className="text-[12px] leading-tight font-mono font-bold tabular-nums"
                            style={{
                              color: coopRatio > 0.5 ? '#00d4aa' : coopRatio > 0.3 ? '#f59e0b' : '#94a3b8'
                            }}
                          >
                            {`${(coopRatio * 100).toFixed(0)}%`}
                          </span>
                        </div>
                        <div className="h-[2px] w-full bg-[rgba(255,255,255,0.06)]">
                          <div
                            style={{
                              width: `${Math.min(100, coopRatio * 100)}%`,
                              height: '2px',
                              backgroundColor: coopRatio > 0.5 ? '#00d4aa' : coopRatio > 0.3 ? '#f59e0b' : '#94a3b8'
                            }}
                          />
                        </div>
                      </div>

                      <div className="flex justify-between items-center gap-4">
                        <span className="text-[10px] leading-tight font-mono text-[#94a3b8]">TOTAL CAMEO EVENTS</span>
                        <span className="text-[12px] leading-tight font-mono font-bold tabular-nums text-[#94a3b8]">
                          {totalEvents > 0 ? `${totalEvents} events` : 'N/A'}
                        </span>
                      </div>
                    </div>
                  )}
                </div>

                <div className="border-t border-[rgba(255,255,255,0.06)] mt-3.5 pt-3.5">
                  <div className="text-[13px] tracking-[0.15em] uppercase font-mono font-semibold text-[#94a3b8] mb-2.5">NARRATIVE BREAKDOWN</div>
                  {gdeltLoading ? (
                    <div className="flex flex-col gap-2">
                      {renderSkeleton('92%', '10px')}
                      {renderSkeleton('78%', '10px')}
                      {renderSkeleton('86%', '10px')}
                    </div>
                  ) : (
                    <div className="flex flex-col gap-2">
                      <div
                        className="w-full h-[8px] flex overflow-hidden"
                        style={{ background: 'rgba(255,255,255,0.05)', borderRadius: 0 }}
                      >
                        <div style={{ width: `${conflictRatio * 100}%`, background: '#ef4444', opacity: 0.8 }} />
                        <div style={{ width: `${neutralRatio * 100}%`, background: '#94a3b8', opacity: 0.4 }} />
                        <div style={{ width: `${coopRatio * 100}%`, background: '#00d4aa', opacity: 0.8 }} />
                      </div>

                      <div className="flex items-center justify-between gap-2 text-[10px] font-mono">
                        <div className="flex items-center gap-1">
                          <span className="w-1.5 h-1.5 rounded-full" style={{ background: '#ef4444' }} />
                          <span>CONFLICT {`${(conflictRatio * 100).toFixed(0)}%`}</span>
                        </div>
                        <div className="flex items-center gap-1">
                          <span className="w-1.5 h-1.5 rounded-full" style={{ background: '#94a3b8' }} />
                          <span>NEUTRAL {`${(neutralRatio * 100).toFixed(0)}%`}</span>
                        </div>
                        <div className="flex items-center gap-1">
                          <span className="w-1.5 h-1.5 rounded-full" style={{ background: '#00d4aa' }} />
                          <span>COOPERATIVE {`${(coopRatio * 100).toFixed(0)}%`}</span>
                        </div>
                      </div>

                      {totalEvents === 0 ? (
                        <div className="text-[10px] font-mono text-[#94a3b8]/60 italic">
                          CAMEO classification unavailable for this period
                        </div>
                      ) : (
                        <div className="text-[10px] font-mono text-[#94a3b8]">
                          Total CAMEO coded events: {totalEvents}
                        </div>
                      )}
                    </div>
                  )}
                </div>

                <div className="border-t border-[rgba(255,255,255,0.06)] mt-3.5 pt-3.5">
                  <div className="text-[13px] tracking-[0.15em] uppercase font-mono font-semibold text-[#94a3b8] mb-2.5">Signal Quality</div>
                  <div className="flex flex-col gap-1">
                    <div className="flex justify-between items-center gap-4 h-5">
                      <span className="text-[13px] leading-tight font-mono text-[#94a3b8]">GDELT Coverage</span>
                      {gdeltLoading
                        ? renderSkeleton('70px', '12px')
                        : gdeltHasData
                          ? <span
                              className="text-[14px] leading-tight font-mono font-bold tabular-nums"
                              style={{ color: gdeltScoreValue > 0 ? '#00d4aa' : '#ef4444' }}
                            >
                              {gdeltScoreValue > 0 ? 'RETRIEVED' : ''}
                            </span>
                          : <div className="h-[12px]" />}
                    </div>
                    <div className="flex justify-between items-center gap-4 h-5">
                      <span className="text-[13px] leading-tight font-mono text-[#94a3b8]">Trend Confidence</span>
                      {gdeltLoading
                        ? renderSkeleton('54px', '12px')
                        : <span className="text-[14px] leading-tight font-mono font-bold tabular-nums text-[#e2e8f0]">{trendConfidence}</span>}
                    </div>
                    <div className="flex justify-between items-center gap-4 h-5">
                      <span className="text-[13px] leading-tight font-mono text-[#94a3b8]">Update Frequency</span>
                      <span className="text-[14px] leading-tight font-mono font-bold tabular-nums text-[#e2e8f0]">Every 15 minutes</span>
                    </div>
                    <div className="flex justify-between items-center gap-4 h-5">
                      <span className="text-[13px] leading-tight font-mono text-[#94a3b8]">Time Window</span>
                      <span className="text-[14px] leading-tight font-mono font-bold tabular-nums text-[#e2e8f0]">60 days</span>
                    </div>
                  </div>
                </div>
              </div>
            </div>
          </div>

          {/* Card 2: Diplomacy */}
          <div
            className="border border-[rgba(255,255,255,0.06)] bg-[rgba(0,0,0,0.25)] mb-2 cursor-pointer transition-all duration-300 hover:bg-[rgba(255,255,255,0.03)]"
            style={{
              borderLeftWidth: 2,
              borderLeftColor: expandedCard === 'diplomacy' ? '#f59e0b' : 'rgba(255,255,255,0.06)'
            }}
          >
            <div onClick={() => toggleCard('diplomacy')} className="p-3 flex items-start justify-between gap-3">
              <div className="flex flex-col">
                <span className="tracking-widest uppercase text-[13px] text-[#8b91a0] mb-1 font-mono font-semibold">Diplomacy</span>
                <span className="text-[10px] font-mono text-[#94a3b8]/50">UN Dag Library · Voting</span>
                <div className="mt-2">
                  {unLoading
                    ? renderSkeleton('68%', '24px')
                    : alignment_score !== undefined
                      ? (
                        <span
                          className="font-mono font-bold text-[28px]"
                          style={{
                            color: alignment_score > 70 ? '#00d4aa' : alignment_score > 40 ? '#f59e0b' : '#ef4444'
                          }}
                        >
                          {`${alignment_score.toFixed(1)}%`}
                        </span>
                      )
                      : diplomacyFallback
                        ? <span className="text-[12px] font-mono text-[#94a3b8]">Limited UN voting signal available</span>
                        : <div className="h-[24px]" />}
                </div>
                <div className="mt-1">
                  {unLoading
                    ? renderSkeleton('48%', '10px')
                    : alignment_score !== undefined
                      ? <span className="text-[11px] font-mono" style={{ color: alignTrendColor }}>{trendText}</span>
                      : diplomacyFallback
                        ? <div className="h-[10px]" />
                        : <div className="h-[10px]" />}
                </div>
              </div>
              <span
                className="text-[#94a3b8] text-xs"
                style={{
                  transform: expandedCard === 'diplomacy' ? 'rotate(180deg)' : 'rotate(0deg)',
                  transition: 'transform 0.3s ease',
                  display: 'inline-block'
                }}
              >
                ▼
              </span>
            </div>
            <div
              style={{
                maxHeight: expandedCard === 'diplomacy' ? 'none' : '0',
                overflow: 'hidden',
                opacity: expandedCard === 'diplomacy' ? 1 : 0,
                transition: 'opacity 0.25s ease'
              }}
            >
              <div className="px-3 pb-3 pt-0">
                <div>
                  <div className="text-[13px] tracking-[0.15em] uppercase font-mono font-semibold text-[#94a3b8] mb-2.5">Voting Record</div>
                  <div className="flex flex-col gap-1">
                    <div className="grid grid-cols-[minmax(0,1fr)_auto] items-start gap-3">
                      <span className="text-[13px] leading-snug font-mono text-[#94a3b8]">Overall Alignment</span>
                      {unLoading
                        ? renderSkeleton('64px', '12px')
                        : alignment_score !== undefined
                          ? <span className="text-[14px] leading-snug text-right font-mono font-bold tabular-nums text-[#e2e8f0]">
                              {`${alignment_score.toFixed(1)}%`}
                            </span>
                          : <div className="h-[12px]" />}
                    </div>
                    <div className="grid grid-cols-[minmax(0,1fr)_auto] items-start gap-3">
                      <span className="text-[13px] leading-snug font-mono text-[#94a3b8]">5-Year Drift</span>
                      {unLoading
                        ? renderSkeleton('56px', '12px')
                        : <span className="text-[14px] leading-snug text-right font-mono font-bold tabular-nums" style={{ color: alignTrendColor }}>
                            {trendText}
                          </span>}
                    </div>
                    <div className="grid grid-cols-[minmax(0,1fr)_auto] items-start gap-3">
                      <span className="text-[13px] leading-snug font-mono text-[#94a3b8]">Shared Votes Analysed</span>
                      {unLoading
                        ? renderSkeleton('72px', '12px')
                        : unPayload?.years_of_data
                          ? <span className="text-[14px] leading-snug text-right font-mono font-bold tabular-nums text-[#e2e8f0]">
                              {`${unPayload.years_of_data} years of data`}
                            </span>
                          : <div className="h-[12px]" />}
                    </div>
                    <div className="grid grid-cols-[minmax(0,1fr)_auto] items-start gap-3">
                      <span className="text-[13px] leading-snug font-mono text-[#94a3b8]">Dataset Coverage</span>
                      <span className="text-[14px] leading-snug text-right font-mono font-bold tabular-nums text-[#e2e8f0]">
                        1946 — 2025 · UN Dag Library
                      </span>
                    </div>
                  </div>
                </div>

                <div className="border-t border-[rgba(255,255,255,0.06)] mt-3.5 pt-3.5">
                  <div className="text-[13px] tracking-[0.15em] uppercase font-mono font-semibold text-[#94a3b8] mb-2.5">Topic Alignment Breakdown</div>
                  {unLoading ? (
                    <div className="flex flex-col gap-2">
                      {renderSkeleton('84%', '10px')}
                      {renderSkeleton('68%', '10px')}
                      {renderSkeleton('76%', '10px')}
                    </div>
                  ) : topicEntries.length > 0 ? (
                    <div className="flex flex-col gap-1">
                      {topicEntries.map(([topic, value]) => {
                        const alignmentValue = Number(value) || 0;
                        const barColor = alignmentValue >= 70 ? '#00d4aa' : alignmentValue >= 40 ? '#f59e0b' : '#ef4444';

                        return (
                          <div key={topic} className="flex justify-between items-center gap-4 h-5">
                            <span className="text-[13px] leading-tight font-mono text-[#94a3b8]">{topic.replace('_', ' ')}</span>
                            <div className="flex items-center gap-2">
                              <span className="text-[13px] leading-tight font-mono font-bold tabular-nums text-[#e2e8f0]">{alignmentValue.toFixed(0)}%</span>
                              <div className="w-[60px] h-[3px] bg-[rgba(255,255,255,0.1)] rounded-full overflow-hidden">
                                <div style={{ width: `${Math.min(100, alignmentValue)}%`, height: '3px', backgroundColor: barColor }} />
                              </div>
                            </div>
                          </div>
                        );
                      })}
                    </div>
                  ) : (
                    <div className="h-[12px]" />
                  )}
                </div>

                <div className="border-t border-[rgba(255,255,255,0.06)] mt-3.5 pt-3.5">
                  <div className="text-[13px] tracking-[0.15em] uppercase font-mono font-semibold text-[#94a3b8] mb-2.5">Notable Divergences</div>
                  {unLoading ? (
                    <div className="flex flex-col gap-2">
                      {renderSkeleton('90%', '10px')}
                      {renderSkeleton('76%', '10px')}
                    </div>
                  ) : divergences.length > 0 ? (
                    <div className="flex flex-col gap-1.5">
                      {divergences.slice(0, 3).map((divergence) => (
                        <div key={divergence} style={{
                          display: 'flex',
                          alignItems: 'flex-start',
                          gap: 6,
                          marginBottom: 8
                        }}>
                          <span style={{
                            color: '#ef4444',
                            fontSize: 8,
                            marginTop: 3,
                            flexShrink: 0
                          }}>●</span>
                          <p style={{
                            fontSize: 10,
                            fontFamily: 'monospace',
                            color: '#94a3b8',
                            lineHeight: 1.5,
                            margin: 0,
                            wordBreak: 'break-word',
                            whiteSpace: 'normal',
                            flex: 1
                          }}>
                            {divergence}
                          </p>
                        </div>
                      ))}
                    </div>
                  ) : (
                    <div className="h-[12px]" />
                  )}
                </div>
              </div>
            </div>
          </div>

          {/* Card 3: Trade Volume */}
          <div
            className="border border-[rgba(255,255,255,0.06)] bg-[rgba(0,0,0,0.25)] mb-2 cursor-pointer transition-all duration-300 hover:bg-[rgba(255,255,255,0.03)]"
            style={{
              borderLeftWidth: 2,
              borderLeftColor: expandedCard === 'trade' ? '#f59e0b' : 'rgba(255,255,255,0.06)'
            }}
          >
            <div onClick={() => toggleCard('trade')} className="p-3 flex items-start justify-between gap-3">
              <div className="flex flex-col">
                <span className="tracking-widest uppercase text-[13px] text-[#8b91a0] mb-1 font-mono font-semibold">Trade Volume</span>
                <span className="text-[10px] font-mono text-[#94a3b8]/50">UN Comtrade · Latest</span>
                <div className="mt-2">
                  {tradeLoading
                    ? renderSkeleton('70%', '24px')
                    : tradeHasData
                      ? <span className="font-mono font-bold text-[28px]" style={{ color: '#f59e0b' }}>
                          {formatBillions(tradeVolumeValue)}
                        </span>
                      : tradeFallback
                        ? <span className="text-[12px] font-mono text-[#94a3b8]">No meaningful bilateral trade corridor</span>
                        : <div className="h-[24px]" />}
                </div>
                <div className="mt-1">
                  {tradeLoading
                    ? renderSkeleton('52%', '10px')
                    : tradeHasData
                      ? <span className="text-[11px] font-mono text-[#64748b]">
                          {`Leverage: ${leverageDisplay}`}
                        </span>
                      : tradeFallback
                        ? <div className="h-[10px]" />
                        : <div className="h-[10px]" />}
                </div>
              </div>
              <span
                className="text-[#94a3b8] text-xs"
                style={{
                  transform: expandedCard === 'trade' ? 'rotate(180deg)' : 'rotate(0deg)',
                  transition: 'transform 0.3s ease',
                  display: 'inline-block'
                }}
              >
                ▼
              </span>
            </div>
            <div
              style={{
                maxHeight: expandedCard === 'trade' ? '700px' : '0',
                overflow: 'hidden',
                opacity: expandedCard === 'trade' ? 1 : 0,
                transition: 'max-height 0.35s ease, opacity 0.25s ease'
              }}
            >
              <div className="px-3 pb-3 pt-0">
                {tradeLoading ? (
                  <div className="flex flex-col gap-2">
                    {renderSkeleton('86%', '10px')}
                    {renderSkeleton('74%', '10px')}
                    {renderSkeleton('66%', '10px')}
                  </div>
                ) : tradeHasData ? (
                  <>
                    <div>
                      <div className="text-[13px] tracking-[0.15em] uppercase font-mono font-semibold text-[#94a3b8] mb-2.5">Trade Structure</div>
                      <div className="flex flex-col gap-1">
                        <div className="flex justify-between items-center gap-4 h-5">
                          <span className="text-[13px] leading-tight font-mono text-[#94a3b8]">Total Volume</span>
                          <span className="text-[14px] leading-tight font-mono font-bold tabular-nums text-[#e2e8f0]">{formatBillions(tradeVolumeValue)}</span>
                        </div>
                        <div className="flex justify-between items-center gap-4 h-5">
                          <span className="text-[13px] leading-tight font-mono text-[#94a3b8]">Trade Balance</span>
                          <span
                            className="text-[14px] leading-tight font-mono font-bold tabular-nums"
                            style={{
                              color: Number.isFinite(tradeBalanceValue)
                                ? tradeBalanceValue >= 0 ? '#00d4aa' : '#ef4444'
                                : '#94a3b8'
                            }}
                          >
                            {Number.isFinite(tradeBalanceValue) ? formatSignedBillions(tradeBalanceValue) : ''}
                          </span>
                        </div>
                        <div className="flex justify-between items-center gap-4 h-5">
                          <span className="text-[13px] leading-tight font-mono text-[#94a3b8]">Leverage Holder</span>
                          <span className="text-[14px] leading-tight font-mono font-bold tabular-nums text-[#f59e0b]">
                            {leverageDisplay}
                          </span>
                        </div>
                        <div className="flex justify-between items-center gap-4 h-5">
                          <span className="text-[13px] leading-tight font-mono text-[#94a3b8]">Data Year</span>
                          <span className="text-[14px] leading-tight font-mono font-bold tabular-nums text-[#e2e8f0]">
                            {tradePayload?.data_year ? tradePayload.data_year : ''}
                          </span>
                        </div>
                      </div>
                    </div>

                    <div className="border-t border-[rgba(255,255,255,0.06)] mt-3.5 pt-3.5">
                      <div className="text-[13px] tracking-[0.15em] uppercase font-mono font-semibold text-[#94a3b8] mb-2.5">Critical Sectors</div>
                      {Array.isArray(tradePayload?.critical_sectors) && tradePayload.critical_sectors.length > 0 ? (
                        <div className="flex flex-col gap-1">
                          {tradePayload.critical_sectors.map((sector) => (
                            <div key={sector} className="text-[13px] leading-tight font-mono text-[#f59e0b] h-5 flex items-center">
                              <span className="mr-2">▸</span>
                              {sector}
                            </div>
                          ))}
                        </div>
                      ) : (
                        <div className="text-[12px] font-mono text-[#94a3b8]">No sector data available</div>
                      )}
                    </div>

                    <div className="border-t border-[rgba(255,255,255,0.06)] mt-3.5 pt-3.5">
                      <div className="text-[13px] tracking-[0.15em] uppercase font-mono font-semibold text-[#94a3b8] mb-2.5">Dependency Analysis</div>
                      <div className="flex flex-col gap-1">
                        <div className="flex justify-between items-center gap-4 h-5">
                          <span className="text-[13px] leading-tight font-mono text-[#94a3b8]">Asymmetry Score</span>
                          <span className="text-[14px] leading-tight font-mono font-bold tabular-nums text-[#e2e8f0]">
                            {Number.isFinite(asymmetryScore) ? asymmetryScore.toFixed(4) : ''}
                          </span>
                        </div>
                        <div className="text-[11px] font-mono text-[#94a3b8] leading-relaxed">
                          {asymmetryScore > 0.05
                            ? 'Country A has higher exposure'
                            : asymmetryScore < -0.05
                              ? 'Country B has higher exposure'
                              : 'Balanced dependency'}
                        </div>
                        <div className="flex justify-between items-center gap-4 h-5">
                          <span className="text-[13px] leading-tight font-mono text-[#94a3b8]">Supply Chain Risk</span>
                          <span
                            className="text-[14px] leading-tight font-mono font-bold tabular-nums"
                            style={{ color: scRiskColor }}
                          >
                            {scRisk}
                          </span>
                        </div>
                      </div>
                    </div>
                  </>
                ) : (
                  <>
                    <div>
                      <div className="text-[13px] tracking-[0.15em] uppercase font-mono font-semibold text-[#94a3b8] mb-2.5">Economic Constraints</div>
                      <div className="flex flex-col gap-1">
                        <div className="text-[13px] leading-tight font-mono text-[#ef4444] h-5 flex items-center">
                          <span className="mr-2">●</span>
                          {getSanctionsConstraint()}
                        </div>
                        {isSanctionedPair && sanctionedTriggers.length > 0 && (
                          <div className="text-[12px] font-mono text-[#fca5a5]">
                            Sanctions flag: {sanctionedTriggers.join(', ')}
                          </div>
                        )}
                      </div>
                    </div>

                    <div className="border-t border-[rgba(255,255,255,0.06)] mt-3.5 pt-3.5">
                      <div className="text-[13px] tracking-[0.15em] uppercase font-mono font-semibold text-[#94a3b8] mb-2.5">Trade Isolation Indicators</div>
                      <div className="flex flex-col gap-1">
                        <div className="flex justify-between items-center gap-4 h-5">
                          <span className="text-[13px] leading-tight font-mono text-[#94a3b8]">Banking Access</span>
                          <span
                            className="text-[14px] leading-tight font-mono font-bold tabular-nums"
                            style={{ color: isSanctionedPair ? '#ef4444' : '#00d4aa' }}
                          >
                            {isSanctionedPair ? 'RESTRICTED' : 'OPEN'}
                          </span>
                        </div>
                        <div className="flex justify-between items-center gap-4 h-5">
                          <span className="text-[13px] leading-tight font-mono text-[#94a3b8]">Swift Access</span>
                          <span
                            className="text-[14px] leading-tight font-mono font-bold tabular-nums"
                            style={{ color: isSwiftBlocked ? '#ef4444' : '#00d4aa' }}
                          >
                            {isSwiftBlocked ? 'BLOCKED' : 'ACTIVE'}
                          </span>
                        </div>
                        <div className="flex justify-between items-center gap-4 h-5">
                          <span className="text-[13px] leading-tight font-mono text-[#94a3b8]">Export Controls</span>
                          <span
                            className="text-[14px] leading-tight font-mono font-bold tabular-nums"
                            style={{ color: isSanctionedPair ? '#ef4444' : '#00d4aa' }}
                          >
                            {isSanctionedPair ? 'ACTIVE' : 'INACTIVE'}
                          </span>
                        </div>
                        <div className="flex justify-between items-center gap-4 h-5">
                          <span className="text-[13px] leading-tight font-mono text-[#94a3b8]">Investment Flow</span>
                          <span
                            className="text-[14px] leading-tight font-mono font-bold tabular-nums"
                            style={{ color: isSanctionedPair ? '#ef4444' : '#00d4aa' }}
                          >
                            {isSanctionedPair ? 'FROZEN' : 'ACTIVE'}
                          </span>
                        </div>
                      </div>
                    </div>

                    <div className="border-t border-[rgba(255,255,255,0.06)] mt-3.5 pt-3.5">
                      <div className="text-[13px] tracking-[0.15em] uppercase font-mono font-semibold text-[#94a3b8] mb-2.5">Strategic Consequence</div>
                      <div className="text-[12px] font-mono text-[#94a3b8] leading-relaxed">
                        Economic isolation prevents conventional leverage mechanisms. Coercive options are limited to secondary sanctions and third-party pressure rather than direct trade tools.
                      </div>
                    </div>
                  </>
                )}
              </div>
            </div>
          </div>

          {/* Card 4: Sentiment */}
          <div
            className="border border-[rgba(255,255,255,0.06)] bg-[rgba(0,0,0,0.25)] mb-2 cursor-pointer transition-all duration-300 hover:bg-[rgba(255,255,255,0.03)]"
            style={{
              borderLeftWidth: 2,
              borderLeftColor: expandedCard === 'sentiment' ? '#00d4aa' : 'rgba(255,255,255,0.06)'
            }}
          >
            <div onClick={() => toggleCard('sentiment')} className="p-3 flex items-start justify-between gap-3">
              <div className="flex flex-col">
                <span className="tracking-widest uppercase text-[13px] text-[#8b91a0] mb-1 font-mono font-semibold">Sentiment</span>
                <span className="text-[10px] font-mono text-[#94a3b8]/50">NewsAPI · ML Sentiment</span>
                <div className="mt-2">
                  {sentimentLoading
                    ? renderSkeleton('66%', '24px')
                    : overall_sentiment !== undefined
                      ? (
                        <span
                          className="font-mono font-bold text-[28px]"
                          style={{
                            color: overall_sentiment > 0.2 ? '#00d4aa' : overall_sentiment < -0.2 ? '#ef4444' : '#f59e0b'
                          }}
                        >
                          {formatSentiment(overall_sentiment)}
                        </span>
                      )
                      : sentimentFallback
                        ? <span className="text-[12px] font-mono text-[#94a3b8]">Insufficient sentiment coverage</span>
                        : <div className="h-[24px]" />}
                </div>
                <div className="mt-1">
                  {sentimentLoading
                    ? renderSkeleton('52%', '10px')
                    : overall_sentiment !== undefined
                      ? <span className="text-[11px] font-mono" style={{ color: dominantColor }}>{`Dominant: ${dominantLabel}`}</span>
                      : sentimentFallback
                        ? <div className="h-[10px]" />
                        : <div className="h-[10px]" />}
                </div>
              </div>
              <span
                className="text-[#94a3b8] text-xs"
                style={{
                  transform: expandedCard === 'sentiment' ? 'rotate(180deg)' : 'rotate(0deg)',
                  transition: 'transform 0.3s ease',
                  display: 'inline-block'
                }}
              >
                ▼
              </span>
            </div>
            <div
              style={{
                maxHeight: expandedCard === 'sentiment' ? '520px' : '0',
                overflow: 'hidden',
                opacity: expandedCard === 'sentiment' ? 1 : 0,
                transition: 'max-height 0.35s ease, opacity 0.25s ease'
              }}
            >
              <div className="px-3 pb-3 pt-0">
                <div>
                  <div className="text-[13px] tracking-[0.15em] uppercase font-mono font-semibold text-[#94a3b8] mb-2.5">Domain Breakdown</div>
                  <div className="flex flex-col gap-1">
                    {sentimentLoading ? (
                      <div className="flex flex-col gap-2">
                        {renderSkeleton('82%', '10px')}
                        {renderSkeleton('68%', '10px')}
                        {renderSkeleton('76%', '10px')}
                      </div>
                    ) : (
                      ['economic', 'military', 'diplomatic'].map((domain) => {
                        const score = getDomainValue(sentimentDomainEntries, domain);
                        const barWidth = (val) => {
                          const pct = Math.min(100, Math.abs(parseFloat(val) || 0) * 100);
                          return `${pct}%`;
                        };
                        const sentimentLabel = (val) => {
                          const v = parseFloat(val) || 0;
                          if (v >= 0.10) return 'POSITIVE';
                          if (v >= 0.05) return 'NEUTRAL+';
                          if (v >= -0.05) return 'NEUTRAL';
                          if (v >= -0.10) return 'NEUTRAL-';
                          if (v >= -0.20) return 'MILD NEG';
                          if (v >= -0.35) return 'MODERATE NEG';
                          return 'STRONG NEG';
                        };
                        const barColor = score >= 0 ? '#00d4aa' : '#ef4444';
                        return (
                          <div key={domain} className="flex justify-between items-center gap-4 h-5">
                            <span className="text-[13px] leading-tight font-mono text-[#94a3b8]">{domain.toUpperCase()}</span>
                            <div className="flex items-center gap-2">
                              <span className="text-[13px] leading-tight font-mono font-bold tabular-nums text-[#e2e8f0]">
                                {(score >= 0 ? '+' : '') + score.toFixed(3)}
                              </span>
                              <span className="text-[10px] font-mono ml-1" style={{ color: barColor }}>{sentimentLabel(score)}</span>
                              <div className="w-[70px] h-[3px] bg-[rgba(255,255,255,0.1)] rounded-full overflow-hidden flex">
                                <div style={{ width: barWidth(score), backgroundColor: barColor, height: '3px' }} />
                              </div>
                            </div>
                          </div>
                        );
                      })
                    )}
                  </div>
                </div>

                <div className="border-t border-[rgba(255,255,255,0.06)] mt-3.5 pt-3.5">
                  <div className="text-[13px] tracking-[0.15em] uppercase font-mono font-semibold text-[#94a3b8] mb-2.5">Coverage Analysis</div>
                  <div className="flex flex-col gap-1">
                    <div className="flex justify-between items-center gap-4 h-5">
                      <span className="text-[13px] leading-tight font-mono text-[#94a3b8]">Articles Analysed</span>
                      {sentimentLoading
                        ? renderSkeleton('60px', '12px')
                        : <span className="text-[14px] leading-tight font-mono font-bold tabular-nums text-[#e2e8f0]">{articleCount}</span>}
                    </div>
                    <div className="flex justify-between items-center gap-4 h-5">
                      <span className="text-[13px] leading-tight font-mono text-[#94a3b8]">Model</span>
                      <span className="text-[14px] leading-tight font-mono font-bold tabular-nums text-[#e2e8f0]">XLM-RoBERTa · 100 languages</span>
                    </div>
                    <div className="flex justify-between items-center gap-4 h-5">
                      <span className="text-[13px] leading-tight font-mono text-[#94a3b8]">Sentiment Velocity</span>
                      {sentimentLoading
                        ? renderSkeleton('72px', '12px')
                        : <span className="text-[14px] leading-tight font-mono font-bold tabular-nums" style={{ color: sentimentVelocityColor }}>
                            {sentimentVelocityDisplay}
                          </span>}
                    </div>
                    <div className="text-[11px] font-mono text-[#94a3b8] leading-relaxed">7-day vs 30-day baseline</div>
                    <div className="flex justify-between items-center gap-4 h-5">
                      <span className="text-[13px] leading-tight font-mono text-[#94a3b8]">Coverage Quality</span>
                      {sentimentLoading
                        ? renderSkeleton('54px', '12px')
                        : <span className="text-[14px] leading-tight font-mono font-bold tabular-nums text-[#e2e8f0]">
                            {articleCount > 80 ? 'HIGH' : articleCount > 40 ? 'MEDIUM' : 'LOW'}
                          </span>}
                    </div>
                  </div>
                </div>

                <div className="border-t border-[rgba(255,255,255,0.06)] mt-3.5 pt-3.5">
                  <div className="text-[13px] tracking-[0.15em] uppercase font-mono font-semibold text-[#94a3b8] mb-2.5">Top Topics</div>
                  {sentimentLoading ? (
                    <div className="flex flex-col gap-2">
                      {renderSkeleton('86%', '10px')}
                      {renderSkeleton('70%', '10px')}
                      {renderSkeleton('78%', '10px')}
                    </div>
                  ) : sentimentTopicSalience.length > 0 ? (
                    <div className="flex flex-col gap-1">
                      {sentimentTopicSalience.slice(0, 4).map((topic) => (
                        <div
                          key={topic?.topic || topic?.name || JSON.stringify(topic)}
                          className="grid grid-cols-[minmax(0,1fr)_auto_auto] items-center gap-3"
                        >
                          <span className="text-[13px] leading-snug font-mono text-[#94a3b8]">
                            {topic?.topic || topic?.name || 'Topic'}
                          </span>
                          <span className="text-[13px] leading-snug text-right font-mono font-bold tabular-nums text-[#e2e8f0]">
                            {Number.isFinite(topic?.salience)
                              ? `${(topic.salience * 100).toFixed(0)}%`
                              : ''}
                          </span>
                          <span
                            className="text-[13px] leading-snug text-right font-mono font-bold tabular-nums"
                            style={{ color: Number(topic?.sentiment) >= 0 ? '#00d4aa' : '#ef4444' }}
                          >
                            {Number.isFinite(topic?.sentiment)
                              ? `${topic.sentiment >= 0 ? '+' : ''}${Number(topic.sentiment).toFixed(2)}`
                              : ''}
                          </span>
                        </div>
                      ))}
                    </div>
                  ) : (
                    <div className="h-[12px]" />
                  )}
                </div>
              </div>
            </div>
          </div>
        </div>

        {/* SECTION 1: RELATIONSHIP SNAPSHOT */}
        <div className="bg-[#0f1118] border border-[#2a2b30] border-t-2 rounded-[8px] p-4 flex flex-col mt-1" style={{borderTopColor: '#2a2b30'}}>
          <span className="text-[13px] tracking-widest uppercase font-mono text-[#94a3b8] mb-2.5">RELATIONSHIP SNAPSHOT</span>
          <div className="grid grid-cols-2 gap-3">
            <div className="bg-[rgba(0,0,0,0.25)] border border-[rgba(255,255,255,0.06)] rounded-[6px] p-[10px] flex flex-col">
              <span className="text-[13px] tracking-widest uppercase font-mono text-[#94a3b8] mb-1">ALIGNMENT DRIFT</span>
              {unLoading
                ? renderSkeleton('80%', '16px')
                : <span className="text-[19px] font-bold font-mono" style={{ color: alignTrendColor }}>
                    {trendText}
                  </span>}
              <span className="text-[9px] font-mono text-[#94a3b8]/60 mt-1">5-year change</span>
            </div>

            <div className="bg-[rgba(0,0,0,0.25)] border border-[rgba(255,255,255,0.06)] rounded-[6px] p-[10px] flex flex-col">
              <span className="text-[13px] tracking-widest uppercase font-mono text-[#94a3b8] mb-1">SENTIMENT SHIFT</span>
              {sentimentLoading
                ? renderSkeleton('76%', '16px')
                : <span className="text-[19px] font-bold font-mono" style={{ color: sentimentVelocityColor }}>
                    {sentimentVelocityDisplay}
                  </span>}
              <span className="text-[9px] font-mono text-[#94a3b8]/60 mt-1">7-day vs 30-day</span>
            </div>

            <div className="bg-[rgba(0,0,0,0.25)] border border-[rgba(255,255,255,0.06)] rounded-[6px] p-[10px] flex flex-col">
              <span className="text-[13px] tracking-widest uppercase font-mono text-[#94a3b8] mb-1">MEDIA COVERAGE</span>
              {sentimentLoading
                ? renderSkeleton('72%', '16px')
                : mediaCoverageFallback
                  ? <span className="text-[12px] font-mono text-[#94a3b8]">No significant media coverage detected</span>
                  : <span className="text-[19px] font-bold font-mono" style={{ color: articleCountColor }}>
                      {articleCountDisplay}
                    </span>}
              <span className="text-[9px] font-mono text-[#94a3b8]/60 mt-1">NewsAPI · 30 days</span>
            </div>

            <div className="bg-[rgba(0,0,0,0.25)] border border-[rgba(255,255,255,0.06)] rounded-[6px] p-[10px] flex flex-col">
              <span className="text-[13px] tracking-widest uppercase font-mono text-[#94a3b8] mb-1">DATA QUALITY</span>
              {dataQualityLoading
                ? renderSkeleton('68%', '16px')
                : dataQualityFallback
                  ? <span className="text-[12px] font-mono text-[#94a3b8]">Low source confidence</span>
                  : <span className="text-[19px] font-bold font-mono" style={{ color: dataQualityColor }}>
                      {dataQualityDisplay}
                    </span>}
              {dataQualityLoading
                ? <div className="mt-1">{renderSkeleton('62%', '8px')}</div>
                : <span className="text-[9px] font-mono text-[#94a3b8]/60 mt-1">{failedAgentsDisplay}</span>}
            </div>
          </div>
        </div>

        {/* SECTION 2: RISK SCORECARD */}
        <div className="bg-[#0f1118] border border-[#2a2b30] border-t-2 rounded-[8px] p-4 flex flex-col mt-1" style={{borderTopColor: '#2a2b30'}}>
          <span className="tracking-widest uppercase text-[13px] text-[#8b91a0] mb-2.5 font-mono font-semibold">Risk Indicators</span>
          <div className="grid grid-cols-2 gap-2">
            <div className="flex flex-col p-2 bg-[rgba(0,0,0,0.3)] border border-[rgba(255,255,255,0.06)] rounded-[6px]">
              <span className="text-[13px] text-[#64748b] font-mono uppercase mb-1">Conflict Trend</span>
              {gdeltLoading
                ? renderSkeleton('70%', '10px')
                : gdeltTrendUnavailable
                  ? <span className="text-[13px] font-mono font-bold uppercase truncate text-[#94a3b8]">UNAVAILABLE</span>
                  : trendDisplay
                    ? <span className="text-[13px] font-mono font-bold uppercase truncate" style={{ color: trendColor }}>
                        {trendDisplay}
                      </span>
                    : <span className="text-[13px] font-mono font-bold uppercase truncate text-[#94a3b8]">UNAVAILABLE</span>}
            </div>
            
            <div className="flex flex-col p-2 bg-[rgba(0,0,0,0.3)] border border-[rgba(255,255,255,0.06)] rounded-[6px]">
              <span className="text-[13px] text-[#64748b] font-mono uppercase mb-1">Leverage</span>
              {tradeLoading
                ? renderSkeleton('64%', '10px')
                : leverageDisplay
                  ? <span className="text-[13px] font-mono font-bold uppercase truncate" style={{ color: leverageColor }}>{leverageDisplay}</span>
                  : <span className="text-[11px] font-mono text-[#94a3b8]">No leverage signal</span>}
            </div>

            <div className="flex flex-col p-2 bg-[rgba(0,0,0,0.3)] border border-[rgba(255,255,255,0.06)] rounded-[6px]">
              <span className="text-[13px] text-[#64748b] font-mono uppercase mb-1">Articles Analysed</span>
              {sentimentLoading
                ? renderSkeleton('58%', '10px')
                : Number.isFinite(articleCount)
                  ? <span className="text-[13px] text-[#e2e8f0] font-mono font-bold truncate">{articleCount}</span>
                  : <div className="h-[10px]" />}
            </div>

            <div className="flex flex-col p-2 bg-[rgba(0,0,0,0.3)] border border-[rgba(255,255,255,0.06)] rounded-[6px]">
              <span className="text-[13px] text-[#64748b] font-mono uppercase mb-1">Data Year</span>
              {tradeLoading
                ? renderSkeleton('52%', '10px')
                : dataYearDisplay
                  ? <span className="text-[13px] font-mono font-bold truncate text-[#e2e8f0]">{dataYearDisplay}</span>
                  : <span className="text-[11px] font-mono text-[#94a3b8]">No data year reported</span>}
            </div>
          </div>
        </div>

      </div>
    </aside>
  );
};

LeftSidebar.propTypes = {
  finalBrief: PropTypes.object,
  agentStatuses: PropTypes.object,
  countryA: PropTypes.string,
  countryB: PropTypes.string,
};

export default LeftSidebar;
