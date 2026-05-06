import { useEffect, useRef } from 'react';

const AGENT_DISPLAY_NAMES = {
  gdelt_monitor: 'GDELT Monitor',
  un_voting: 'UN Voting',
  trade_analyser: 'Trade Analysis',
  sentiment_analyser: 'Sentiment Analysis',
    orchestrator: 'Orchestrator',
};

const AGENT_ICONS = {
  gdelt_monitor: <svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2"><circle cx="12" cy="12" r="3"/><path d="M12 2a10 10 0 0 1 0 20"/><path d="M12 6a6 6 0 0 1 0 12"/></svg>,
  un_voting: <svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2"><rect x="3" y="3" width="18" height="18"/><path d="M9 12l2 2 4-4"/><path d="M3 8h18M3 16h18"/></svg>,
  trade_analyser: <svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2"><path d="M3 20h18M5 20V10m4 10V4m4 16v-7m4 7v-3"/></svg>,
  sentiment_analyser: <svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2"><circle cx="12" cy="12" r="10"/><path d="M12 8v4m0 4h.01"/></svg>,
};

const STATUS_COLORS = {
  idle: 'bg-[#64748b]',
  running: 'bg-[#3b82f6]',
  complete: 'bg-[#22c55e]',
  error: 'bg-[#ef4444]',
};

const STATUS_BORDER_GLOW = {
    running: 'border-l-2 border-[#3b82f6]',
    complete: 'border-l-2 border-[#22c55e]',
    error: 'border-l-2 border-[#ef4444]',
    idle: 'border-l-2 border-transparent'
};

const COUNTRY_INPUT_ALIASES = {
    'U.S.': 'USA',
    'U.S.A.': 'USA',
    'US': 'USA',
    'USA': 'USA',
    'UNITED STATES': 'USA',
    'UNITED STATES OF AMERICA': 'USA',
    'U.K.': 'UK',
    'UK': 'UK',
    'GREAT BRITAIN': 'UK',
    'UNITED KINGDOM': 'UK',
};

const normalizeCountryInput = (value) => {
    const normalized = value.trim().toUpperCase();
    return COUNTRY_INPUT_ALIASES[normalized] || normalized;
};


const QueryInput = ({ onCountrySubmit, connectionStatus, countryA, countryB, setCountryA, setCountryB }) => {
    const handleSubmit = (e) => {
        e.preventDefault();
        const normalizedA = normalizeCountryInput(countryA);
        const normalizedB = normalizeCountryInput(countryB);

        if (normalizedA && normalizedB) {
            onCountrySubmit(normalizedA, normalizedB);
        }
    };

    const isLoading = connectionStatus === 'connecting' || connectionStatus === 'connected';

    return (
        <form onSubmit={handleSubmit} className="p-5 border-b border-[#2a2b30] bg-[#050608]">
            <div className="flex space-x-3">
                <input
                    type="text"
                    value={countryA}
                    onChange={e => setCountryA(e.target.value)}
                    placeholder="e.g. INDIA"
                    disabled={isLoading}
                    className="flex-1 bg-[#0f1118] border border-[#2a2b30] rounded-[6px] text-xs font-mono text-[#e2e8f0] placeholder:text-[#64748b] px-3 py-2.5 focus:outline-none focus:border-[#3b82f6] transition-colors"
                />
                <input
                    type="text"
                    value={countryB}
                    onChange={e => setCountryB(e.target.value)}
                    placeholder="e.g. CHINA"
                    disabled={isLoading}
                    className="flex-1 bg-[#0f1118] border border-[#2a2b30] rounded-[6px] text-xs font-mono text-[#e2e8f0] placeholder:text-[#64748b] px-3 py-2.5 focus:outline-none focus:border-[#3b82f6] transition-colors"
                />
            </div>
            <button
                type="submit"
                disabled={isLoading || !countryA || !countryB}
                className="w-full mt-4 py-2.5 rounded-[6px] text-[11px] uppercase tracking-[0.2em] font-bold text-[#3b82f6] bg-[#3b82f6]/10 border border-[#3b82f6]/30 hover:bg-[#3b82f6] hover:text-[#050510] transition-all duration-200 disabled:opacity-40 disabled:cursor-not-allowed disabled:hover:bg-[#3b82f6]/10 disabled:hover:text-[#3b82f6]"
            >
                {isLoading ? 'INITIATING...' : 'ANALYSE'}
            </button>
        </form>
    );
};

const AgentCard = ({ agentName, status, message, elapsed }) => {
    const { status: statusType, message: statusMessage, elapsed: elapsedTime } = status;
    const glowClass = STATUS_BORDER_GLOW[statusType] || 'border-l-2 border-transparent';

    const shimmer = statusType === 'running' ? (
        <div className="absolute top-0 left-0 w-full h-full bg-gradient-to-r from-transparent via-[rgba(59,130,246,0.08)] to-transparent animate-[shimmer_2s_infinite]" />
    ) : null;

    return (
        <div className={`relative overflow-hidden bg-[#0f1118]/80 p-3.5 border-b border-[#2a2b30] ${glowClass} transition-all duration-300`}>
            {shimmer}
            <div className="flex items-center justify-between">
                <div className="flex items-center space-x-3">
                    <span className={`w-2 h-2 rounded-full ${STATUS_COLORS[statusType]} ${statusType === 'running' ? 'animate-pulse shadow-[0_0_8px_rgba(59,130,246,0.6)]' : ''}`}></span>
                    <div className="flex items-center gap-2">
                        <span className="text-[#8b91a0]">{AGENT_ICONS[agentName]}</span>
                        <span className="text-[11px] font-bold text-[#e2e8f0] tracking-wider uppercase font-mono">{AGENT_DISPLAY_NAMES[agentName]}</span>
                    </div>
                </div>
                {statusType === 'complete' && elapsedTime != null && (
                    <span className="text-[10px] font-mono text-[#8b91a0] font-semibold">{Number(elapsedTime).toFixed(1)}s</span>
                )}
            </div>
            <p className="mt-1.5 ml-5 text-[10px] font-mono text-[#64748b] truncate tracking-wide">{statusMessage || 'Awaiting initialization...'}</p>
        </div>
    );
};

const AgentTracePanel = ({ agentStatuses, consoleEvents, connectionStatus, onCountrySubmit, countryA, countryB, setCountryA, setCountryB, hasBrief }) => {
    const logContainerRef = useRef(null);

    useEffect(() => {
        if (logContainerRef.current) {
            logContainerRef.current.scrollTop = logContainerRef.current.scrollHeight;
        }
    }, [consoleEvents]);

    const STATUS_TEXT_COLOR = {
        idle: 'text-[#64748b]',
        running: 'text-[#e2e8f0]', // keeping log message bright when running
        complete: 'text-[#22c55e]',
        error: 'text-[#ef4444]',
    };

    const currentDate = new Date().toLocaleDateString('en-US', {
        weekday: 'long',
        month: 'long',
        day: 'numeric',
        year: 'numeric'
    });

    const getEmptyConsoleText = () => {
        if (connectionStatus === 'idle') return 'SYSTEM IDLE';
        if (connectionStatus === 'connecting' || connectionStatus === 'connected') return 'AWAITING LIVE AGENT OUTPUT...';
        if (connectionStatus === 'complete') return 'ANALYSIS COMPLETE — NO ADDITIONAL LOG EVENTS';
        if (connectionStatus === 'error') return 'CONNECTION ERROR — CHECK BACKEND STATUS';
        return 'WAITING FOR CONSOLE EVENTS...';
    };

    const isBriefMode = connectionStatus === 'complete' || hasBrief;

    return (
        <div className={`flex flex-col overflow-hidden transition-all duration-500 container-wrapper shrink-0 ${isBriefMode ? 'h-auto' : 'h-full'}`}>
            {/* Top Header */}
            <div className="flex flex-col p-6 pb-4 bg-[#050608] border-b border-[#2a2b30] pointer-events-auto">
                <div className="flex justify-between items-start">
                    <div>
                        <h1 className="text-xl font-bold tracking-[0.15em] text-white" style={{ fontFamily: "'Space Grotesk', sans-serif" }}>MERIDIAN</h1>
                        <p className="text-[10px] tracking-[0.2em] text-[#64748b] uppercase mt-1 font-bold font-mono">STRATEGIC INTELLIGENCE</p>
                    </div>
                    <div className="flex items-center gap-2 mt-2">
                        <span className="flex h-2 w-2 relative">
                        <span className="animate-ping absolute inline-flex h-full w-full rounded-full bg-green-400 opacity-75"></span>
                        <span className="relative inline-flex rounded-full h-2 w-2 bg-green-500"></span>
                        </span>
                        <span className="text-[10px] uppercase tracking-wider font-mono text-green-500 font-bold">Live</span>
                        <span className="text-[10px] text-[#94a3b8] font-mono ml-2 font-medium">{currentDate}</span>
                    </div>
                </div>
            </div>

            <QueryInput
                onCountrySubmit={onCountrySubmit}
                connectionStatus={connectionStatus}
                countryA={countryA}
                countryB={countryB}
                setCountryA={setCountryA}
                setCountryB={setCountryB}
            />

            {/* Agent Status Section */}
            {!isBriefMode && (
                <div className="flex-1 min-h-0 flex flex-col bg-[#050608]">
                    <div className="flex items-center px-4 py-2.5 bg-[#0a0c10] border-b border-[#2a2b30] sticky top-0 z-10">
                        <span className="w-1.5 h-1.5 rounded-full bg-[#3b82f6] animate-pulse mr-2"></span>
                        <h2 className="text-[10px] uppercase font-bold tracking-widest font-mono text-[#8b91a0]">System Monitors</h2>
                    </div>
                    <div className="flex flex-col flex-1 overflow-y-auto">
                        {Object.entries(agentStatuses).map(([name, status]) => (
                            <AgentCard key={name} agentName={name} status={status} />
                        ))}
                    </div>
                </div>
            )}

            {/* Live Log Feed Section */}
            <div className={`flex flex-col bg-[#050608] border-t border-[#2a2b30] overflow-hidden ${isBriefMode ? 'h-[220px]' : 'flex-1 min-h-0'}`}>
                <div className="flex items-center px-4 py-2.5 bg-[#0a0c10] border-b border-[#2a2b30] sticky top-0 z-10">
                    <span className="text-[10px] uppercase font-bold tracking-widest font-mono text-[#8b91a0]">Console Output</span>
                </div>
                <div ref={logContainerRef} className="overflow-y-auto flex-1 p-4 text-xs font-mono leading-relaxed space-y-1.5">
                    {consoleEvents.map((log, index) => (
                        <div key={`${log.timestamp}-${log.agent}-${index}`} className="flex flex-col sm:flex-row sm:items-start opacity-90 hover:opacity-100 transition-opacity">
                            <span className="text-[#64748b] mr-3 flex-shrink-0">{log.timestamp}</span>
                            <span className="flex-1 text-[#a5b4fc]">
                                <span className={`font-bold mr-2 ${log.type === 'agent_error' || log.type === 'error' ? 'text-[#ef4444]' : 'text-[#8b91a0]'}`}>[{AGENT_DISPLAY_NAMES[log.agent] || log.agent}]</span>
                                <span className={STATUS_TEXT_COLOR[log.type === 'agent_error' || log.type === 'error' ? 'error' : log.type === 'agent_complete' || log.type === 'brief_complete' ? 'complete' : 'running']}>
                                    {log.message || log.type}
                                </span>
                            </span>
                        </div>
                    ))}
                    {consoleEvents.length === 0 && (
                        <div className="text-center text-[#64748b] pt-6 font-mono tracking-widest">{getEmptyConsoleText()}</div>
                    )}
                </div>
            </div>
        </div>
    );
};

export default AgentTracePanel;
