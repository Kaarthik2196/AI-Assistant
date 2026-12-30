import React, { useState } from 'react';
import { motion } from 'framer-motion';
import { useNavigate } from 'react-router-dom';
import { getApiUrl } from '../config/api';
import '../index.css';

const UpdateEmail = () => {
    const [newEmail, setNewEmail] = useState('');
    const [otp, setOtp] = useState('');
    const [otpRequested, setOtpRequested] = useState(false);
    const navigate = useNavigate();

    const handleGenerateOTP = async () => {
        const storedUser = localStorage.getItem('user');
        if (!storedUser) {
            alert('You must be signed in to do this.');
            return;
        }
        const user = JSON.parse(storedUser);

        try {
            const response = await fetch(getApiUrl('/api/generate-email-update-otp/'), {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ old_email: user.email, new_email: newEmail }),
            });

            const data = await response.json();
            if (response.ok) {
                setOtpRequested(true);
            } else {
                alert(data.error || 'Failed to generate OTP');
            }
        } catch (error) {
            console.error('Error:', error);
            alert('Could not connect to the server.');
        }
    };

    const handleSaveNewEmail = async () => {
        const storedUser = localStorage.getItem('user');
        if (!storedUser) return;
        const user = JSON.parse(storedUser);

        try {
            const response = await fetch(getApiUrl('/api/update-email/'), {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ 
                    old_email: user.email, 
                    new_email: newEmail,
                    otp: otp 
                }),
            });

            const data = await response.json();
            if (response.ok) {
                localStorage.setItem('user', JSON.stringify({ name: user.name, email: newEmail }));
                window.location.href = '/profile';
            } else {
                alert(data.error || 'Failed to update email');
            }
        } catch (error) {
            console.error('Error:', error);
            alert('Could not connect to the server.');
        }
    };

    const handleSubmit = (e) => {
        e.preventDefault();
        if (!otpRequested) {
            handleGenerateOTP();
        } else {
            handleSaveNewEmail();
        }
    };

    return (
        <div className="hero" style={{ minHeight: '100vh', display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
            <div className="glow-blob" style={{ background: '#ef4444' }}></div>
            <motion.div
                className="glass-panel"
                style={{ width: '100%', maxWidth: '400px', padding: '3rem', display: 'flex', flexDirection: 'column', alignItems: 'center' }}
                initial={{ opacity: 0, scale: 0.95 }}
                animate={{ opacity: 1, scale: 1 }}
                transition={{ duration: 0.4 }}
            >
                <div 
                    style={{
                        width: '60px',
                        height: '60px',
                        borderRadius: '50%',
                        background: 'rgba(239, 68, 68, 0.1)',
                        display: 'flex',
                        alignItems: 'center',
                        justifyContent: 'center',
                        color: '#ef4444',
                        marginBottom: '1rem'
                    }}
                >
                    <svg stroke="currentColor" fill="none" strokeWidth="2" viewBox="0 0 24 24" strokeLinecap="round" strokeLinejoin="round" height="28" width="28" xmlns="http://www.w3.org/2000/svg"><path d="M11 4H4a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h14a2 2 0 0 0 2-2v-7"></path><path d="M18.5 2.5a2.121 2.121 0 0 1 3 3L12 15l-4 1 1-4 9.5-9.5z"></path></svg>
                </div>
                
                <h2 style={{ fontSize: '1.5rem', fontWeight: 'bold', marginBottom: '2rem', color: '#fff' }}>Update Email Area</h2>
                
                <form onSubmit={handleSubmit} style={{ width: '100%', display: 'flex', flexDirection: 'column', gap: '1.5rem' }}>
                    <div className="input-group">
                        <input
                            type="email"
                            placeholder="Enter new email address"
                            style={{
                                width: '100%',
                                padding: '12px 16px',
                                background: 'rgba(255, 255, 255, 0.05)',
                                border: '1px solid rgba(255, 255, 255, 0.1)',
                                borderRadius: '12px',
                                color: otpRequested ? '#94a3b8' : '#fff',
                                outline: 'none',
                                fontSize: '1rem',
                                pointerEvents: otpRequested ? 'none' : 'auto'
                            }}
                            value={newEmail}
                            onChange={(e) => setNewEmail(e.target.value)}
                            required
                            readOnly={otpRequested}
                        />
                    </div>

                    {otpRequested && (
                        <motion.div 
                            className="input-group"
                            initial={{ opacity: 0, height: 0 }}
                            animate={{ opacity: 1, height: 'auto' }}
                            transition={{ duration: 0.3 }}
                        >
                            <input
                                type="text"
                                placeholder="Enter 6-digit OTP"
                                style={{
                                    width: '100%',
                                    padding: '12px 16px',
                                    background: 'rgba(255, 255, 255, 0.05)',
                                    border: '1px solid rgba(255, 255, 255, 0.1)',
                                    borderRadius: '12px',
                                    color: '#fff',
                                    outline: 'none',
                                    fontSize: '1rem',
                                    letterSpacing: '2px',
                                    textAlign: 'center'
                                }}
                                value={otp}
                                onChange={(e) => setOtp(e.target.value)}
                                required
                                maxLength="6"
                            />
                        </motion.div>
                    )}
                    
                    <button type="submit" style={{ 
                        width: '100%', 
                        marginTop: '0.5rem', 
                        padding: '12px',
                        background: '#ef4444',
                        color: 'white',
                        border: 'none',
                        borderRadius: '12px',
                        fontWeight: 'bold',
                        cursor: 'pointer',
                        transition: 'background 0.2s'
                    }}
                    onMouseEnter={(e) => e.target.style.background = '#dc2626'}
                    onMouseLeave={(e) => e.target.style.background = '#ef4444'}
                    >
                        {otpRequested ? "Save New Email" : "Generate OTP"}
                    </button>

                    <button type="button" 
                        onClick={() => navigate('/profile')}
                        style={{ 
                        width: '100%', 
                        padding: '12px',
                        background: 'transparent',
                        color: '#94a3b8',
                        border: '1px solid rgba(255,255,255,0.1)',
                        borderRadius: '12px',
                        fontWeight: 'bold',
                        cursor: 'pointer',
                        transition: 'all 0.2s'
                    }}
                    onMouseEnter={(e) => e.target.style.background = 'rgba(255,255,255,0.05)'}
                    onMouseLeave={(e) => e.target.style.background = 'transparent'}
                    >
                        Cancel
                    </button>
                </form>
            </motion.div>
        </div>
    );
};

export default UpdateEmail;
