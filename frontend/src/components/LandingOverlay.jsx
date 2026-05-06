import React, { useState, useCallback } from 'react';

const LandingOverlay = ({ onDismiss }) => {
  const [fading, setFading] = useState(false);

  const handleClick = useCallback(() => {
    if (fading) return;
    setFading(true);
  }, [fading]);

  const handleTransitionEnd = useCallback(() => {
    if (fading) {
      onDismiss();
    }
  }, [fading, onDismiss]);

  return (
    <div
      id="landing-overlay"
      onClick={handleClick}
      onTransitionEnd={handleTransitionEnd}
      style={{
        position: 'fixed',
        inset: 0,
        zIndex: 50,
        cursor: 'pointer',
        opacity: fading ? 0 : 1,
        transition: 'opacity 600ms ease-out',
        userSelect: 'none',
      }}
    >
      {/* Base Overlay Background & Blur */}
      <div style={{
        position: 'absolute',
        inset: 0,
        background: 'linear-gradient(to right, rgba(5, 5, 16, 0.60) 0%, rgba(5, 5, 16, 0.70) 40%, rgba(5, 5, 16, 0.85) 65%, rgba(5, 5, 16, 0.95) 100%)',
        backdropFilter: 'blur(2px)',
        WebkitBackdropFilter: 'blur(2px)',
        zIndex: 0,
      }} />

      {/* Progressive Cinematic Blur for Right Side */}
      <div style={{
        position: 'absolute',
        inset: 0,
        backdropFilter: 'blur(8px)',
        WebkitBackdropFilter: 'blur(8px)',
        maskImage: 'linear-gradient(to right, rgba(0,0,0,0) 0%, rgba(0,0,0,0.1) 40%, rgba(0,0,0,0.7) 65%, rgba(0,0,0,1) 100%)',
        WebkitMaskImage: 'linear-gradient(to right, rgba(0,0,0,0) 0%, rgba(0,0,0,0.1) 40%, rgba(0,0,0,0.7) 65%, rgba(0,0,0,1) 100%)',
        zIndex: 0,
      }} />

      {/* Content Container - Shifted Right */}
      <div style={{
        position: 'absolute',
        left: '50%',
        top: '50%',
        transform: 'translate(-50%, -50%)',
        display: 'flex',
        flexDirection: 'column',
        alignItems: 'center',
        gap: '0px',
        width: '100%',
        maxWidth: '800px',
        padding: '0 32px',
        zIndex: 1,
      }}>
        
        {/* Live system status indicator */}
        <div style={{
          display: 'flex',
          alignItems: 'center',
          gap: '12px',
          fontFamily: "'JetBrains Mono', 'SF Mono', 'Fira Code', monospace",
          fontSize: '10px',
          letterSpacing: '2px',
          color: '#64748b',
          textTransform: 'uppercase',
          marginBottom: '24px',
        }}>
          <div style={{ display: 'flex', gap: '5px' }}>
            <div style={{ width: '6px', height: '6px', borderRadius: '50%', backgroundColor: '#00d4aa', animation: 'statusPulse 2s infinite' }} />
            <div style={{ width: '6px', height: '6px', borderRadius: '50%', border: '1px solid rgba(255,255,255,0.2)' }} />
            <div style={{ width: '6px', height: '6px', borderRadius: '50%', border: '1px solid rgba(255,255,255,0.2)' }} />
          </div>
          <span style={{ color: '#00d4aa' }}>4 AGENTS ONLINE</span>
          <span style={{ color: 'rgba(255,255,255,0.2)' }}>•</span>
          <span>GDELT LIVE · 15M CYCLE</span>
        </div>

        {/* Title Block with Separators */}
        <div style={{ width: '160px', height: '1px', background: 'linear-gradient(90deg, transparent, rgba(255, 255, 255, 0.2), transparent)', marginBottom: '28px' }} />
        
        <h1 style={{
          fontFamily: "'Space Grotesk', sans-serif",
          fontSize: '52px',
          fontWeight: 700,
          letterSpacing: '10px',
          color: '#e2e8f0',
          textTransform: 'uppercase',
          textAlign: 'center',
          lineHeight: 1.15,
          margin: '0 0 28px 0',
        }}>
          Global Stability<br />Monitor
        </h1>

        <div style={{ width: '160px', height: '1px', background: 'linear-gradient(90deg, transparent, rgba(255, 255, 255, 0.2), transparent)', marginBottom: '40px' }} />

        {/* Structured Narrative */}
        <div style={{ textAlign: 'center', marginBottom: '56px', display: 'flex', flexDirection: 'column', gap: '20px' }}>
          <p style={{
            fontFamily: "'Space Grotesk', sans-serif",
            fontSize: '16px',
            color: '#e2e8f0',
            fontWeight: 500,
            letterSpacing: '0.5px',
            margin: 0,
          }}>
            Quantifying geopolitical volatility through multi-agent synthesis.
          </p>
          <p style={{
            fontFamily: "'Space Grotesk', sans-serif",
            fontSize: '13px',
            color: '#94a3b8',
            lineHeight: 1.8,
            maxWidth: '680px',
            margin: '0 auto',
          }}>
            Continuous analysis across four structural dimensions: conflict intensity extrapolated from live global news streams, diplomatic alignment derived from UN voting history, economic leverage surfaced through bilateral trade flows, and geopolitical sentiment processed via multilingual NLP.
          </p>
          <p style={{
            fontFamily: "'Space Grotesk', sans-serif",
            fontSize: '12px',
            color: '#64748b',
            fontStyle: 'italic',
            margin: 0,
          }}>
            Four autonomous agents. Continuous evaluation. Real-time intelligence.
          </p>
        </div>

        {/* Call to Action Container */}
        <div 
          className="overlay-pulse-refined"
          style={{
            border: '1px solid rgba(0, 212, 170, 0.25)',
            backgroundColor: 'rgba(0, 212, 170, 0.05)',
            padding: '14px 28px',
            marginBottom: '36px',
            display: 'inline-flex'
          }}
        >
          <span style={{
            fontFamily: "'JetBrains Mono', 'SF Mono', 'Fira Code', monospace",
            fontSize: '12px',
            letterSpacing: '3px',
            color: 'rgba(0, 212, 170, 0.85)',
            textTransform: 'uppercase',
            fontWeight: 500,
          }}>
            [ Click anywhere to initialize ]
          </span>
        </div>

        {/* Informational Metric Pills */}
        <div style={{
          display: 'flex',
          justifyContent: 'center',
          gap: '16px',
        }}>
          <div style={{ border: '1px solid rgba(255,255,255,0.15)', padding: '6px 14px', borderRadius: '16px', fontFamily: "'JetBrains Mono', monospace", fontSize: '10px', color: '#64748b', textTransform: 'uppercase', letterSpacing: '1px' }}>
            30 NATIONS INDEXED
          </div>
          <div style={{ border: '1px solid rgba(255,255,255,0.15)', padding: '6px 14px', borderRadius: '16px', fontFamily: "'JetBrains Mono', monospace", fontSize: '10px', color: '#64748b', textTransform: 'uppercase', letterSpacing: '1px' }}>
            GDELT & UN COMTRADE
          </div>
          <div style={{ border: '1px solid rgba(255,255,255,0.15)', padding: '6px 14px', borderRadius: '16px', fontFamily: "'JetBrains Mono', monospace", fontSize: '10px', color: '#64748b', textTransform: 'uppercase', letterSpacing: '1px' }}>
            XLM-ROBERTA NLP
          </div>
        </div>

      </div>

      {/* Bottom Classification Disclaimer */}
      <div style={{
        position: 'absolute',
        bottom: '24px',
        left: 0,
        right: 0,
        textAlign: 'center',
        fontFamily: "'JetBrains Mono', monospace",
        fontSize: '9px',
        color: 'rgba(255, 255, 255, 0.25)',
        letterSpacing: '2px',
        textTransform: 'uppercase',
        zIndex: 1,
      }}>
        UNCLASSIFIED // PUBLIC INTELLIGENCE FEED // NO RESTRICTED DATA
      </div>
    </div>
  );
};

export default LandingOverlay;
