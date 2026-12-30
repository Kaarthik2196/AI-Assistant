import React, { useState, useEffect, useMemo, useCallback } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { useLocation } from 'react-router-dom';
import { getApiUrl } from '../config/api';

// ── Category icon mapping ──────────────────────────────────────────────────
const CATEGORY_ICONS = {
  All: '🔌',
  Productivity: '⚡',
  Communication: '💬',
  'Dev Tools': '🛠️',
  Storage: '🗄️',
  Finance: '💰',
  Social: '🌐',
  Automation: '🤖',
};

// ── Toast notification ─────────────────────────────────────────────────────
const Toast = ({ message, type, onClose }) => (
  <motion.div
    initial={{ opacity: 0, y: 40, scale: 0.9 }}
    animate={{ opacity: 1, y: 0, scale: 1 }}
    exit={{ opacity: 0, y: 40, scale: 0.9 }}
    style={{
      position: 'fixed',
      bottom: '32px',
      right: '32px',
      zIndex: 1000,
      background: type === 'success' ? 'rgba(16,185,129,0.15)' : 'rgba(239,68,68,0.15)',
      border: `1px solid ${type === 'success' ? 'rgba(16,185,129,0.4)' : 'rgba(239,68,68,0.4)'}`,
      borderRadius: '16px',
      padding: '14px 20px',
      display: 'flex',
      alignItems: 'center',
      gap: '10px',
      backdropFilter: 'blur(16px)',
      boxShadow: '0 8px 32px rgba(0,0,0,0.3)',
      maxWidth: '380px',
    }}
  >
    <span style={{ fontSize: '1.2rem' }}>{type === 'success' ? '✅' : '❌'}</span>
    <span style={{ color: '#f1f5f9', fontSize: '0.9rem', fontWeight: '500' }}>{message}</span>
    <button onClick={onClose} style={{ background: 'none', border: 'none', color: '#64748b', cursor: 'pointer', marginLeft: 'auto', fontSize: '1rem' }}>✕</button>
  </motion.div>
);

// ── Connector card ─────────────────────────────────────────────────────────
const ConnectorCard = ({ connector, index, isConnected, userEmail, onConnectionChange }) => {
  const [hovered, setHovered] = useState(false);
  const [notified, setNotified] = useState(false);
  const [connecting, setConnecting] = useState(false);
  const [disconnecting, setDisconnecting] = useState(false);
  const [showModal, setShowModal] = useState(false);
  const isAvailable = connector.status === 'available';
  const hasOAuth = [
    'gmail', 'google_drive', 'google_calendar', 'google_docs',
    'github', 'gitlab', 'slack', 'discord', 'notion',
    'microsoft_365', 'jira', 'dropbox',
  ].includes(connector.id);

  const handleAction = () => {
    if (isConnected) return; // already connected — show disconnect option
    if (isAvailable) {
      setShowModal(true);
    } else {
      setNotified(true);
      setTimeout(() => setNotified(false), 3000);
    }
  };

  // Real OAuth connect — redirects browser to provider consent page
  const handleConfirmConnect = async () => {
    setShowModal(false);
    if (!userEmail) {
      onConnectionChange('error', `Please sign in before connecting ${connector.name}.`);
      return;
    }
    if (!hasOAuth) {
      // Coming-soon or no OAuth: use the toggle endpoint (manual connect)
      setConnecting(true);
      try {
        const resp = await fetch(getApiUrl('/api/connectors/toggle/'), {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ user_email: userEmail, connector_id: connector.id, connector_name: connector.name, action: 'connect' }),
        });
        const data = await resp.json();
        if (resp.ok) {
          onConnectionChange('connected', connector.id, connector.name);
        } else {
          onConnectionChange('error', data.error || 'Connection failed.');
        }
      } catch {
        onConnectionChange('error', 'Network error. Please try again.');
      } finally {
        setConnecting(false);
      }
      return;
    }

    // OAuth flow — ask backend for consent URL, then redirect
    setConnecting(true);
    try {
      const resp = await fetch(
        getApiUrl(`/api/connectors/oauth/init/?connector_id=${connector.id}&user_email=${encodeURIComponent(userEmail)}`),
      );
      const data = await resp.json();
      if (resp.ok && data.auth_url) {
        // Full-page redirect to provider OAuth consent screen
        window.location.href = data.auth_url;
      } else {
        setConnecting(false);
        onConnectionChange('error', data.error || 'Could not initiate OAuth.');
      }
    } catch {
      setConnecting(false);
      onConnectionChange('error', 'Network error. Please try again.');
    }
  };

  // Disconnect connector
  const handleDisconnect = async (e) => {
    e.stopPropagation();
    setDisconnecting(true);
    try {
      const resp = await fetch(getApiUrl('/api/connectors/toggle/'), {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ user_email: userEmail, connector_id: connector.id, connector_name: connector.name, action: 'disconnect' }),
      });
      if (resp.ok) {
        onConnectionChange('disconnected', connector.id, connector.name);
      }
    } catch {
      onConnectionChange('error', 'Disconnect failed. Please try again.');
    } finally {
      setDisconnecting(false);
    }
  };

  return (
    <motion.div
      initial={{ opacity: 0, y: 30 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.4, delay: index * 0.04, ease: 'easeOut' }}
      onMouseEnter={() => setHovered(true)}
      onMouseLeave={() => setHovered(false)}
      style={{
        position: 'relative',
        background: hovered ? 'rgba(255,255,255,0.06)' : 'rgba(255,255,255,0.025)',
        border: hovered ? `1px solid ${connector.color}55` : '1px solid rgba(255,255,255,0.08)',
        borderRadius: '20px',
        padding: '24px',
        display: 'flex',
        flexDirection: 'column',
        gap: '14px',
        cursor: 'pointer',
        transition: 'all 0.3s ease',
        backdropFilter: 'blur(12px)',
        boxShadow: hovered
          ? `0 8px 32px ${connector.color}22, 0 0 0 1px ${connector.color}33`
          : '0 2px 12px rgba(0,0,0,0.2)',
        overflow: 'hidden',
      }}
    >
      {/* Glow blob */}
      <div style={{
        position: 'absolute', top: '-30px', right: '-30px', width: '100px', height: '100px',
        background: `radial-gradient(circle, ${connector.color}33 0%, transparent 70%)`,
        opacity: hovered ? 1 : 0, transition: 'opacity 0.4s ease',
        pointerEvents: 'none', borderRadius: '50%',
      }} />

      {/* Header row */}
      <div style={{ display: 'flex', alignItems: 'flex-start', gap: '14px' }}>
        {/* Icon bubble */}
        <div style={{
          width: '52px', height: '52px', borderRadius: '14px',
          background: `linear-gradient(135deg, ${connector.color}33, ${connector.color}11)`,
          border: `1px solid ${connector.color}44`,
          display: 'flex', alignItems: 'center', justifyContent: 'center',
          fontSize: '1.6rem', flexShrink: 0, transition: 'transform 0.3s ease',
          transform: hovered ? 'scale(1.08) rotate(-4deg)' : 'scale(1)',
        }}>
          {connector.icon}
        </div>

        {/* Name + category */}
        <div style={{ flex: 1, minWidth: 0 }}>
          <h3 style={{
            margin: 0, fontSize: '1.05rem', fontWeight: '700', color: '#f1f5f9',
            whiteSpace: 'nowrap', overflow: 'hidden', textOverflow: 'ellipsis',
          }}>
            {connector.name}
          </h3>
          <span style={{
            display: 'inline-block', marginTop: '4px', fontSize: '0.72rem',
            fontWeight: '600', letterSpacing: '0.6px', textTransform: 'uppercase',
            color: connector.color, background: `${connector.color}15`,
            padding: '2px 8px', borderRadius: '6px', border: `1px solid ${connector.color}30`,
          }}>
            {connector.category}
          </span>
        </div>

        {/* Status badge */}
        <div style={{
          display: 'flex', alignItems: 'center', gap: '5px', padding: '4px 10px',
          borderRadius: '20px',
          background: isConnected ? 'rgba(99,102,241,0.15)' : isAvailable ? 'rgba(16,185,129,0.1)' : 'rgba(148,163,184,0.08)',
          border: isConnected ? '1px solid rgba(99,102,241,0.4)' : isAvailable ? '1px solid rgba(16,185,129,0.3)' : '1px solid rgba(148,163,184,0.2)',
          flexShrink: 0, transition: 'all 0.4s ease',
        }}>
          <div style={{
            width: '6px', height: '6px', borderRadius: '50%',
            background: isConnected ? '#6366f1' : isAvailable ? '#10b981' : '#94a3b8',
            boxShadow: isConnected ? '0 0 6px #6366f1' : isAvailable ? '0 0 6px #10b981' : 'none',
            transition: 'all 0.4s ease',
          }} />
          <span style={{
            fontSize: '0.7rem', fontWeight: '600',
            color: isConnected ? '#818cf8' : isAvailable ? '#10b981' : '#94a3b8',
            whiteSpace: 'nowrap', transition: 'color 0.4s ease',
          }}>
            {isConnected ? 'Connected' : isAvailable ? 'Live' : 'Soon'}
          </span>
        </div>
      </div>

      {/* Description */}
      <p style={{ margin: 0, fontSize: '0.875rem', color: '#94a3b8', lineHeight: '1.55', flex: 1 }}>
        {connector.description}
      </p>

      {/* Tags */}
      <div style={{ display: 'flex', gap: '6px', flexWrap: 'wrap' }}>
        {connector.tags.slice(0, 3).map((tag) => (
          <span key={tag} style={{
            fontSize: '0.7rem', color: '#64748b', background: 'rgba(255,255,255,0.04)',
            padding: '2px 8px', borderRadius: '6px', border: '1px solid rgba(255,255,255,0.06)',
          }}>
            #{tag}
          </span>
        ))}
      </div>

      {/* CTA / Status button */}
      <AnimatePresence mode="wait">
        {notified ? (
          <motion.div key="notified" initial={{ opacity: 0, scale: 0.9 }} animate={{ opacity: 1, scale: 1 }} exit={{ opacity: 0, scale: 0.9 }}
            style={{ padding: '10px', borderRadius: '12px', background: 'rgba(16,185,129,0.12)', border: '1px solid rgba(16,185,129,0.3)', textAlign: 'center', color: '#10b981', fontWeight: '600', fontSize: '0.85rem' }}>
            ✓ We'll notify you when it's ready!
          </motion.div>
        ) : isConnected ? (
          <motion.div key="connected" initial={{ opacity: 0, scale: 0.9 }} animate={{ opacity: 1, scale: 1 }} exit={{ opacity: 0, scale: 0.9 }}
            style={{ display: 'flex', gap: '8px' }}>
            <div style={{
              flex: 1, padding: '10px 16px', borderRadius: '12px',
              background: 'linear-gradient(135deg, rgba(99,102,241,0.2), rgba(99,102,241,0.08))',
              border: '1px solid rgba(99,102,241,0.35)',
              textAlign: 'center', color: '#818cf8', fontWeight: '600', fontSize: '0.875rem',
              display: 'flex', alignItems: 'center', justifyContent: 'center', gap: '8px',
            }}>
              ✓ Connected
            </div>
            <motion.button
              whileHover={{ scale: 1.04 }} whileTap={{ scale: 0.97 }}
              onClick={handleDisconnect}
              disabled={disconnecting}
              style={{
                padding: '10px 14px', borderRadius: '12px',
                border: '1px solid rgba(239,68,68,0.3)', background: 'rgba(239,68,68,0.08)',
                color: '#f87171', fontWeight: '600', fontSize: '0.8rem', cursor: 'pointer',
                display: 'flex', alignItems: 'center', gap: '4px', whiteSpace: 'nowrap',
              }}>
              {disconnecting ? '…' : '✕ Disconnect'}
            </motion.button>
          </motion.div>
        ) : connecting ? (
          <motion.div key="connecting" initial={{ opacity: 0, scale: 0.9 }} animate={{ opacity: 1, scale: 1 }} exit={{ opacity: 0, scale: 0.9 }}
            style={{
              padding: '10px 16px', borderRadius: '12px',
              background: `linear-gradient(135deg, ${connector.color}22, ${connector.color}11)`,
              border: `1px solid ${connector.color}44`, textAlign: 'center',
              color: '#cbd5e1', fontWeight: '600', fontSize: '0.875rem',
              display: 'flex', alignItems: 'center', justifyContent: 'center', gap: '8px',
            }}>
            <motion.span animate={{ rotate: 360 }} transition={{ repeat: Infinity, duration: 0.8, ease: 'linear' }} style={{ display: 'inline-block' }}>
              ⟳
            </motion.span>
            Redirecting to OAuth…
          </motion.div>
        ) : (
          <motion.button key="cta"
            onClick={(e) => { e.stopPropagation(); handleAction(); }}
            whileHover={{ scale: 1.02 }} whileTap={{ scale: 0.97 }}
            style={{
              padding: '10px 16px', borderRadius: '12px',
              border: isAvailable ? `1px solid ${connector.color}55` : '1px solid rgba(255,255,255,0.1)',
              background: isAvailable ? `linear-gradient(135deg, ${connector.color}22, ${connector.color}11)` : 'rgba(255,255,255,0.04)',
              color: isAvailable ? '#f1f5f9' : '#64748b',
              fontWeight: '600', fontSize: '0.875rem',
              cursor: isAvailable ? 'pointer' : 'not-allowed',
              transition: 'all 0.2s ease',
              display: 'flex', alignItems: 'center', justifyContent: 'center', gap: '8px',
            }}>
            {isAvailable ? <>🔗 Connect</> : <>🔔 Notify Me</>}
          </motion.button>
        )}
      </AnimatePresence>

      {/* Confirm connect modal */}
      <AnimatePresence>
        {showModal && (
          <motion.div key="modal"
            initial={{ opacity: 0, scale: 0.92, y: 8 }}
            animate={{ opacity: 1, scale: 1, y: 0 }}
            exit={{ opacity: 0, scale: 0.92, y: 8 }}
            transition={{ duration: 0.2, ease: 'easeOut' }}
            onClick={(e) => e.stopPropagation()}
            style={{
              position: 'absolute', inset: 0, borderRadius: '20px',
              background: 'rgba(10,10,20,0.92)', backdropFilter: 'blur(16px)',
              display: 'flex', flexDirection: 'column', alignItems: 'center',
              justifyContent: 'center', gap: '16px', padding: '24px',
              zIndex: 10, border: `1px solid ${connector.color}44`,
            }}>
            <div style={{ fontSize: '2.4rem' }}>{connector.icon}</div>
            <div style={{ textAlign: 'center' }}>
              <p style={{ margin: '0 0 4px', fontWeight: '700', color: '#f1f5f9', fontSize: '1rem' }}>
                Connect {connector.name}?
              </p>
              <p style={{ margin: 0, color: '#64748b', fontSize: '0.8rem', lineHeight: '1.5' }}>
                You'll be redirected to {connector.name} to authorise access via OAuth.
                Your tokens are securely stored and never shared.
              </p>
            </div>
            <div style={{ display: 'flex', gap: '10px', width: '100%' }}>
              <button onClick={() => setShowModal(false)} style={{
                flex: 1, padding: '9px', borderRadius: '10px',
                border: '1px solid rgba(255,255,255,0.1)', background: 'rgba(255,255,255,0.04)',
                color: '#94a3b8', fontWeight: '600', fontSize: '0.85rem', cursor: 'pointer',
              }}>
                Cancel
              </button>
              <button onClick={handleConfirmConnect} style={{
                flex: 1, padding: '9px', borderRadius: '10px',
                border: `1px solid ${connector.color}66`,
                background: `linear-gradient(135deg, ${connector.color}33, ${connector.color}18)`,
                color: '#f1f5f9', fontWeight: '700', fontSize: '0.85rem', cursor: 'pointer',
              }}>
                Authorise →
              </button>
            </div>
          </motion.div>
        )}
      </AnimatePresence>
    </motion.div>
  );
};

// ── Main Connectors page ───────────────────────────────────────────────────
const Connectors = () => {
  const [connectors, setConnectors] = useState([]);
  const [categories, setCategories] = useState(['All']);
  const [activeCategory, setActiveCategory] = useState('All');
  const [searchQuery, setSearchQuery] = useState('');
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [connectedIds, setConnectedIds] = useState(new Set());
  const [toast, setToast] = useState(null); // { message, type }

  const location = useLocation();

  // ── Get current user email ───────────────────────────────────────────────
  const userEmail = (() => {
    try {
      const u = JSON.parse(localStorage.getItem('user') || '{}');
      return u.email || '';
    } catch { return ''; }
  })();

  // ── Fetch connector catalogue ────────────────────────────────────────────
  useEffect(() => {
    fetch(getApiUrl('/api/connectors/'))
      .then((res) => res.json())
      .then((data) => {
        setConnectors(data.connectors || []);
        setCategories(data.categories || ['All']);
        setLoading(false);
      })
      .catch((err) => {
        console.error('Error fetching connectors:', err);
        setError('Failed to load connectors. Please try again.');
        setLoading(false);
      });
  }, []);

  // ── Fetch user's connected IDs from backend ──────────────────────────────
  useEffect(() => {
    let active = true;
    const fetchIds = async () => {
      if (!userEmail) return;
      try {
        const resp = await fetch(getApiUrl(`/api/connectors/user/?email=${encodeURIComponent(userEmail)}`));
        const data = await resp.json();
        if (resp.ok && active) {
          setConnectedIds(new Set(data.connected || []));
        }
      } catch (e) {
        console.error('Failed to fetch connected connectors:', e);
      }
    };
    
    fetchIds();
    return () => { active = false; };
  }, [userEmail]);

  // ── Handle OAuth callback redirect (?connected=gmail or ?oauth_error=...) ─
  useEffect(() => {
    const params = new URLSearchParams(location.search);
    const connectedId = params.get('connected');
    const oauthError  = params.get('oauth_error');

    if (connectedId || oauthError) {
      // Defer state update to avoid synchronous setState inside effect warning
      setTimeout(() => {
        if (connectedId) {
          const meta = connectors.find(c => c.id === connectedId);
          const name = meta ? meta.name : connectedId;
          setToast({ message: `✅ ${name} connected successfully!`, type: 'success' });
          setConnectedIds(prev => new Set([...prev, connectedId]));
        } else if (oauthError) {
          setToast({ message: `OAuth failed: ${oauthError.replace(/_/g, ' ')}`, type: 'error' });
        }
        window.history.replaceState({}, '', '/connectors');
      }, 0);
    }
  }, [location.search, connectors]);

  // ── Handle connection state changes from cards ───────────────────────────
  const handleConnectionChange = useCallback((event, idOrMsg, name) => {
    if (event === 'connected') {
      setConnectedIds(prev => new Set([...prev, idOrMsg]));
      setToast({ message: `${name} connected successfully!`, type: 'success' });
    } else if (event === 'disconnected') {
      setConnectedIds(prev => { const next = new Set(prev); next.delete(idOrMsg); return next; });
      setToast({ message: `${name} disconnected.`, type: 'success' });
    } else if (event === 'error') {
      setToast({ message: idOrMsg, type: 'error' });
    }
  }, []);

  // ── Auto-dismiss toast ───────────────────────────────────────────────────
  useEffect(() => {
    if (!toast) return;
    const t = setTimeout(() => setToast(null), 5000);
    return () => clearTimeout(t);
  }, [toast]);

  // ── Filter logic ─────────────────────────────────────────────────────────
  const filtered = useMemo(() => {
    let result = connectors;
    if (activeCategory !== 'All') result = result.filter((c) => c.category === activeCategory);
    if (searchQuery.trim()) {
      const q = searchQuery.toLowerCase();
      result = result.filter(
        (c) => c.name.toLowerCase().includes(q) || c.description.toLowerCase().includes(q) || c.tags.some((t) => t.toLowerCase().includes(q))
      );
    }
    return result;
  }, [connectors, activeCategory, searchQuery]);

  const availableCount  = filtered.filter((c) => c.status === 'available').length;
  const comingSoonCount = filtered.filter((c) => c.status === 'coming_soon').length;

  return (
    <div style={{ minHeight: '100vh', paddingTop: '40px', paddingBottom: '80px', paddingLeft: '100px', paddingRight: '40px', fontFamily: "'Inter', sans-serif" }}>

      {/* ── Toast ───────────────────────────────────────────────────────── */}
      <AnimatePresence>
        {toast && <Toast key="toast" message={toast.message} type={toast.type} onClose={() => setToast(null)} />}
      </AnimatePresence>

      {/* ── Hero header ─────────────────────────────────────────────────── */}
      <motion.div initial={{ opacity: 0, y: -20 }} animate={{ opacity: 1, y: 0 }} transition={{ duration: 0.5 }}
        style={{ maxWidth: '900px', margin: '0 auto 48px auto' }}>

        {/* Badge */}
        <div style={{ display: 'flex', alignItems: 'center', gap: '10px', marginBottom: '16px' }}>
          <span style={{
            display: 'inline-flex', alignItems: 'center', gap: '6px',
            background: 'rgba(217,70,239,0.12)', border: '1px solid rgba(217,70,239,0.3)',
            borderRadius: '20px', padding: '4px 14px', fontSize: '0.78rem', fontWeight: '700',
            color: '#d946ef', letterSpacing: '0.5px', textTransform: 'uppercase',
          }}>
            <span style={{ display: 'inline-block', width: '7px', height: '7px', background: '#d946ef', borderRadius: '50%', boxShadow: '0 0 8px #d946ef' }} />
            MCP Connectors
          </span>
          {connectedIds.size > 0 && (
            <span style={{
              display: 'inline-flex', alignItems: 'center', gap: '5px',
              background: 'rgba(99,102,241,0.12)', border: '1px solid rgba(99,102,241,0.3)',
              borderRadius: '20px', padding: '4px 12px', fontSize: '0.75rem', fontWeight: '600', color: '#818cf8',
            }}>
              ⚡ {connectedIds.size} active
            </span>
          )}
        </div>

        <h1 style={{
          fontSize: 'clamp(2rem, 4vw, 3rem)', fontWeight: '800', margin: '0 0 16px 0', lineHeight: 1.15,
          background: 'linear-gradient(135deg, #f8fafc 0%, #cbd5e1 50%, #d946ef 100%)',
          WebkitBackgroundClip: 'text', WebkitTextFillColor: 'transparent', backgroundClip: 'text',
        }}>
          Connect Your World
        </h1>

        <p style={{ fontSize: '1.1rem', color: '#94a3b8', lineHeight: '1.7', margin: '0 0 32px 0', maxWidth: '620px' }}>
          Supercharge your AI assistant by connecting to the tools you already use.
          MCP Connectors give your AI real-time access to your data and workflows.
        </p>

        {/* Stats row */}
        <div style={{ display: 'flex', gap: '24px', flexWrap: 'wrap' }}>
          {[
            { label: 'Total Connectors', value: connectors.length, color: '#d946ef' },
            { label: 'Live Now',         value: connectors.filter((c) => c.status === 'available').length, color: '#10b981' },
            { label: 'Coming Soon',      value: connectors.filter((c) => c.status === 'coming_soon').length, color: '#f59e0b' },
            { label: 'Connected',        value: connectedIds.size, color: '#6366f1' },
          ].map((stat) => (
            <div key={stat.label} style={{
              background: 'rgba(255,255,255,0.03)', border: '1px solid rgba(255,255,255,0.08)',
              borderRadius: '14px', padding: '14px 20px', display: 'flex', flexDirection: 'column', gap: '2px',
            }}>
              <span style={{ fontSize: '1.6rem', fontWeight: '800', color: stat.color }}>{stat.value}</span>
              <span style={{ fontSize: '0.78rem', color: '#64748b', fontWeight: '500', textTransform: 'uppercase', letterSpacing: '0.5px' }}>{stat.label}</span>
            </div>
          ))}
        </div>
      </motion.div>

      {/* ── Sign-in notice ───────────────────────────────────────────────── */}
      {!userEmail && (
        <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1 }}
          style={{ maxWidth: '900px', margin: '0 auto 24px auto', background: 'rgba(245,158,11,0.08)', border: '1px solid rgba(245,158,11,0.25)', borderRadius: '14px', padding: '14px 20px', display: 'flex', alignItems: 'center', gap: '10px' }}>
          <span>⚠️</span>
          <span style={{ color: '#fbbf24', fontSize: '0.9rem' }}>
            Please <a href="/signin" style={{ color: '#f59e0b', fontWeight: '600' }}>sign in</a> to connect services. Your connections are saved to your account.
          </span>
        </motion.div>
      )}

      {/* ── Search + filters ─────────────────────────────────────────────── */}
      <motion.div initial={{ opacity: 0, y: 10 }} animate={{ opacity: 1, y: 0 }} transition={{ duration: 0.4, delay: 0.2 }}
        style={{ maxWidth: '900px', margin: '0 auto 36px auto' }}>

        {/* Search bar */}
        <div style={{ position: 'relative', marginBottom: '20px' }}>
          <span style={{ position: 'absolute', left: '16px', top: '50%', transform: 'translateY(-50%)', fontSize: '1.1rem', pointerEvents: 'none' }}>🔍</span>
          <input
            type="text"
            placeholder="Search connectors — Gmail, Slack, GitHub..."
            value={searchQuery}
            onChange={(e) => setSearchQuery(e.target.value)}
            style={{
              width: '100%', padding: '14px 16px 14px 46px', borderRadius: '14px',
              border: '1px solid rgba(255,255,255,0.1)', background: 'rgba(255,255,255,0.04)',
              color: '#f1f5f9', fontSize: '0.95rem', outline: 'none',
              fontFamily: "'Inter', sans-serif", boxSizing: 'border-box', transition: 'border-color 0.2s',
            }}
            onFocus={(e) => { e.target.style.borderColor = 'rgba(217,70,239,0.4)'; }}
            onBlur={(e) => { e.target.style.borderColor = 'rgba(255,255,255,0.1)'; }}
          />
          {searchQuery && (
            <button onClick={() => setSearchQuery('')} style={{
              position: 'absolute', right: '14px', top: '50%', transform: 'translateY(-50%)',
              background: 'none', border: 'none', color: '#64748b', cursor: 'pointer', fontSize: '1.1rem', padding: '2px',
            }}>✕</button>
          )}
        </div>

        {/* Category tabs */}
        <div style={{ display: 'flex', gap: '8px', flexWrap: 'wrap' }}>
          {categories.map((cat) => {
            const isActive = activeCategory === cat;
            return (
              <motion.button key={cat} whileTap={{ scale: 0.95 }} onClick={() => setActiveCategory(cat)}
                style={{
                  display: 'flex', alignItems: 'center', gap: '6px', padding: '8px 16px',
                  borderRadius: '20px',
                  border: isActive ? '1px solid rgba(217,70,239,0.5)' : '1px solid rgba(255,255,255,0.08)',
                  background: isActive ? 'linear-gradient(135deg, rgba(217,70,239,0.2), rgba(168,85,247,0.1))' : 'rgba(255,255,255,0.03)',
                  color: isActive ? '#f1f5f9' : '#94a3b8',
                  fontWeight: isActive ? '600' : '500', fontSize: '0.85rem',
                  cursor: 'pointer', fontFamily: "'Inter', sans-serif",
                  transition: 'all 0.2s ease',
                  boxShadow: isActive ? '0 0 12px rgba(217,70,239,0.2)' : 'none',
                }}>
                <span>{CATEGORY_ICONS[cat] || '🔌'}</span>
                {cat}
              </motion.button>
            );
          })}
        </div>
      </motion.div>

      {/* ── Results summary ──────────────────────────────────────────────── */}
      <div style={{ maxWidth: '900px', margin: '0 auto 24px auto' }}>
        {!loading && (
          <p style={{ color: '#64748b', fontSize: '0.85rem', margin: 0 }}>
            Showing <strong style={{ color: '#94a3b8' }}>{filtered.length}</strong> connectors
            {activeCategory !== 'All' ? ` in ${activeCategory}` : ''}
            {searchQuery ? ` matching "${searchQuery}"` : ''}
            {' — '}
            <span style={{ color: '#10b981' }}>{availableCount} live</span>
            {', '}
            <span style={{ color: '#f59e0b' }}>{comingSoonCount} coming soon</span>
            {connectedIds.size > 0 && <>{', '}<span style={{ color: '#818cf8' }}>{connectedIds.size} connected</span></>}
          </p>
        )}
      </div>

      {/* ── Grid ─────────────────────────────────────────────────────────── */}
      <div style={{ maxWidth: '900px', margin: '0 auto' }}>
        {loading ? (
          <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fill, minmax(280px, 1fr))', gap: '20px' }}>
            {Array.from({ length: 6 }).map((_, i) => (
              <div key={i} style={{
                height: '240px', borderRadius: '20px',
                background: 'rgba(255,255,255,0.03)', border: '1px solid rgba(255,255,255,0.06)',
                animation: 'pulse 1.5s ease-in-out infinite',
              }} />
            ))}
          </div>
        ) : error ? (
          <div style={{
            textAlign: 'center', padding: '60px 20px', color: '#ef4444',
            background: 'rgba(239,68,68,0.05)', border: '1px solid rgba(239,68,68,0.2)', borderRadius: '20px',
          }}>
            <div style={{ fontSize: '2.5rem', marginBottom: '12px' }}>⚠️</div>
            <p style={{ fontSize: '1rem', margin: 0 }}>{error}</p>
          </div>
        ) : filtered.length === 0 ? (
          <div style={{ textAlign: 'center', padding: '80px 20px', color: '#64748b' }}>
            <div style={{ fontSize: '3rem', marginBottom: '16px' }}>🔌</div>
            <h3 style={{ color: '#94a3b8', marginBottom: '8px' }}>No connectors found</h3>
            <p style={{ margin: 0, fontSize: '0.9rem' }}>Try a different search term or category.</p>
          </div>
        ) : (
          <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fill, minmax(280px, 1fr))', gap: '20px' }}>
            {filtered.map((connector, i) => (
              <ConnectorCard
                key={connector.id}
                connector={connector}
                index={i}
                isConnected={connectedIds.has(connector.id)}
                userEmail={userEmail}
                onConnectionChange={handleConnectionChange}
              />
            ))}
          </div>
        )}
      </div>

      {/* ── CTA footer ──────────────────────────────────────────────────── */}
      <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1 }} transition={{ delay: 0.8 }}
        style={{
          maxWidth: '900px', margin: '60px auto 0 auto',
          background: 'linear-gradient(135deg, rgba(217,70,239,0.08), rgba(168,85,247,0.05))',
          border: '1px solid rgba(217,70,239,0.2)', borderRadius: '24px', padding: '40px', textAlign: 'center',
        }}>
        <div style={{ fontSize: '2rem', marginBottom: '12px' }}>🚀</div>
        <h3 style={{ fontSize: '1.3rem', fontWeight: '700', color: '#f1f5f9', margin: '0 0 10px 0' }}>
          Want a custom connector?
        </h3>
        <p style={{ color: '#94a3b8', margin: '0 0 24px 0', fontSize: '0.95rem' }}>
          We're constantly adding new MCP connectors. Request an integration and we'll prioritise it for the next release.
        </p>
        <motion.button whileHover={{ scale: 1.04 }} whileTap={{ scale: 0.97 }}
          style={{
            padding: '12px 28px', background: 'linear-gradient(135deg, #d946ef, #a855f7)',
            border: 'none', borderRadius: '14px', color: '#fff', fontWeight: '700', fontSize: '0.95rem',
            cursor: 'pointer', fontFamily: "'Inter', sans-serif", boxShadow: '0 4px 20px rgba(217,70,239,0.35)',
          }}>
          Request a Connector →
        </motion.button>
      </motion.div>

      {/* Pulse keyframe */}
      <style>{`
        @keyframes pulse {
          0%, 100% { opacity: 0.4; }
          50% { opacity: 0.7; }
        }
      `}</style>
    </div>
  );
};

export default Connectors;
