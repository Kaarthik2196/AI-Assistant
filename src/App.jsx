import React, { useState, useEffect } from 'react';
import { Routes, Route } from 'react-router-dom';
import Navbar from './components/Navbar';
import Hero from './components/Hero';
import Pricing from './components/Pricing';
import SignIn from './components/SignIn';
import SignUp from './components/SignUp';
import VerifyOTP from './components/VerifyOTP';
import Profile from './components/Profile';
import UpdateEmail from './components/UpdateEmail';
import ForgotPassword from './components/ForgotPassword';
import Checkout from './components/Checkout';
import PaymentHistory from './components/PaymentHistory';
import Connectors from './components/Connectors';
import { getApiUrl } from './config/api';
import './index.css';
import './App.css';

function App() {
  const [promptHistory, setPromptHistory] = useState([]);
  const [selectedPromptObj, setSelectedPromptObj] = useState(null);

  useEffect(() => {
    const fetchHistory = () => {
      const userStr = localStorage.getItem('user');
      if (userStr) {
        try {
          const userObj = JSON.parse(userStr);
          if (userObj && userObj.email) {
            fetch(getApiUrl(`/api/chat-history/?email=${userObj.email}`))
              .then(res => res.json())
              .then(data => {
                if (data.history) {
                  setPromptHistory(data.history);
                }
              })
              .catch(err => console.error("Error fetching history:", err));
          }
        } catch (e) {
          console.error("Failed to parse user in App.jsx", e);
        }
      }
    };
    
    fetchHistory();
    const interval = setInterval(fetchHistory, 10000);
    return () => clearInterval(interval);
  }, []);

  return (
    <div className="app-wrapper">
      <div className="noise-overlay"></div>
      <Navbar promptHistory={promptHistory} onSelectPrompt={setSelectedPromptObj} />
      <main className="main-content">
        <Routes>
          <Route path="/" element={<Hero setPromptHistory={setPromptHistory} selectedPromptObj={selectedPromptObj} />} />
          <Route path="/chat" element={<Hero setPromptHistory={setPromptHistory} selectedPromptObj={selectedPromptObj} />} />
          <Route path="/pricing" element={
            <div className="container" style={{ marginTop: '100px' }}>
              <Pricing />
            </div>
          } />
          <Route path="/signin" element={
            <div className="container" style={{ marginTop: '100px' }}>
              <SignIn />
            </div>
          } />
          <Route path="/signup" element={
            <div className="container" style={{ marginTop: '100px' }}>
              <SignUp />
            </div>
          } />
          <Route path="/verify-otp" element={
            <div className="container" style={{ marginTop: '100px' }}>
              <VerifyOTP />
            </div>
          } />
          <Route path="/profile" element={
            <div className="container" style={{ marginTop: '100px' }}>
              <Profile />
            </div>
          } />
          <Route path="/update-email" element={
            <div className="container" style={{ marginTop: '100px' }}>
              <UpdateEmail />
            </div>
          } />
          <Route path="/forgot-password" element={
            <div className="container" style={{ marginTop: '100px' }}>
              <ForgotPassword />
            </div>
          } />
          <Route path="/checkout" element={
            <div className="container" style={{ marginTop: '100px' }}>
              <Checkout />
            </div>
          } />
          <Route path="/history" element={
            <div className="container" style={{ marginTop: '100px' }}>
              <PaymentHistory />
            </div>
          } />
          <Route path="/connectors" element={<Connectors />} />
        </Routes>
      </main>
    </div>
  );
}

export default App;