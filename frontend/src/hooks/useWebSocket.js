import { useState, useRef, useCallback, useEffect } from 'react';
import { AGENT_NAMES } from '../constants';

const initialAgentStatuses = AGENT_NAMES.reduce((acc, name) => {
  acc[name] = { status: 'idle', message: '', elapsed: 0, payload: null };
  return acc;
}, {});

/**
 * Custom hook to manage WebSocket connection for geopolitical analysis.
 * @param {string} url - The WebSocket URL to connect to.
 */
export const useWebSocket = (url) => {
  const [connectionStatus, setConnectionStatus] = useState('idle');
  const [agentStatuses, setAgentStatuses] = useState(initialAgentStatuses);
  const [consoleEvents, setConsoleEvents] = useState([]);
  const [finalBrief, setFinalBrief] = useState(null);
  const [stabilityScore, setStabilityScore] = useState(null);
  const [error, setError] = useState(null);

  const websocketRef = useRef(null);
  const isMounted = useRef(true);

  useEffect(() => {
    isMounted.current = true;
    return () => {
      isMounted.current = false;
      if (websocketRef.current) {
        websocketRef.current.close();
      }
    };
  }, []);

  const reset = useCallback(() => {
    if (websocketRef.current) {
      websocketRef.current.close();
      websocketRef.current = null;
    }
    if (isMounted.current) {
      setConnectionStatus('idle');
      setAgentStatuses(initialAgentStatuses);
      setConsoleEvents([]);
      setFinalBrief(null);
      setStabilityScore(null);
      setError(null);
    }
  }, []);

  const startAnalysis = useCallback((countryA, countryB) => {
    reset();
    if (!isMounted.current) return;

    setConnectionStatus('connecting');

    const ws = new WebSocket(url);
    websocketRef.current = ws;

    // A replaced socket must not touch the state of the current request
    const isStale = () => !isMounted.current || websocketRef.current !== ws;

    ws.onopen = () => {
      if (isStale()) return;
      setConnectionStatus('connected');
      ws.send(JSON.stringify({ country_a: countryA, country_b: countryB }));
    };

    ws.onmessage = (event) => {
      if (isStale()) return;
      const data = JSON.parse(event.data);

      if ([
        'agent_started',
        'agent_progress',
        'agent_complete',
        'agent_error',
        'brief_complete',
        'error',
      ].includes(data.type)) {
        setConsoleEvents(prev => ([...prev, {
          timestamp: new Date().toLocaleTimeString(),
          type: data.type,
          agent: data.agent || 'orchestrator',
          message: data.message || '',
        }]));
      }

      switch (data.type) {
        case 'agent_started':
          setAgentStatuses(prev => ({
            ...prev,
            [data.agent]: { ...prev[data.agent], status: 'running', message: data.message },
          }));
          break;
        case 'agent_progress':
          setAgentStatuses(prev => ({
            ...prev,
            [data.agent]: { ...prev[data.agent], message: data.message },
          }));
          break;
        case 'agent_complete':
          setAgentStatuses(prev => ({
            ...prev,
            [data.agent]: {
              ...prev[data.agent],
              status: 'complete',
              message: data.message || prev[data.agent]?.message || '',
              elapsed: data.elapsed_seconds,
              payload: data.payload,
            },
          }));
          break;
        case 'agent_error':
          setAgentStatuses(prev => ({
            ...prev,
            [data.agent]: { ...prev[data.agent], status: 'error', message: data.message },
          }));
          break;
        case 'brief_complete':
          setFinalBrief(data.payload);
          setStabilityScore(data.payload.stability_score);
          setConnectionStatus('complete');
          break;
        case 'error':
          setError(data.message);
          setConnectionStatus('error');
          break;
        default:
          break;
      }
    };

    ws.onerror = () => {
      if (isStale()) return;
      setError('WebSocket error occurred. Check the server connection.');
      setConnectionStatus('error');
    };

    ws.onclose = () => {
      if (isStale()) return;
      setConnectionStatus(prev => 
       prev !== 'complete' && prev !== 'error' ? 'idle' : prev
     );
    };
  }, [url, reset]);

  return {
    startAnalysis,
    reset,
    connectionStatus,
    agentStatuses,
    consoleEvents,
    finalBrief,
    stabilityScore,
    error,
  };
};
