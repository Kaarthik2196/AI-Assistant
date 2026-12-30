import React, { useState } from 'react';
import { useNavigate, useLocation } from 'react-router-dom';
import { getApiUrl } from '../config/api';
import './Checkout.css';

const Checkout = () => {
    const location = useLocation();
    
    // Extract parameters passed from the Pricing page
    const [amount] = useState(location.state?.amount || '10.00');
    const [tier] = useState(location.state?.tier || 'PERSONAL_STANDARD');
    const [billingCycle] = useState(location.state?.billingCycle || 'MONTHLY');
    const [seats] = useState(location.state?.seats || 1);
    const [credits] = useState(location.state?.credits || 3500);
    const [planName] = useState(location.state?.planName || 'Personal Standard');

    const isFreePlan = parseFloat(amount) === 0.00;

    const [methodType, setMethodType] = useState('CARD');
    
    // Card State
    const [cardNumber, setCardNumber] = useState('');
    const [expiry, setExpiry] = useState('');
    const [cvc, setCvc] = useState('');
    
    // UPI State
    const [upiId, setUpiId] = useState('');
    
    // Netbanking State
    const [bankName, setBankName] = useState('HDFC');

    const [loading, setLoading] = useState(false);
    const [message, setMessage] = useState('');
    const [error, setError] = useState('');
    const navigate = useNavigate();

    const handlePayment = async (e) => {
        e.preventDefault();
        setLoading(true);
        setError('');
        setMessage('');

        try {
            const user = JSON.parse(localStorage.getItem('user'));
            if (!user || !user.email) {
                throw new Error("You must be logged in to make a payment.");
            }

            let tokenData = { payment_method_id: null, identifier: 'Free Subscription' };

            // Only run tokenization if it's a paid plan
            if (!isFreePlan) {
                const payload = {
                    email: user.email,
                    method_type: methodType
                };

                if (methodType === 'CARD') {
                    payload.card_number = cardNumber;
                    const [month, year] = expiry.split('/');
                    payload.exp_month = month?.trim();
                    payload.exp_year = year?.trim();
                    payload.cvc = cvc;
                } else if (methodType === 'UPI') {
                    payload.upi_id = upiId;
                } else if (methodType === 'NETBANKING') {
                    payload.bank_name = bankName;
                }

                // Step 1: Tokenize
                const tokenizeRes = await fetch(getApiUrl('/api/payments/tokenize/'), {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify(payload)
                });

                tokenData = await tokenizeRes.json();
                if (!tokenizeRes.ok) throw new Error(tokenData.error || 'Failed to process payment details');
            }

            // Step 2: Charge / Subscribe
            const chargePayload = {
                email: user.email,
                amount: amount,
                payment_method_id: tokenData.payment_method_id,
                tier: tier,
                billing_cycle: billingCycle,
                seats: seats
            };

            const chargeRes = await fetch(getApiUrl('/api/payments/charge/'), {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify(chargePayload)
            });

            const chargeData = await chargeRes.json();
            if (!chargeRes.ok) throw new Error(chargeData.error || 'Failed to process subscription');

            if (isFreePlan) {
                setMessage(`Free plan activated successfully!`);
            } else {
                setMessage(`Payment of $${amount} was successful via ${tokenData.identifier}! Txn ID: ${chargeData.transaction_id}`);
            }

            setTimeout(() => {
                navigate('/history');
            }, 3000);

        } catch (err) {
            setError(err.message);
        } finally {
            setLoading(false);
        }
    };

    return (
        <div className="checkout-container">
            <div className="checkout-card">
                <div className="checkout-header">
                    <h2>{isFreePlan ? 'Confirm Subscription' : 'Secure Checkout'}</h2>
                    <p>{isFreePlan ? 'Activate your free subscription plan' : 'Select your preferred payment method'}</p>
                </div>

                {error && <div className="checkout-alert error">{error}</div>}
                {message && <div className="checkout-alert success">{message}</div>}

                {/* Order Summary Box */}
                <div className="order-summary-box">
                    <h3>Order Summary</h3>
                    <div className="summary-row">
                        <span className="summary-label">Plan</span>
                        <span className="summary-value" style={{ fontWeight: 'bold' }}>{planName}</span>
                    </div>
                    <div className="summary-row">
                        <span className="summary-label">Billing Cycle</span>
                        <span className="summary-value" style={{ textTransform: 'capitalize' }}>
                            {billingCycle.toLowerCase()}
                        </span>
                    </div>
                    {seats > 1 && (
                        <div className="summary-row">
                            <span className="summary-label">Seats</span>
                            <span className="summary-value">{seats} seats</span>
                        </div>
                    )}
                    <div className="summary-row">
                        <span className="summary-label">Credits Allocated</span>
                        <span className="summary-value highlight">
                            {credits.toLocaleString()} AI Credits
                        </span>
                    </div>
                    <div className="summary-row" style={{ borderTop: '1px solid rgba(255,255,255,0.08)', paddingTop: '10px', marginTop: '10px' }}>
                        <span className="summary-label" style={{ color: '#fff', fontWeight: 'bold' }}>Total Due</span>
                        <span className="summary-value highlight" style={{ fontSize: '1.1rem' }}>
                            ${parseFloat(amount).toFixed(2)}
                        </span>
                    </div>
                </div>

                {isFreePlan ? (
                    <form onSubmit={handlePayment} className="checkout-form">
                        <div style={{ textAlign: 'center', padding: '10px 0', color: '#9ca3af', fontSize: '0.95rem' }}>
                            No billing information is required for the Free Tier.
                        </div>
                        <button type="submit" className="checkout-btn" disabled={loading}>
                            {loading ? 'Activating...' : 'Activate Free Plan'}
                        </button>
                    </form>
                ) : (
                    <>
                        <div className="payment-tabs">
                            <button 
                                className={`tab-btn ${methodType === 'CARD' ? 'active' : ''}`}
                                onClick={() => setMethodType('CARD')}
                            >
                                Card
                            </button>
                            <button 
                                className={`tab-btn ${methodType === 'UPI' ? 'active' : ''}`}
                                onClick={() => setMethodType('UPI')}
                            >
                                UPI
                            </button>
                            <button 
                                className={`tab-btn ${methodType === 'NETBANKING' ? 'active' : ''}`}
                                onClick={() => setMethodType('NETBANKING')}
                            >
                                Netbanking
                            </button>
                        </div>

                        <form onSubmit={handlePayment} className="checkout-form">
                            <div className="form-group amount-group" style={{ display: 'none' }}>
                                <label>Amount (USD)</label>
                                <input
                                    type="number"
                                    value={amount}
                                    readOnly
                                />
                            </div>
                            
                            {methodType === 'CARD' && (
                                <div className="method-fields fade-in">
                                    <div className="form-group">
                                        <label>Credit / Debit Card Number</label>
                                        <input
                                            type="text"
                                            placeholder="0000 0000 0000 0000"
                                            value={cardNumber}
                                            onChange={(e) => setCardNumber(e.target.value)}
                                            maxLength="19"
                                            required
                                        />
                                    </div>

                                    <div className="form-row">
                                        <div className="form-group half">
                                            <label>Expiry (MM/YY)</label>
                                            <input
                                                type="text"
                                                placeholder="MM/YY"
                                                value={expiry}
                                                onChange={(e) => setExpiry(e.target.value)}
                                                maxLength="5"
                                                required
                                            />
                                        </div>
                                        <div className="form-group half">
                                            <label>CVC</label>
                                            <input
                                                type="password"
                                                placeholder="123"
                                                value={cvc}
                                                onChange={(e) => setCvc(e.target.value)}
                                                maxLength="4"
                                                required
                                            />
                                        </div>
                                    </div>
                                </div>
                            )}

                            {methodType === 'UPI' && (
                                <div className="method-fields fade-in">
                                    <div className="form-group">
                                        <label>UPI ID / VPA</label>
                                        <input
                                            type="text"
                                            placeholder="username@bank"
                                            value={upiId}
                                            onChange={(e) => setUpiId(e.target.value)}
                                            required
                                        />
                                        <small className="helper-text">You will receive a collect request on your UPI app.</small>
                                    </div>
                                </div>
                            )}

                            {methodType === 'NETBANKING' && (
                                <div className="method-fields fade-in">
                                    <div className="form-group">
                                        <label>Select Bank</label>
                                        <select 
                                            value={bankName}
                                            onChange={(e) => setBankName(e.target.value)}
                                            required
                                            className="bank-select"
                                        >
                                            <option value="" disabled>Select your bank...</option>
                                            <option value="State Bank of India">State Bank of India (SBI)</option>
                                            <option value="HDFC Bank">HDFC Bank</option>
                                            <option value="ICICI Bank">ICICI Bank</option>
                                            <option value="Axis Bank">Axis Bank</option>
                                            <option value="Kotak Mahindra Bank">Kotak Mahindra Bank</option>
                                            <option value="Punjab National Bank">Punjab National Bank (PNB)</option>
                                            <option value="Bank of Baroda">Bank of Baroda (BOB)</option>
                                            <option value="Canara Bank">Canara Bank</option>
                                            <option value="Union Bank of India">Union Bank of India</option>
                                            <option value="IndusInd Bank">IndusInd Bank</option>
                                            <option value="Yes Bank">Yes Bank</option>
                                            <option value="IDFC First Bank">IDFC First Bank</option>
                                            <option value="Bank of India">Bank of India</option>
                                            <option value="Indian Bank">Indian Bank</option>
                                            <option value="Central Bank of India">Central Bank of India</option>
                                            <option value="Federal Bank">Federal Bank</option>
                                            <option value="South Indian Bank">South Indian Bank</option>
                                            <option value="Standard Chartered Bank">Standard Chartered Bank</option>
                                            <option value="Citi Bank">Citi Bank</option>
                                            <option value="HSBC Bank">HSBC Bank</option>
                                        </select>
                                    </div>
                                </div>
                            )}

                            <button type="submit" className="checkout-btn" disabled={loading}>
                                {loading ? 'Processing...' : `Pay $${parseFloat(amount).toFixed(2)}`}
                            </button>
                            <p className="secure-badge">
                                <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"><rect x="3" y="11" width="18" height="11" rx="2" ry="2"></rect><path d="M7 11V7a5 5 0 0 1 10 0v4"></path></svg>
                                End-to-End Encrypted via Custom Vault
                            </p>
                        </form>
                    </>
                )}
            </div>
        </div>
    );
};

export default Checkout;
