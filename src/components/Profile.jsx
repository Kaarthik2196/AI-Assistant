import React, { useState } from 'react';
import { motion } from 'framer-motion';
import { FiUser, FiMail, FiCalendar, FiLock, FiEdit2, FiEye, FiEyeOff, FiCreditCard } from 'react-icons/fi';
import { useNavigate } from 'react-router-dom';
import { getApiUrl } from '../config/api';
import '../index.css';

const Profile = () => {
    const navigate = useNavigate();
    const [showPassword, setShowPassword] = useState(false);
    const [user] = useState(() => {
        const storedUser = localStorage.getItem('user');
        if (storedUser) {
            try {
                const parsedUser = JSON.parse(storedUser);
                if (parsedUser) {
                    return {
                        name: parsedUser.name || 'Anonymous User',
                        email: parsedUser.email || 'No email provided',
                        password: parsedUser.password || ''
                    };
                }
            } catch {
                console.error("Could not parse user details");
            }
        }
        return { name: 'User', email: 'user@example.com', password: '' };
    });

    const [quota, setQuota] = useState(null);
    const [quotaLoading, setQuotaLoading] = useState(true);

    React.useEffect(() => {
        if (user && user.email) {
            fetch(getApiUrl(`/api/quota/?email=${user.email}`))
                .then(res => res.json())
                .then(data => {
                    if (data && !data.error) {
                        setQuota(data);
                    }
                    setQuotaLoading(false);
                })
                .catch(err => {
                    console.error("Error fetching quota:", err);
                    setQuotaLoading(false);
                });
        } else {
            setQuotaLoading(false);
        }
    }, [user]);

    return (
        <div className="hero" style={{ minHeight: '100vh', display: 'flex', alignItems: 'center', justifyContent: 'center', position: 'relative', overflow: 'hidden' }}>
            <div className="glow-blob" style={{ top: '10%', left: '20%', filter: 'blur(100px)' }}></div>
            <div className="glow-blob" style={{ bottom: '10%', right: '20%', background: '#06b6d4', filter: 'blur(120px)' }}></div>
            
            <motion.div
                className="glass-panel"
                style={{ 
                    width: '100%', 
                    maxWidth: '500px', 
                    padding: '3rem', 
                    display: 'flex', 
                    flexDirection: 'column', 
                    alignItems: 'center',
                    borderTop: '1px solid rgba(255,255,255,0.2)',
                    borderLeft: '1px solid rgba(255,255,255,0.1)',
                    boxShadow: '0 25px 50px -12px rgba(0, 0, 0, 0.5)'
                }}
                initial={{ opacity: 0, y: 30, scale: 0.95 }}
                animate={{ opacity: 1, y: 0, scale: 1 }}
                transition={{ duration: 0.5, type: 'spring', damping: 25 }}
            >
                <div 
                    style={{
                        width: '100px',
                        height: '100px',
                        borderRadius: '50%',
                        background: 'linear-gradient(135deg, #d946ef, #8b5cf6)',
                        display: 'flex',
                        alignItems: 'center',
                        justifyContent: 'center',
                        color: '#fff',
                        fontSize: '3rem',
                        fontWeight: 'bold',
                        marginBottom: '1.5rem',
                        boxShadow: '0 10px 25px rgba(217, 70, 239, 0.4)',
                        textTransform: 'uppercase'
                    }}
                >
                    {user.name[0]}
                </div>

                <h2 style={{ fontSize: '2rem', fontWeight: 'bold', marginBottom: '0.5rem', color: '#f8fafc' }}>
                    My Profile
                </h2>
                <p style={{ color: '#94a3b8', marginBottom: '2.5rem', textAlign: 'center' }}>
                    Manage your personal information and account settings.
                </p>

                <div style={{ width: '100%', display: 'flex', flexDirection: 'column', gap: '1.5rem' }}>
                    {/* Name Field */}
                    <motion.div 
                        style={{ 
                            background: 'rgba(255, 255, 255, 0.03)', 
                            borderRadius: '16px', 
                            padding: '1.2rem',
                            border: '1px solid rgba(255,255,255,0.05)',
                            display: 'flex',
                            alignItems: 'center',
                            gap: '15px'
                        }}
                        whileHover={{ background: 'rgba(255, 255, 255, 0.05)', borderColor: 'rgba(255,255,255,0.1)' }}
                    >
                        <div style={{ background: 'rgba(217, 70, 239, 0.1)', padding: '12px', borderRadius: '12px', color: '#d946ef' }}>
                            <FiUser size={20} />
                        </div>
                        <div style={{ flex: 1 }}>
                            <p style={{ fontSize: '0.85rem', color: '#94a3b8', margin: '0 0 4px 0', fontWeight: '500' }}>Full Name</p>
                            <p style={{ fontSize: '1.1rem', color: '#f8fafc', margin: 0, fontWeight: '600' }}>{user.name}</p>
                        </div>
                    </motion.div>

                    {/* Email Field */}
                    <motion.div 
                        style={{ 
                            background: 'rgba(255, 255, 255, 0.03)', 
                            borderRadius: '16px', 
                            padding: '1.2rem',
                            border: '1px solid rgba(255,255,255,0.05)',
                            display: 'flex',
                            alignItems: 'center',
                            gap: '15px'
                        }}
                        whileHover={{ background: 'rgba(255, 255, 255, 0.05)', borderColor: 'rgba(255,255,255,0.1)' }}
                    >
                        <div style={{ background: 'rgba(6, 182, 212, 0.1)', padding: '12px', borderRadius: '12px', color: '#06b6d4' }}>
                            <FiMail size={20} />
                        </div>
                        <div style={{ flex: 1 }}>
                            <p style={{ fontSize: '0.85rem', color: '#94a3b8', margin: '0 0 4px 0', fontWeight: '500' }}>Email Address</p>
                            <p style={{ fontSize: '1.1rem', color: '#f8fafc', margin: 0, fontWeight: '600' }}>{user.email}</p>
                        </div>
                        <div 
                            style={{ padding: '8px', cursor: 'pointer', color: '#ef4444' }}
                            title="Update Email"
                            onClick={() => navigate('/update-email')}
                        >
                            <FiEdit2 size={18} />
                        </div>
                    </motion.div>

                    {/* Password Field */}
                    <motion.div 
                        style={{ 
                            background: 'rgba(255, 255, 255, 0.03)', 
                            borderRadius: '16px', 
                            padding: '1.2rem',
                            border: '1px solid rgba(255,255,255,0.05)',
                            display: 'flex',
                            alignItems: 'center',
                            gap: '15px'
                        }}
                        whileHover={{ background: 'rgba(255, 255, 255, 0.05)', borderColor: 'rgba(255,255,255,0.1)' }}
                    >
                        <div style={{ background: 'rgba(245, 158, 11, 0.1)', padding: '12px', borderRadius: '12px', color: '#f59e0b' }}>
                            <FiLock size={20} />
                        </div>
                        <div style={{ flex: 1 }}>
                            <p style={{ fontSize: '0.85rem', color: '#94a3b8', margin: '0 0 4px 0', fontWeight: '500' }}>Password</p>
                            {showPassword
                                ? <p style={{ fontSize: '1.05rem', color: '#f8fafc', margin: '2px 0 0 0', fontWeight: '600', letterSpacing: '1px', transition: 'all 0.2s' }}>
                                    {user.password || '(not available — please sign in again)'}
                                  </p>
                                : <p style={{ fontSize: '1.5rem', color: '#f8fafc', margin: '-5px 0 0 0', fontWeight: '600', letterSpacing: '4px', lineHeight: '20px', transition: 'all 0.2s' }}>••••••••</p>
                            }
                        </div>
                        <button
                            id="toggle-password-visibility"
                            onClick={() => setShowPassword(prev => !prev)}
                            title={showPassword ? 'Hide password' : 'Show password'}
                            style={{
                                background: 'none',
                                border: 'none',
                                cursor: 'pointer',
                                color: showPassword ? '#f59e0b' : '#64748b',
                                padding: '8px',
                                borderRadius: '8px',
                                display: 'flex',
                                alignItems: 'center',
                                transition: 'color 0.2s',
                                flexShrink: 0
                            }}
                            onMouseEnter={e => e.currentTarget.style.color = '#f59e0b'}
                            onMouseLeave={e => e.currentTarget.style.color = showPassword ? '#f59e0b' : '#64748b'}
                        >
                            {showPassword ? <FiEyeOff size={20} /> : <FiEye size={20} />}
                        </button>
                    </motion.div>

                    {/* Subscription & Quota Details */}
                    {quotaLoading ? (
                        <motion.div 
                            style={{ 
                                background: 'rgba(217, 70, 239, 0.03)', 
                                borderRadius: '24px', 
                                padding: '1.2rem',
                                border: '1px solid rgba(217, 70, 239, 0.15)',
                                color: '#94a3b8',
                                fontSize: '0.9rem',
                                textAlign: 'center'
                            }}
                        >
                            Loading subscription details...
                        </motion.div>
                    ) : quota ? (
                        <motion.div 
                            style={{ 
                                background: 'rgba(217, 70, 239, 0.03)', 
                                borderRadius: '24px', 
                                padding: '1.5rem',
                                border: '1px solid rgba(217, 70, 239, 0.15)',
                                display: 'flex',
                                flexDirection: 'column',
                                gap: '15px',
                                boxShadow: '0 8px 32px 0 rgba(217, 70, 239, 0.05)'
                            }}
                            whileHover={{ background: 'rgba(217, 70, 239, 0.05)', borderColor: 'rgba(217, 70, 239, 0.25)' }}
                        >
                            <div style={{ display: 'flex', alignItems: 'center', gap: '15px' }}>
                                <div style={{ background: 'rgba(217, 70, 239, 0.1)', padding: '12px', borderRadius: '12px', color: '#d946ef' }}>
                                    <FiCalendar size={20} />
                                </div>
                                <div style={{ flex: 1 }}>
                                    <p style={{ fontSize: '0.85rem', color: '#94a3b8', margin: '0 0 2px 0', fontWeight: '500' }}>Active Subscription</p>
                                    <p style={{ fontSize: '1.15rem', color: '#f8fafc', margin: 0, fontWeight: '700' }}>
                                        {quota.tier_display} 
                                        {quota.seats > 1 && ` (${quota.seats} seats)`}
                                    </p>
                                    <p style={{ fontSize: '0.8rem', color: '#94a3b8', margin: '2px 0 0 0', textTransform: 'capitalize' }}>
                                        {quota.billing_cycle.toLowerCase()} cycle
                                    </p>
                                </div>
                                <button
                                    onClick={() => navigate('/pricing')}
                                    style={{
                                        background: 'rgba(255, 255, 255, 0.08)',
                                        border: '1px solid rgba(255,255,255,0.1)',
                                        borderRadius: '20px',
                                        padding: '6px 14px',
                                        color: '#fff',
                                        fontSize: '0.8rem',
                                        fontWeight: '600',
                                        cursor: 'pointer',
                                        transition: 'all 0.2s'
                                    }}
                                    onMouseEnter={e => e.currentTarget.style.background = 'rgba(255, 255, 255, 0.15)'}
                                    onMouseLeave={e => e.currentTarget.style.background = 'rgba(255, 255, 255, 0.08)'}
                                >
                                    Change
                                </button>
                            </div>

                            {/* Credit Usage Progress Bar */}
                            <div style={{ marginTop: '5px' }}>
                                <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: '0.85rem', marginBottom: '8px' }}>
                                    <span style={{ color: '#cbd5e1', fontWeight: '500' }}>Remaining Credits</span>
                                    <span style={{ color: '#d946ef', fontWeight: '700' }}>
                                        {Math.round(quota.available_credits).toLocaleString()} / {
                                            (quota.tier === 'ENTERPRISE_TEAM' ? 12000 * quota.seats : 
                                             quota.tier === 'ENTERPRISE_CUSTOM' ? 40000 * quota.seats : 
                                             {'FREE': 200, 'PERSONAL_STANDARD': 3500, 'PERSONAL_PRO': 18000, 'EDUCATION_STUDENT': 2000, 'EDUCATION_RESEARCH': 15000}[quota.tier] || 200).toLocaleString()
                                        } Credits
                                    </span>
                                </div>
                                <div style={{ width: '100%', height: '8px', background: 'rgba(255, 255, 255, 0.1)', borderRadius: '10px', overflow: 'hidden' }}>
                                    <div style={{ 
                                        width: `${Math.min(100, Math.max(0, (quota.available_credits / (
                                            quota.tier === 'ENTERPRISE_TEAM' ? 12000 * quota.seats : 
                                            quota.tier === 'ENTERPRISE_CUSTOM' ? 40000 * quota.seats : 
                                            {'FREE': 200, 'PERSONAL_STANDARD': 3500, 'PERSONAL_PRO': 18000, 'EDUCATION_STUDENT': 2000, 'EDUCATION_RESEARCH': 15000}[quota.tier] || 200
                                        )) * 100))}%`, 
                                        height: '100%', 
                                        background: 'linear-gradient(to right, #d946ef, #3b82f6)',
                                        borderRadius: '10px',
                                        transition: 'width 0.5s ease-out'
                                    }}></div>
                                </div>
                            </div>
                        </motion.div>
                    ) : null}

                    {/* Payment History Field */}
                    <motion.div 
                        style={{ 
                            background: 'rgba(255, 255, 255, 0.03)', 
                            borderRadius: '16px', 
                            padding: '1.2rem',
                            border: '1px solid rgba(255,255,255,0.05)',
                            display: 'flex',
                            alignItems: 'center',
                            gap: '15px',
                            cursor: 'pointer'
                        }}
                        onClick={() => navigate('/history')}
                        whileHover={{ background: 'rgba(255, 255, 255, 0.05)', borderColor: 'rgba(255,255,255,0.1)' }}
                    >
                        <div style={{ background: 'rgba(16, 185, 129, 0.1)', padding: '12px', borderRadius: '12px', color: '#10b981' }}>
                            <FiCreditCard size={20} />
                        </div>
                        <div style={{ flex: 1 }}>
                            <p style={{ fontSize: '1.1rem', color: '#f8fafc', margin: 0, fontWeight: '600' }}>Payment History</p>
                            <p style={{ fontSize: '0.85rem', color: '#94a3b8', margin: '4px 0 0 0', fontWeight: '500' }}>View your past transactions</p>
                        </div>
                    </motion.div>
                </div>
            </motion.div>
        </div>
    );
};

export default Profile;
