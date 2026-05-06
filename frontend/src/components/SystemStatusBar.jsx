import React, { useState, useEffect } from 'react';

const SystemStatusBar = ({ countryCount = 30, agentCount = 4 }) => {
  const [timestamp, setTimestamp] = useState(getFormattedTime());

  useEffect(() => {
    const interval = setInterval(() => {
      setTimestamp(getFormattedTime());
    }, 60000);
    return () => clearInterval(interval);
  }, []);

  return (
    <div
      id="system-status-bar"
      style={{
        
        
        
        
        zIndex: 40,
        height: '32px',
        display: 'flex',
        alignItems: 'center',
        justifyContent: 'space-between',
        padding: '0 20px',
        backgroundColor: 'rgba(3, 3, 15, 0.95)',
        borderTop: '1px solid rgba(0, 212, 170, 0.12)',
        fontFamily: "'JetBrains Mono', 'SF Mono', 'Fira Code', monospace",
        fontSize: '10.5px',
        color: '#64748b',
        letterSpacing: '0.5px',
        userSelect: 'none',
      }}
    >
      {/* Left section */}
      <div style={{ display: 'flex', alignItems: 'center', gap: '16px' }}>
        {/* Online status */}
        <span style={{ display: 'flex', alignItems: 'center', gap: '6px' }}>
          <span style={{
            width: '6px',
            height: '6px',
            borderRadius: '50%',
            backgroundColor: '#00d4aa',
            boxShadow: '0 0 6px rgba(0, 212, 170, 0.5)',
            display: 'inline-block',
            animation: 'statusPulse 3s ease-in-out infinite',
          }} />
          <span style={{ color: '#00d4aa', fontWeight: 600 }}>SYS ONLINE</span>
        </span>

        <span style={{ color: 'rgba(100, 116, 139, 0.4)' }}>│</span>

        {/* Data sources */}
        <span>
          <span style={{ color: '#94a3b8' }}>GDELT</span>
          <span style={{ color: 'rgba(100, 116, 139, 0.4)', margin: '0 6px' }}>·</span>
          <span style={{ color: '#94a3b8' }}>UN COMTRADE</span>
          <span style={{ color: 'rgba(100, 116, 139, 0.4)', margin: '0 6px' }}>·</span>
          <span style={{ color: '#94a3b8' }}>XLM-RoBERTa</span>
        </span>
      </div>

      {/* Right section */}
      <div style={{ display: 'flex', alignItems: 'center', gap: '16px' }}>
        <span>
          <span style={{ color: '#64748b' }}>{countryCount} NATIONS INDEXED</span>
        </span>

        <span style={{ color: 'rgba(100, 116, 139, 0.4)' }}>│</span>

        <span>
          <span style={{ color: '#64748b' }}>LAST UPDATE: </span>
          <span style={{ color: '#94a3b8' }}>{timestamp}</span>
        </span>

        <span style={{ color: 'rgba(100, 116, 139, 0.4)' }}>│</span>

        <span>
          <span style={{ color: '#00d4aa', fontWeight: 600 }}>{agentCount}</span>
          <span style={{ color: '#64748b' }}> AGENTS ACTIVE</span>
        </span>
      </div>
    </div>
  );
};

function getFormattedTime() {
  const now = new Date();
  return now.toLocaleTimeString('en-US', {
    hour12: false,
    hour: '2-digit',
    minute: '2-digit',
  }) + ' UTC' + (now.getTimezoneOffset() <= 0 ? '+' : '-') + 
  String(Math.abs(Math.floor(now.getTimezoneOffset() / 60))).padStart(2, '0') + ':' +
  String(Math.abs(now.getTimezoneOffset() % 60)).padStart(2, '0');
}

export default SystemStatusBar;
