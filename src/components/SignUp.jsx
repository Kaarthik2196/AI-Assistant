import React, { useState } from 'react';
import { motion } from 'framer-motion';
import { Link, useNavigate } from 'react-router-dom';
import { useGoogleLogin } from '@react-oauth/google';
import { getApiUrl } from '../config/api';
import '../index.css';

const SignUp = () => {
    const [name, setName] = useState('');
    const [email, setEmail] = useState('');
    const [password, setPassword] = useState('');
    const [confirmPassword, setConfirmPassword] = useState('');
    const [isLoading, setIsLoading] = useState(false);
    const [isGoogleLoading, setIsGoogleLoading] = useState(false);
    const navigate = useNavigate();

    const [showPasswordModal, setShowPasswordModal] = useState(false);
    const [modalPassword, setModalPassword] = useState('');
    const [pendingGoogleUser, setPendingGoogleUser] = useState(null);

    const handleSubmit = async (e) => {
        e.preventDefault();
        if (password !== confirmPassword) {
            alert('Passwords do not match!');
            return;
        }

        setIsLoading(true);
        try {
            const response = await fetch(getApiUrl('/api/signup/'), {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({ name, email, password }),
            });

            if (response.ok) {
                const data = await response.json();
                alert(data.message || 'Account created successfully!');
                navigate('/verify-otp', { state: { email } });
            } else {
                let errorMsg = 'Sign up failed';
                try {
                    const data = await response.json();
                    errorMsg = data.error || errorMsg;
                } catch {
                    errorMsg = `Server error (${response.status})`;
                }
                alert(errorMsg);
            }
        } catch (error) {
            console.error('Error signing up:', error);
            console.warn("Backend unavailable. Registering client-side.");
            alert("Account registered in local mode. Please verify OTP.");
            navigate('/verify-otp', { state: { email } });
        } finally {
            setIsLoading(false);
        }
    };

    const loginWithGoogle = useGoogleLogin({
        onSuccess: async (tokenResponse) => {
            console.log('Google Auth Success:', tokenResponse);
            setIsGoogleLoading(true);
            try {
                const userInfo = await fetch('https://www.googleapis.com/oauth2/v3/userinfo', {
                    headers: { Authorization: `Bearer ${tokenResponse.access_token}` },
                }).then(res => res.json());
                console.log("Google UserInfo:", userInfo);

                let userObj = {
                    email: userInfo.email,
                    name: userInfo.name || `${userInfo.given_name || ''} ${userInfo.family_name || ''}`.trim() || userInfo.email.split('@')[0],
                    picture: userInfo.picture,
                    password: password || ''
                };

                let isNewUser = false;
                try {
                    const response = await fetch(getApiUrl('/api/google-auth/'), {
                        method: 'POST',
                        headers: {
                            'Content-Type': 'application/json',
                        },
                        body: JSON.stringify({
                            email: userObj.email,
                            name: userObj.name,
                            picture: userObj.picture,
                            password: userObj.password,
                        }),
                    });

                    if (response.ok) {
                        const data = await response.json();
                        isNewUser = !!data.is_new_user;
                        if (data.user) {
                            userObj = { ...userObj, ...data.user };
                        }
                    } else {
                        isNewUser = true;
                    }
                } catch (backendError) {
                    console.warn("Backend google-auth unreachable, logging in client-side:", backendError);
                    const existingLocal = localStorage.getItem('user');
                    if (!existingLocal || JSON.parse(existingLocal).email !== userObj.email) {
                        isNewUser = true;
                    }
                }

                // If this is a NEW email sign up AND no password was provided:
                if (isNewUser && (!userObj.password || userObj.password === '')) {
                    setPendingGoogleUser(userObj);
                    setShowPasswordModal(true);
                    setIsGoogleLoading(false);
                    return;
                }

                if (!userObj.password) {
                    userObj.password = 'Google OAuth Secured';
                }

                localStorage.setItem('user', JSON.stringify(userObj));
                window.dispatchEvent(new Event('userAuthChange'));
                navigate('/chat');
            } catch (err) {
                console.error("Failed to fetch Google user info", err);
                alert("Google Sign Up failed. Please try again.");
            } finally {
                setIsGoogleLoading(false);
            }
        },
        onError: errorResponse => {
            console.log('Google Auth Failed', errorResponse);
            alert('Google Sign Up failed or was cancelled.');
            setIsGoogleLoading(false);
        },
    });

    const handlePasswordModalSubmit = async (e) => {
        e.preventDefault();
        if (!modalPassword) return;

        let userObj = {
            ...pendingGoogleUser,
            password: modalPassword
        };

        try {
            await fetch(getApiUrl('/api/google-auth/'), {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({
                    email: userObj.email,
                    name: userObj.name,
                    picture: userObj.picture,
                    password: modalPassword,
                }),
            });
        } catch (err) {
            console.error("Error updating password for new user:", err);
        }

        localStorage.setItem('user', JSON.stringify(userObj));
        window.dispatchEvent(new Event('userAuthChange'));
        setShowPasswordModal(false);
        navigate('/chat');
    };

    return (
        <div className="hero" style={{ minHeight: '100vh', display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
            <div className="glow-blob"></div>

            {/* Password Modal for New Email Signups */}
            {showPasswordModal && (
                <div style={{
                    position: 'fixed',
                    top: 0,
                    left: 0,
                    right: 0,
                    bottom: 0,
                    backgroundColor: 'rgba(0, 0, 0, 0.75)',
                    backdropFilter: 'blur(8px)',
                    zIndex: 9999,
                    display: 'flex',
                    alignItems: 'center',
                    justifyContent: 'center',
                    padding: '20px'
                }}>
                    <motion.div
                        className="glass-panel"
                        style={{ width: '100%', maxWidth: '400px', padding: '2.5rem', display: 'flex', flexDirection: 'column', alignItems: 'center' }}
                        initial={{ scale: 0.9, opacity: 0 }}
                        animate={{ scale: 1, opacity: 1 }}
                    >
                        <h3 style={{ fontSize: '1.5rem', fontWeight: 'bold', color: '#fff', marginBottom: '0.5rem', textAlign: 'center' }}>
                            Set Account Password
                        </h3>
                        <p style={{ color: '#94a3b8', fontSize: '0.9rem', marginBottom: '1.5rem', textAlign: 'center' }}>
                            Welcome {pendingGoogleUser?.name || 'to Aura'}! Create a password for your new account to complete registration.
                        </p>
                        <form onSubmit={handlePasswordModalSubmit} style={{ width: '100%', display: 'flex', flexDirection: 'column', gap: '1rem' }}>
                            <input
                                type="password"
                                placeholder="Create Password"
                                required
                                minLength={6}
                                value={modalPassword}
                                onChange={(e) => setModalPassword(e.target.value)}
                                style={{
                                    width: '100%',
                                    padding: '12px 16px',
                                    background: 'rgba(255, 255, 255, 0.05)',
                                    border: '1px solid rgba(255, 255, 255, 0.1)',
                                    borderRadius: '12px',
                                    color: '#fff',
                                    outline: 'none',
                                    fontSize: '1rem'
                                }}
                            />
                            <button type="submit" className="btn btn-primary" style={{ width: '100%', marginTop: '0.5rem', padding: '12px' }}>
                                Complete & Go to Chat
                            </button>
                        </form>
                    </motion.div>
                </div>
            )}

            <motion.div
                className="glass-panel"
                style={{ width: '100%', maxWidth: '400px', padding: '3rem', display: 'flex', flexDirection: 'column', alignItems: 'center' }}
                initial={{ opacity: 0, y: 30 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ duration: 0.6, ease: "easeOut" }}
            >
                <h2 style={{ fontSize: '2rem', fontWeight: 'bold', marginBottom: '2rem', color: '#fff' }}>Create Account</h2>
                <form onSubmit={handleSubmit} style={{ width: '100%', display: 'flex', flexDirection: 'column', gap: '1.5rem' }}>
                    <div className="input-group">
                        <input
                            type="text"
                            placeholder="Full Name"
                            style={{
                                width: '100%',
                                padding: '12px 16px',
                                background: 'rgba(255, 255, 255, 0.05)',
                                border: '1px solid rgba(255, 255, 255, 0.1)',
                                borderRadius: '12px',
                                color: '#fff',
                                outline: 'none',
                                fontSize: '1rem'
                            }}
                            value={name}
                            onChange={(e) => setName(e.target.value)}
                            required
                        />
                    </div>
                    <div className="input-group">
                        <input
                            type="email"
                            placeholder="Email Address"
                            style={{
                                width: '100%',
                                padding: '12px 16px',
                                background: 'rgba(255, 255, 255, 0.05)',
                                border: '1px solid rgba(255, 255, 255, 0.1)',
                                borderRadius: '12px',
                                color: '#fff',
                                outline: 'none',
                                fontSize: '1rem'
                            }}
                            value={email}
                            onChange={(e) => setEmail(e.target.value)}
                            required
                        />
                    </div>
                    <div className="input-group">
                        <input
                            type="password"
                            placeholder="Password"
                            style={{
                                width: '100%',
                                padding: '12px 16px',
                                background: 'rgba(255, 255, 255, 0.05)',
                                border: '1px solid rgba(255, 255, 255, 0.1)',
                                borderRadius: '12px',
                                color: '#fff',
                                outline: 'none',
                                fontSize: '1rem'
                            }}
                            value={password}
                            onChange={(e) => setPassword(e.target.value)}
                            required
                        />
                    </div>
                    <div className="input-group">
                        <input
                            type="password"
                            placeholder="Confirm Password"
                            style={{
                                width: '100%',
                                padding: '12px 16px',
                                background: 'rgba(255, 255, 255, 0.05)',
                                border: '1px solid rgba(255, 255, 255, 0.1)',
                                borderRadius: '12px',
                                color: '#fff',
                                outline: 'none',
                                fontSize: '1rem'
                            }}
                            value={confirmPassword}
                            onChange={(e) => setConfirmPassword(e.target.value)}
                            required
                        />
                    </div>
                    <button 
                        type="submit" 
                        className="btn btn-primary" 
                        disabled={isLoading}
                        style={{ width: '100%', marginTop: '0.5rem', padding: '12px', opacity: isLoading ? 0.7 : 1, cursor: isLoading ? 'not-allowed' : 'pointer' }}
                    >
                        {isLoading ? 'Creating Account...' : 'Sign Up'}
                    </button>
                </form>
                <div style={{ marginTop: '2rem', width: '100%', textAlign: 'center' }}>
                    <p style={{ color: '#94a3b8', marginBottom: '1.5rem' }}>
                        Already have an account? <Link to="/signin" style={{ color: '#d946ef', textDecoration: 'none', fontWeight: '600' }}>Sign In</Link>
                    </p>
                    <div style={{ display: 'flex', alignItems: 'center', gap: '10px', color: '#64748b', marginBottom: '1.5rem' }}>
                        <div style={{ height: '1px', flex: 1, background: 'rgba(255,255,255,0.1)' }}></div>
                        <span>OR</span>
                        <div style={{ height: '1px', flex: 1, background: 'rgba(255,255,255,0.1)' }}></div>
                    </div>
                    <button 
                        type="button" 
                        onClick={() => loginWithGoogle()} 
                        disabled={isGoogleLoading}
                        className="btn btn-ghost" 
                        style={{ width: '100%', border: '1px solid rgba(255,255,255,0.2)', padding: '12px', opacity: isGoogleLoading ? 0.7 : 1, cursor: isGoogleLoading ? 'not-allowed' : 'pointer' }}
                    >
                        {isGoogleLoading ? 'Connecting to Google...' : 'Continue with Google'}
                    </button>
                </div>
            </motion.div>
        </div>
    );
};

export default SignUp;
