import { useState, useEffect, useRef, useMemo } from 'react'
import { useWebSocket } from './hooks/useWebSocket'
import LeftSidebar from './components/LeftSidebar'
import AgentTracePanel from './components/AgentTracePanel'
import RiskBriefViewer from './components/RiskBriefViewer'
import Globe from './components/Globe'
import LandingOverlay from './components/LandingOverlay'
import SystemStatusBar from './components/SystemStatusBar'
import { WS_URL } from './constants'

function App() {
  const [countryBaselines, setCountryBaselines] = useState([]);
  const [selectedCountry, setSelectedCountry] = useState(null);
  const [countryA, setCountryA] = useState('');
  const [countryB, setCountryB] = useState('');
  const [showOverlay, setShowOverlay] = useState(true);
  const [briefAnimating, setBriefAnimating] = useState(false);
  const [layoutState, setLayoutState] = useState('idle'); // idle, loading, results
  const [analysisComplete, setAnalysisComplete] = useState(false);
  const [revealedSections, setRevealedSections] = useState(0);
  const prevFinalBrief = useRef(null);

  const {
    startAnalysis,
    reset,
    connectionStatus,
    agentStatuses,
    consoleEvents,
    finalBrief,
    stabilityScore,
    error,
  } = useWebSocket(WS_URL)

  useEffect(() => {
    if (connectionStatus === 'complete') {
      setAnalysisComplete(true);
    }
  }, [connectionStatus]);

  const handleReset = () => {
    reset();
    setAnalysisComplete(false);
  };

  const handleCountrySubmit = (nextCountryA, nextCountryB) => {
    setCountryA(nextCountryA);
    setCountryB(nextCountryB);
    startAnalysis(nextCountryA, nextCountryB);
  };

  useEffect(() => {
    fetch('/data/country_baselines.json')
      .then(res => res.json())
      .then(data => {
        setCountryBaselines(data);
      });
  }, []);

// Trigger brief slide-in animation when finalBrief transitions from null to value
  useEffect(() => {
    if (finalBrief && !prevFinalBrief.current) {
      setBriefAnimating(true);
      setLayoutState('results');
    } else if (!finalBrief && (countryA || countryB)) {
      setLayoutState('loading');
    } else if (!finalBrief && !countryA && !countryB) {
      setLayoutState('idle');
    }
    prevFinalBrief.current = finalBrief;
  }, [finalBrief, countryA, countryB]);

  const handleCountryClick = (countryName) => {
    // Dismiss overlay if still showing
    if (showOverlay) {
      setShowOverlay(false);
    }

    const name = countryName.toUpperCase();
    if (!countryA) {
      setCountryA(name);
    } else if (!countryB && name !== countryA) {
      setCountryB(name);
    } else {
      setCountryA(name);
      setCountryB('');
    }
  };

  const handleOverlayDismiss = () => {
    setShowOverlay(false);
  };

  const activeRelationship = useMemo(() => (
    finalBrief?.stability_score != null && finalBrief.country_b
      ? {
          countryA: finalBrief.country_a,
          countryB: finalBrief.country_b,
          // colour by the classification, which follows any analyst adjustment
          stabilityScore: finalBrief.adjusted_score ?? finalBrief.stability_score,
        }
      : null
  ), [finalBrief]);
  const anyAgentComplete = Object.values(agentStatuses || {})
    .some(a => a?.status === 'complete');
  const showLeftPanel = (connectionStatus === 'connected' && anyAgentComplete) || finalBrief !== null;

  useEffect(() => {
    if (!finalBrief) {
      setRevealedSections(0);
      return;
    }

    setRevealedSections(1);
    const t1 = setTimeout(() => setRevealedSections(2), 300);
    const t2 = setTimeout(() => setRevealedSections(3), 600);
    const t3 = setTimeout(() => setRevealedSections(4), 900);
    const t4 = setTimeout(() => setRevealedSections(5), 1200);

    return () => {
      clearTimeout(t1);
      clearTimeout(t2);
      clearTimeout(t3);
      clearTimeout(t4);
    };
  }, [finalBrief]);

  return (
    <div className="w-screen h-screen bg-[#050510] overflow-hidden flex flex-col font-['Space_Grotesk'] text-[#e2e8f0]">

      {/* MAIN CONTENT AREA */}
      <div className="flex flex-1 overflow-hidden">
        {/* LEFT PANEL */}
        <div
          className="flex flex-col overflow-hidden h-full z-30 transition-all duration-700 ease-in-out bg-[#0a0c10]/95 backdrop-blur-2xl border-r border-[#2a2b30] shadow-[10px_0_30px_rgba(0,0,0,0.5)]"
          style={{ width: showLeftPanel ? '400px' : '0%' }}
        >
          <LeftSidebar
            finalBrief={finalBrief}
            agentStatuses={agentStatuses}
          />
        </div>

        {/* CENTER AREA (Globe) */}
        <div className="flex-1 relative overflow-hidden flex items-center justify-center transition-all duration-700 ease-in-out">
          <div className="absolute inset-0 transition-transform duration-700 ease-in-out">
            <Globe
              countryBaselines={countryBaselines}
              activeRelationship={activeRelationship}
              onCountryClick={handleCountryClick}
              queryResult={finalBrief}
              analysisComplete={analysisComplete}
            />
          </div>
        </div>

        {/* RIGHT PANEL */}
        <div
          className="flex flex-col pointer-events-auto bg-[#0a0c10]/95 backdrop-blur-2xl border-l border-[#2a2b30] shadow-[-10px_0_30px_rgba(0,0,0,0.5)] z-30 transition-all duration-700 ease-in-out h-full"
          style={{ width: '35%' }}
        >
          {/* Dynamic Panel Content Container */}
          <div className="flex flex-col flex-1 overflow-hidden">
            {/* Agent trace panel — top section */}
            <AgentTracePanel
              agentStatuses={agentStatuses}
              consoleEvents={consoleEvents}
              connectionStatus={connectionStatus}
              hasBrief={Boolean(finalBrief)}
              onCountrySubmit={handleCountrySubmit}
              countryA={countryA}
              countryB={countryB}
              setCountryA={setCountryA}
              setCountryB={setCountryB}
            />

            {/* Risk brief — scrollable below agent panel, with slide-in animation */}
            {finalBrief && (
              <div
                className={`flex-1 overflow-y-auto ${briefAnimating ? 'brief-slide-in' : ''}`}
                onAnimationEnd={() => setBriefAnimating(false)}
              >
                <RiskBriefViewer
                  brief={finalBrief}
                  agentStatuses={agentStatuses}
                  revealedSections={revealedSections}
                />
              </div>
            )}

            {/* Error state */}
            {error && (
              <div className="p-4 m-4 bg-[#2a0e0e] border border-[#7f1d1d] text-[#ef4444] text-xs font-mono rounded-[8px]">
                {error}
              </div>
            )}
          </div>
        </div>
      </div>

      {/* System Status Bar - Now part of flex column */}
      <SystemStatusBar
        countryCount={countryBaselines.length || 30}
        agentCount={4}
      />

      {/* Landing Overlay — sits above everything */}
      {showOverlay && (
        <LandingOverlay onDismiss={handleOverlayDismiss} />
      )}
    </div>
  )
}

export default App
