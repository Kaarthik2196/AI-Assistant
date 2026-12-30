import React, { useState } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { useNavigate } from 'react-router-dom';
import { FiMail, FiLock, FiKey } from 'react-icons/fi';
import { getApiUrl } from '../config/api';
import '../index.css';

const ForgotPassword = () => {
    const navigate = useNavigate();
    const [step, setStep] = useState(1); // 1 = email, 2 = otp + new password
    const [email, setEmail] = useState('');
    const [otp, setOtp] = useState('');
    const [newPassword, setNewPassword] = useState('');
    const [confirmPassword, setConfirmPassword] = useState('');
    const [loading, setLoading] = useState(false);
    const [message, setMessage] = useState('');
    const [error, setError] = useState('');

    const handleSendOTP = async (e) => {
        e.preventDefault();
        setLoading(true);
        setError('');
        setMessage('');
        try {
            const res = await fetch(getApiUrl('/api/forgot-password/'), {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ email }),
            });
            const data = await res.json();
            if (res.ok) {
                setMessage(data.message);
                setStep(2);
            } else {
                setError(data.error || 'Something went wrong.');
            }
        } catch {
            setError('Could not connect to the server.');
        } finally {
            setLoading(false);
        }
    };

    const handleResetPassword = async (e) => {
        e.preventDefault();
        setError('');
        setMessage('');

        if (newPassword !== confirmPassword) {
            setError('Passwords do not match.');
            return;
        }
        if (newPassword.length < 8) {
            setError('Password must be at least 8 characters.');
            return;
        }

        setLoading(true);
        try {
            const res = await fetch(getApiUrl('/api/reset-password/'), {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ email, otp, new_password: newPassword }),
            });
            const data = await res.json();
            if (res.ok) {
                setMessage(data.message);
                setTimeout(() => navigate('/signin'), 2000);
            } else {
                setError(data.error || 'Reset failed.');
            }
        } catch {
            setError('Could not connect to the server.');
        } finally {
            setLoading(false);
        }
    };

    const inputStyle = {
        width: '100%',
        padding: '12px 16px 12px 44px',
        background: 'rgba(255,255,255,0.05)',
        border: '1px solid rgba(255,255,255,0.1)',
        borderRadius: '12px',
        color: '#fff',
        outline: 'none',
        fontSize: '1rem',
        boxSizing: 'border-box',
    };

    const iconWrapStyle = {
        position: 'absolute',
        left: '14px',
        top: '50%',
        transform: 'translateY(-50%)',
        color: '#64748b',
        pointerEvents: 'none',
    };

    return (
        <div className="hero" style={{ minHeight: '100vh', display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
            <div className="glow-blob" style={{ background: '#8b5cf6' }}></div>

            <motion.div
                className="glass-panel"
                style={{ width: '100%', maxWidth: '420px', padding: '3rem', display: 'flex', flexDirection: 'column', alignItems: 'center' }}
                initial={{ opacity: 0, scale: 0.95 }}
                animate={{ opacity: 1, scale: 1 }}
                transition={{ duration: 0.4 }}
            >
                {/* Icon */}
                <div style={{
                    width: '64px', height: '64px', borderRadius: '50%',
                    background: 'rgba(139,92,246,0.15)',
                    display: 'flex', alignItems: 'center', justifyContent: 'center',
                    color: '#8b5cf6', marginBottom: '1.25rem'
                }}>
                    <FiKey size={28} />
                </div>

                <h2 style={{ fontSize: '1.6rem', fontWeight: '700', color: '#f8fafc', marginBottom: '0.4rem' }}>
                    {step === 1 ? 'Forgot Password' : 'Reset Password'}
                </h2>
                <p style={{ color: '#94a3b8', marginBottom: '2rem', textAlign: 'center', fontSize: '0.95rem' }}>
                    {step === 1
                        ? "Enter your email and we'll send you a one-time code."
                        : `Enter the OTP sent to ${email} and choose a new password.`}
                </p>

                {/* Step indicator */}
                <div style={{ display: 'flex', gap: '8px', marginBottom: '2rem' }}>
                    {[1, 2].map(s => (
                        <div key={s} style={{
                            height: '4px', width: '40px', borderRadius: '99px',
                            background: step >= s ? '#8b5cf6' : 'rgba(255,255,255,0.1)',
                            transition: 'background 0.3s'
                        }} />
                    ))}
                </div>

                <AnimatePresence mode="wait">
                    {step === 1 ? (
                        <motion.form
                            key="step1"
                            onSubmit={handleSendOTP}
                            style={{ width: '100%', display: 'flex', flexDirection: 'column', gap: '1.25rem' }}
                            initial={{ opacity: 0, x: -20 }}
                            animate={{ opacity: 1, x: 0 }}
                            exit={{ opacity: 0, x: 20 }}
                            transition={{ duration: 0.25 }}
                        >
                            <div style={{ position: 'relative' }}>
                                <span style={iconWrapStyle}><FiMail size={17} /></span>
                                <input
                                    id="forgot-email"
                                    type="email"
                                    placeholder="Enter your email address"
                                    style={inputStyle}
                                    value={email}
                                    onChange={e => setEmail(e.target.value)}
                                    required
                                />
                            </div>

                            {error && <p style={{ color: '#f87171', fontSize: '0.9rem', margin: 0 }}>{error}</p>}
                            {message && <p style={{ color: '#4ade80', fontSize: '0.9rem', margin: 0 }}>{message}</p>}

                            <button
                                id="send-otp-btn"
                                type="submit"
                                disabled={loading}
                                style={{
                                    width: '100%', padding: '13px', borderRadius: '12px',
                                    background: '#8b5cf6', color: '#fff', border: 'none',
                                    fontWeight: '700', fontSize: '1rem', cursor: loading ? 'not-allowed' : 'pointer',
                                    opacity: loading ? 0.7 : 1, transition: 'all 0.2s'
                                }}
                            >
                                {loading ? 'Sending…' : 'Send OTP'}
                            </button>

                            <button type="button" onClick={() => navigate('/signin')}
                                style={{
                                    background: 'none', border: 'none', color: '#94a3b8',
                                    fontSize: '0.9rem', cursor: 'pointer', textAlign: 'center'
                                }}
                            >
                                ← Back to Sign In
                            </button>
                        </motion.form>
                    ) : (
                        <motion.form
                            key="step2"
                            onSubmit={handleResetPassword}
                            style={{ width: '100%', display: 'flex', flexDirection: 'column', gap: '1.25rem' }}
                            initial={{ opacity: 0, x: 20 }}
                            animate={{ opacity: 1, x: 0 }}
                            exit={{ opacity: 0, x: -20 }}
                            transition={{ duration: 0.25 }}
                        >
                            <div style={{ position: 'relative' }}>
                                <span style={iconWrapStyle}><FiKey size={17} /></span>
                                <input
                                    id="reset-otp"
                                    type="text"
                                    placeholder="6-digit OTP"
                                    style={{ ...inputStyle, letterSpacing: '4px', textAlign: 'center' }}
                                    value={otp}
                                    onChange={e => setOtp(e.target.value)}
                                    maxLength={6}
                                    required
                                />
                            </div>

                            <div style={{ position: 'relative' }}>
                                <span style={iconWrapStyle}><FiLock size={17} /></span>
                                <input
                                    id="new-password"
                                    type="password"
                                    placeholder="New password (min 8 chars)"
                                    style={inputStyle}
                                    value={newPassword}
                                    onChange={e => setNewPassword(e.target.value)}
                                    required
                                />
                            </div>

                            <div style={{ position: 'relative' }}>
                                <span style={iconWrapStyle}><FiLock size={17} /></span>
                                <input
                                    id="confirm-password"
                                    type="password"
                                    placeholder="Confirm new password"
                                    style={inputStyle}
                                    value={confirmPassword}
                                    onChange={e => setConfirmPassword(e.target.value)}
                                    required
                                />
                            </div>

                            {error && <p style={{ color: '#f87171', fontSize: '0.9rem', margin: 0 }}>{error}</p>}
                            {message && <p style={{ color: '#4ade80', fontSize: '0.9rem', margin: 0 }}>{message}</p>}

                            <button
                                id="reset-password-btn"
                                type="submit"
                                disabled={loading}
                                style={{
                                    width: '100%', padding: '13px', borderRadius: '12px',
                                    background: '#8b5cf6', color: '#fff', border: 'none',
                                    fontWeight: '700', fontSize: '1rem', cursor: loading ? 'not-allowed' : 'pointer',
                                    opacity: loading ? 0.7 : 1, transition: 'all 0.2s'
                                }}
                            >
                                {loading ? 'Resetting…' : 'Reset Password'}
                            </button>

                            <button type="button" onClick={() => setStep(1)}
                                style={{
                                    background: 'none', border: 'none', color: '#94a3b8',
                                    fontSize: '0.9rem', cursor: 'pointer', textAlign: 'center'
                                }}
                            >
                                ← Use a different email
                            </button>
                        </motion.form>
                    )}
                </AnimatePresence>
            </motion.div>
        </div>
    );
};

export default ForgotPassword;
