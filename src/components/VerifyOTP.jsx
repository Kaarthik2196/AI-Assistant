import React, { useState } from 'react';
import { motion } from 'framer-motion';
import { useLocation, useNavigate } from 'react-router-dom';
import { getApiUrl } from '../config/api';
import '../index.css';

const VerifyOTP = () => {
    const [otp, setOtp] = useState('');
    const location = useLocation();
    const navigate = useNavigate();
    const email = location.state?.email;

    const handleSubmit = async (e) => {
        e.preventDefault();

        if (!email) {
            alert('Email is missing. Please sign up again.');
            navigate('/signup');
            return;
        }

        try {
            const response = await fetch(getApiUrl('/api/verify-otp/'), {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({ email, otp }),
            });

            const data = await response.json();

            if (response.ok) {
                alert('Verification successful! You can now sign in.');
                navigate('/signin');
            } else {
                alert(data.error || 'Verification failed');
            }
        } catch (error) {
            console.error('Error verifying OTP:', error);
            alert('Could not connect to the server.');
        }
    };

    return (
        <div className="hero" style={{ minHeight: '100vh', display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
            <div className="glow-blob"></div>
            <motion.div
                className="glass-panel"
                style={{ width: '100%', maxWidth: '400px', padding: '3rem', display: 'flex', flexDirection: 'column', alignItems: 'center' }}
                initial={{ opacity: 0, y: 30 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ duration: 0.6, ease: "easeOut" }}
            >
                <h2 style={{ fontSize: '2rem', fontWeight: 'bold', marginBottom: '1rem', color: '#fff' }}>Verify Email</h2>
                <p style={{ color: '#94a3b8', marginBottom: '2rem', textAlign: 'center' }}>
                    We've sent a 6-digit one-time password to {email || 'your email address'}.
                </p>
                <form onSubmit={handleSubmit} style={{ width: '100%', display: 'flex', flexDirection: 'column', gap: '1.5rem' }}>
                    <div className="input-group">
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
                                textAlign: 'center',
                                letterSpacing: '0.2rem'
                            }}
                            value={otp}
                            maxLength={6}
                            onChange={(e) => setOtp(e.target.value)}
                            required
                        />
                    </div>
                    <button type="submit" className="btn btn-primary" style={{ width: '100%', marginTop: '0.5rem', padding: '12px' }}>
                        Verify
                    </button>
                </form>
            </motion.div>
        </div>
    );
};

export default VerifyOTP;
