import React, { useState, useEffect } from 'react';
import { Link, useNavigate, useLocation } from 'react-router-dom';
import { motion, AnimatePresence } from 'framer-motion';
import { FiMenu, FiX, FiMessageSquare, FiClock, FiZap } from 'react-icons/fi';
import { getApiUrl } from '../config/api';

const Navbar = ({ promptHistory = [], onSelectPrompt }) => {
  const location = useLocation();
  const navigate = useNavigate();
  const [isSidebarOpen, setIsSidebarOpen] = useState(false);
  const [showHistory, setShowHistory] = useState(false);
  const [showProfileMenu, setShowProfileMenu] = useState(false);
  const [user, setUser] = useState(() => {
    const storedUser = localStorage.getItem('user');
    if (storedUser) {
      try {
        return JSON.parse(storedUser);
      } catch {
        console.error("Failed to parse user from local storage");
        return null;
      }
    }
    return null;
  });

  // Sync user state from localStorage when route changes or when auth state updates
  useEffect(() => {
    const syncUser = () => {
      const storedUser = localStorage.getItem('user');
      if (storedUser) {
        try {
          setUser(JSON.parse(storedUser));
        } catch {
          setUser(null);
        }
      } else {
        setUser(null);
      }
    };

    syncUser();
    window.addEventListener('storage', syncUser);
    window.addEventListener('userAuthChange', syncUser);
    return () => {
      window.removeEventListener('storage', syncUser);
      window.removeEventListener('userAuthChange', syncUser);
    };
  }, [location]);

  const [quota, setQuota] = useState(null);

  useEffect(() => {
    const fetchQuota = () => {
      if (user && user.email) {
        fetch(getApiUrl(`/api/quota/?email=${user.email}`))
          .then(res => res.json())
          .then(data => {
            if (data && !data.error) {
              setQuota(data);
            }
          })
          .catch(err => console.error("Error fetching quota in Navbar:", err));
      } else {
        setQuota(null);
      }
    };

    fetchQuota();
    const interval = setInterval(fetchQuota, 10000);
    return () => clearInterval(interval);
  }, [user]);

  const handleSignOut = () => {
    localStorage.removeItem('user');
    setUser(null);
    window.dispatchEvent(new Event('userAuthChange'));
    navigate('/');
  };

  // Reset history view when sidebar closes
  const closeSidebar = () => {
    setIsSidebarOpen(false);
    setTimeout(() => setShowHistory(false), 300);
  };

  return (
    <>
      {/* Top Floating Logo and Links */}
      <motion.div
        style={{
          position: 'absolute',
          top: '20px',
          left: '100px', // offset by the left sidebar + padding
          right: '40px', // padding from right edge
          display: 'flex',
          justifyContent: 'space-between',
          alignItems: 'center',
          zIndex: 999
        }}
        initial={{ y: -100 }}
        animate={{ y: 0 }}
        transition={{ duration: 0.5, ease: "easeOut" }}
      >
        <Link to="/" className="logo" style={{ fontSize: '1.5rem', fontWeight: 'bold', textDecoration: 'none', display: 'flex', alignItems: 'center' }}>
          Xyros<span style={{ color: '#d946ef' }}>AI</span>
        </Link>
        <div className="nav-links" style={{ display: 'flex', gap: '2rem', alignItems: 'center', margin: 0 }}>
          <Link to="/pricing" className="nav-link" style={{ display: 'flex', alignItems: 'center', height: '100%' }}>Pricing</Link>
          {user ? (
            <div style={{ display: 'flex', alignItems: 'center', gap: '10px', position: 'relative' }}>
              {quota && (
                <Link to="/profile" style={{ textDecoration: 'none' }}>
                  <span 
                    style={{
                      color: '#cbd5e1',
                      fontSize: '0.85rem',
                      fontWeight: '600',
                      background: 'rgba(255, 255, 255, 0.05)',
                      padding: '6px 14px',
                      borderRadius: '20px',
                      border: '1px solid rgba(255, 255, 255, 0.08)',
                      display: 'flex',
                      alignItems: 'center',
                      gap: '6px',
                      cursor: 'pointer',
                      transition: 'all 0.2s'
                    }}
                    onMouseEnter={e => {
                      e.currentTarget.style.background = 'rgba(217, 70, 239, 0.05)';
                      e.currentTarget.style.borderColor = 'rgba(217, 70, 239, 0.25)';
                    }}
                    onMouseLeave={e => {
                      e.currentTarget.style.background = 'rgba(255, 255, 255, 0.05)';
                      e.currentTarget.style.borderColor = 'rgba(255, 255, 255, 0.08)';
                    }}
                  >
                    <span style={{ display: 'inline-block', width: '8px', height: '8px', background: '#d946ef', borderRadius: '50%', boxShadow: '0 0 8px #d946ef' }}></span>
                    {Math.round(quota.available_credits).toLocaleString()} Cr
                  </span>
                </Link>
              )}
              <div 
                style={{
                  width: '40px',
                  height: '40px',
                  borderRadius: '50%',
                  backgroundColor: '#d946ef',
                  display: 'flex',
                  alignItems: 'center',
                  justifyContent: 'center',
                  color: '#fff',
                  fontSize: '1.2rem',
                  fontWeight: 'bold',
                  cursor: 'pointer',
                  textTransform: 'uppercase',
                  border: showProfileMenu ? '2px solid rgba(255, 255, 255, 0.4)' : '2px solid transparent',
                  transition: 'border 0.2s ease'
                }}
                title={user.name || user.email || 'User'}
                onClick={() => setShowProfileMenu(!showProfileMenu)}
              >
                {user.name ? user.name[0] : (user.email ? user.email[0] : 'U')}
              </div>

              <AnimatePresence>
                {showProfileMenu && (
                  <motion.div
                    initial={{ opacity: 0, y: 10, scale: 0.95 }}
                    animate={{ opacity: 1, y: 0, scale: 1 }}
                    exit={{ opacity: 0, y: 10, scale: 0.95 }}
                    transition={{ duration: 0.15 }}
                    style={{
                      position: 'absolute',
                      top: '120%',
                      right: 0,
                      width: '200px',
                      background: 'rgba(15, 12, 41, 0.9)',
                      backdropFilter: 'blur(12px)',
                      border: '1px solid rgba(255, 255, 255, 0.1)',
                      borderRadius: '12px',
                      padding: '8px',
                      display: 'flex',
                      flexDirection: 'column',
                      gap: '4px',
                      zIndex: 1000,
                      boxShadow: '0 10px 25px rgba(0,0,0,0.5)'
                    }}
                  >
                    <div style={{ padding: '8px 12px', borderBottom: '1px solid rgba(255,255,255,0.1)', marginBottom: '4px' }}>
                      <p style={{ color: '#fff', fontSize: '0.9rem', margin: 0, fontWeight: 'bold' }}>{user.name || 'User'}</p>
                      <p style={{ color: '#94a3b8', fontSize: '0.75rem', margin: 0, overflow: 'hidden', textOverflow: 'ellipsis' }}>{user.email}</p>
                    </div>
                    {quota && (
                      <div style={{ padding: '8px 12px', borderBottom: '1px solid rgba(255,255,255,0.1)', marginBottom: '4px' }}>
                        <p style={{ color: '#d946ef', fontSize: '0.75rem', margin: 0, fontWeight: '700', textTransform: 'uppercase', letterSpacing: '0.5px' }}>
                          {quota.tier_display}
                        </p>
                        <p style={{ color: '#fff', fontSize: '0.85rem', margin: '2px 0 0 0', fontWeight: 'bold' }}>
                          {Math.round(quota.available_credits).toLocaleString()} AI Credits
                        </p>
                      </div>
                    )}
                    
                    <Link 
                      to="/profile" 
                      onClick={() => setShowProfileMenu(false)}
                      style={{ 
                        textDecoration: 'none', 
                        color: '#cbd5e1', 
                        padding: '10px 12px', 
                        borderRadius: '8px',
                        fontSize: '0.9rem',
                        transition: 'all 0.2s',
                        display: 'block'
                      }}
                      onMouseEnter={(e) => {
                        e.currentTarget.style.background = 'rgba(255,255,255,0.05)';
                        e.currentTarget.style.color = '#fff';
                      }}
                      onMouseLeave={(e) => {
                        e.currentTarget.style.background = 'transparent';
                        e.currentTarget.style.color = '#cbd5e1';
                      }}
                    >
                      View Profile
                    </Link>
                    
                    <div 
                      onClick={() => {
                        setShowProfileMenu(false);
                        handleSignOut();
                      }}
                      style={{ 
                        color: '#ef4444', 
                        padding: '10px 12px', 
                        borderRadius: '8px',
                        fontSize: '0.9rem',
                        cursor: 'pointer',
                        transition: 'all 0.2s',
                      }}
                      onMouseEnter={(e) => {
                        e.currentTarget.style.background = 'rgba(239,68,68,0.1)';
                      }}
                      onMouseLeave={(e) => {
                        e.currentTarget.style.background = 'transparent';
                      }}
                    >
                      Sign Out
                    </div>
                  </motion.div>
                )}
              </AnimatePresence>
            </div>
          ) : (
            <>
              <Link to="/signin" className="nav-link" style={{ display: 'flex', alignItems: 'center', height: '100%' }}>Sign In</Link>
              <Link to="/signup" className="btn btn-primary" style={{ display: 'flex', alignItems: 'center', height: 'max-content' }}>Get Started</Link>
            </>
          )}
        </div>
      </motion.div>

      {/* Left Vertical Sidebar Trigger */}
      <motion.nav
        style={{
          background: 'rgba(15, 12, 41, 0.6)',
          backdropFilter: 'blur(12px)',
          borderRight: '1px solid rgba(255, 255, 255, 0.05)',
          position: 'fixed',
          top: 0,
          left: 0,
          bottom: 0,
          width: '80px',
          display: 'flex',
          flexDirection: 'column',
          alignItems: 'center',
          paddingTop: '20px',
          gap: '20px',
          zIndex: 1000
        }}
        initial={{ x: -100 }}
        animate={{ x: 0 }}
        transition={{ duration: 0.5, ease: "easeOut" }}
      >
        <div
          onClick={() => {
            setIsSidebarOpen(true);
            setShowHistory(false);
          }}
          style={{
            cursor: 'pointer',
            color: '#f8fafc',
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'center',
            width: '44px',
            height: '44px',
            borderRadius: '12px',
            background: 'rgba(255, 255, 255, 0.03)',
            transition: 'background 0.2s, transform 0.2s',
          }}
          onMouseEnter={(e) => {
            e.currentTarget.style.background = 'rgba(255, 255, 255, 0.08)';
            e.currentTarget.style.transform = 'scale(1.05)';
          }}
          onMouseLeave={(e) => {
            e.currentTarget.style.background = 'rgba(255, 255, 255, 0.03)';
            e.currentTarget.style.transform = 'scale(1)';
          }}
        >
          <FiMenu size={22} />
        </div>

        {/* Time Reverse Icon */}
        <div
          onClick={() => {
            setIsSidebarOpen(true);
            setShowHistory(true);
          }}
          style={{
            cursor: 'pointer',
            color: '#06b6d4',
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'center',
            width: '44px',
            height: '44px',
            borderRadius: '12px',
            background: 'rgba(255, 255, 255, 0.03)',
            transition: 'background 0.2s, transform 0.2s',
          }}
          onMouseEnter={(e) => {
            e.currentTarget.style.background = 'rgba(255, 255, 255, 0.08)';
            e.currentTarget.style.transform = 'scale(1.05)';
          }}
          onMouseLeave={(e) => {
            e.currentTarget.style.background = 'rgba(255, 255, 255, 0.03)';
            e.currentTarget.style.transform = 'scale(1)';
          }}
        >
          <FiClock size={22} />
        </div>
        {/* Connectors Icon */}
        <div
          onClick={() => {
            setIsSidebarOpen(false);
            setTimeout(() => setShowHistory(false), 300);
            navigate('/connectors');
          }}
          style={{
            cursor: 'pointer',
            color: '#d946ef',
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'center',
            width: '44px',
            height: '44px',
            borderRadius: '12px',
            background: 'rgba(255, 255, 255, 0.03)',
            transition: 'background 0.2s, transform 0.2s',
          }}
          onMouseEnter={(e) => {
            e.currentTarget.style.background = 'rgba(217, 70, 239, 0.12)';
            e.currentTarget.style.transform = 'scale(1.05)';
          }}
          onMouseLeave={(e) => {
            e.currentTarget.style.background = 'rgba(255, 255, 255, 0.03)';
            e.currentTarget.style.transform = 'scale(1)';
          }}
          title="Connectors"
        >
          <FiZap size={22} />
        </div>
      </motion.nav>

      {/* Sidebar */}
      <AnimatePresence>
        {isSidebarOpen && (
          <>
            <motion.div
              initial={{ opacity: 0 }}
              animate={{ opacity: 1 }}
              exit={{ opacity: 0 }}
              onClick={closeSidebar}
              style={{
                position: 'fixed',
                top: 0,
                left: 0,
                right: 0,
                bottom: 0,
                background: 'rgba(0, 0, 0, 0.6)',
                backdropFilter: 'blur(4px)',
                zIndex: 1050
              }}
            />
            <motion.div
              initial={{ x: '-100%' }}
              animate={{ x: 0 }}
              exit={{ x: '-100%' }}
              transition={{ type: 'spring', damping: 25, stiffness: 200 }}
              style={{
                position: 'fixed',
                top: 0,
                left: 0,
                bottom: 0,
                width: '300px',
                background: 'rgba(15, 12, 41, 0.95)',
                borderRight: '1px solid rgba(255, 255, 255, 0.1)',
                zIndex: 1100,
                padding: '24px',
                display: 'flex',
                flexDirection: 'column'
              }}
            >
              <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '30px' }}>
                <h2 style={{ fontSize: '1.2rem', color: '#f8fafc', fontWeight: '600', margin: 0 }}>
                  {showHistory ? "Prompting History" : "Menu"}
                </h2>
                <div
                  onClick={closeSidebar}
                  style={{ cursor: 'pointer', color: '#94a3b8', display: 'flex' }}
                >
                  <FiX size={24} />
                </div>
              </div>

              <div style={{ display: 'flex', flexDirection: 'column', gap: '12px', flex: 1, overflowY: 'auto' }}>
                {/* Menu Item: New Chat */}
                {!showHistory && (
                  <div
                    onClick={closeSidebar}
                    style={{
                      display: 'flex',
                      alignItems: 'center',
                      gap: '12px',
                      padding: '12px 16px',
                      borderRadius: '12px',
                      background: 'rgba(255, 255, 255, 0.03)',
                      cursor: 'pointer',
                      color: '#e2e8f0',
                      transition: 'all 0.2s ease',
                      border: '1px solid rgba(255, 255, 255, 0.05)'
                    }}
                    onMouseEnter={(e) => {
                      e.currentTarget.style.background = 'rgba(255, 255, 255, 0.08)';
                      e.currentTarget.style.borderColor = 'rgba(217, 70, 239, 0.3)';
                    }}
                    onMouseLeave={(e) => {
                      e.currentTarget.style.background = 'rgba(255, 255, 255, 0.03)';
                      e.currentTarget.style.borderColor = 'rgba(255, 255, 255, 0.05)';
                    }}
                  >
                    <FiMessageSquare size={18} color="#d946ef" style={{ minWidth: '18px' }} />
                    <span style={{ fontSize: '1rem', fontWeight: '500' }}>New Chat</span>
                  </div>
                )}

                {/* Menu Item: History Toggle (Time Reverse) */}
                <div
                  onClick={() => setShowHistory(!showHistory)}
                  style={{
                    display: 'flex',
                    alignItems: 'center',
                    gap: '12px',
                    padding: '12px 16px',
                    borderRadius: '12px',
                    background: 'rgba(255, 255, 255, 0.03)',
                    cursor: 'pointer',
                    color: '#e2e8f0',
                    transition: 'all 0.2s ease',
                    border: '1px solid rgba(255, 255, 255, 0.05)'
                  }}
                  onMouseEnter={(e) => {
                    e.currentTarget.style.background = 'rgba(255, 255, 255, 0.08)';
                    e.currentTarget.style.borderColor = 'rgba(217, 70, 239, 0.3)';
                  }}
                  onMouseLeave={(e) => {
                    e.currentTarget.style.background = 'rgba(255, 255, 255, 0.03)';
                    e.currentTarget.style.borderColor = 'rgba(255, 255, 255, 0.05)';
                  }}
                >
                  <FiClock size={18} color="#06b6d4" style={{ minWidth: '18px' }} />
                  <span style={{ fontSize: '1rem', fontWeight: '500' }}>Prompt History</span>
                </div>
                {/* Expanded History List */}
                <AnimatePresence>
                  {showHistory && (
                    <motion.div
                      initial={{ opacity: 0, height: 0 }}
                      animate={{ opacity: 1, height: 'auto' }}
                      exit={{ opacity: 0, height: 0 }}
                      style={{ display: 'flex', flexDirection: 'column', gap: '8px', overflowY: 'auto', paddingLeft: '12px' }}
                    >
                      {promptHistory.length === 0 ? (
                        <div style={{ color: '#94a3b8', fontSize: '0.9rem', textAlign: 'left', padding: '10px' }}>
                          No prompting history yet.
                        </div>
                      ) : (
                        promptHistory.map((item, index) => (
                          <div
                            key={index}
                            style={{
                              display: 'flex',
                              alignItems: 'center',
                              gap: '10px',
                              padding: '10px 12px',
                              borderRadius: '8px',
                              background: 'rgba(255, 255, 255, 0.01)',
                              cursor: 'pointer',
                              color: '#cbd5e1',
                              transition: 'all 0.2s ease',
                            }}
                            onClick={() => {
                              if (onSelectPrompt) onSelectPrompt({ ...(typeof item === 'string' ? { prompt: item } : item), ts: Date.now() });
                              closeSidebar();
                            }}
                            onMouseEnter={(e) => {
                              e.currentTarget.style.background = 'rgba(255, 255, 255, 0.05)';
                              e.currentTarget.color = '#f8fafc';
                            }}
                            onMouseLeave={(e) => {
                              e.currentTarget.style.background = 'rgba(255, 255, 255, 0.01)';
                              e.currentTarget.color = '#cbd5e1';
                            }}
                          >
                            <FiMessageSquare size={14} color="#a855f7" style={{ minWidth: '14px' }} />
                            <span style={{ fontSize: '0.85rem', whiteSpace: 'nowrap', overflow: 'hidden', textOverflow: 'ellipsis' }}>
                              {typeof item === 'string' ? item : item.prompt}
                            </span>
                          </div>
                        ))
                      )}
                    </motion.div>
                  )}
                </AnimatePresence>

                {/* Menu Item: Connectors */}
                {!showHistory && (
                  <div
                    onClick={() => {
                      closeSidebar();
                      navigate('/connectors');
                    }}
                    style={{
                      display: 'flex',
                      alignItems: 'center',
                      gap: '12px',
                      padding: '12px 16px',
                      borderRadius: '12px',
                      background: 'rgba(255, 255, 255, 0.03)',
                      cursor: 'pointer',
                      color: '#e2e8f0',
                      transition: 'all 0.2s ease',
                      border: '1px solid rgba(255, 255, 255, 0.05)'
                    }}
                    onMouseEnter={(e) => {
                      e.currentTarget.style.background = 'rgba(217, 70, 239, 0.08)';
                      e.currentTarget.style.borderColor = 'rgba(217, 70, 239, 0.3)';
                    }}
                    onMouseLeave={(e) => {
                      e.currentTarget.style.background = 'rgba(255, 255, 255, 0.03)';
                      e.currentTarget.style.borderColor = 'rgba(255, 255, 255, 0.05)';
                    }}
                  >
                    <FiZap size={18} color="#d946ef" style={{ minWidth: '18px' }} />
                    <div style={{ display: 'flex', flexDirection: 'column', gap: '1px' }}>
                      <span style={{ fontSize: '1rem', fontWeight: '500' }}>Connectors</span>
                      <span style={{ fontSize: '0.72rem', color: '#64748b' }}>MCP integrations</span>
                    </div>
                  </div>
                )}

              </div>
            </motion.div>
          </>
        )}
      </AnimatePresence>
    </>
  );
};

export default Navbar;
