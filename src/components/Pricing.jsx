import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { motion, AnimatePresence } from 'framer-motion';
import { FiZap, FiAward, FiBookOpen } from 'react-icons/fi';
import './Pricing.css';

const plansConfig = {
  PERSONAL: [
    {
      id: 'FREE',
      name: 'Free Tier',
      monthlyPrice: 0.00,
      annualPrice: 0.00,
      quota: 250,
      desc: 'Great for getting started and exploring features',
      features: ['250 AI Credits (~250k tokens)', 'Standard Response Speed', 'Community Support', 'Basic Chat History']
    },
    {
      id: 'PERSONAL_STANDARD',
      name: 'Personal Standard',
      monthlyPrice: 19.99,
      annualPrice: 16.99,
      quota: 5000,
      desc: 'Ideal for regular users seeking high model capacity',
      features: ['5,000 AI Credits (~5.0M tokens)', 'Standard Response Speed', 'Email Support', 'Gemini & ChatGPT Models Access']
    },
    {
      id: 'PERSONAL_PRO',
      name: 'Personal Pro',
      monthlyPrice: 179.99,
      annualPrice: 175.99,
      quota: 25000,
      desc: 'Designed for power users demanding high limits',
      features: ['25,000 AI Credits (~25M tokens)', 'Priority Response Speed', 'Priority Email Support', 'Access to Gemini Pro & Claude Sonnet']
    }
  ],
  EDUCATION: [
    {
      id: 'EDUCATION_STUDENT',
      name: 'Education Student',
      monthlyPrice: 9.99,
      annualPrice: 8.49,
      quota: 3000,
      desc: 'Affordable tier for verified students',
      features: ['3,000 AI Credits (~3.0M tokens)', 'Standard Response Speed', 'Email Support', 'Ideal for coursework']
    },
    {
      id: 'EDUCATION_RESEARCH',
      name: 'Education Research',
      monthlyPrice: 59.99,
      annualPrice: null, // N/A for annual
      quota: 20000,
      desc: 'Tailored for academics and research labs',
      features: ['20,000 AI Credits (~20M tokens)', 'Fast Response Speed', 'Priority Academic Support', 'Monthly billing cycle only']
    }
  ],
  ENTERPRISE: [
    {
      id: 'ENTERPRISE_TEAM',
      name: 'Enterprise Team',
      monthlyPrice: 49.99,
      annualPrice: 42.99,
      quota: 15000, // per seat
      desc: 'Collaborative AI workspace for teams',
      isPerSeat: true,
      features: ['15,000 AI Credits per seat (Pooled)', 'Dedicated seat administration', 'Shared Team workspaces', '24/7 Priority Support']
    },
    {
      id: 'ENTERPRISE_CUSTOM',
      name: 'Enterprise Custom',
      monthlyPrice: null,
      annualPrice: null,
      isCustom: true,
      quota: 50000, // per seat
      desc: 'Bespoke integration and customized quotas',
      isPerSeat: true,
      features: 
      ['50,000 AI Credits per seat (Pooled)', 'Enterprise integration', 'Dedicated infrastructure options', 'SLA guaranteed support']
    }
  ]
};

const Pricing = () => {
    const navigate = useNavigate();
    const [category, setCategory] = useState('PERSONAL');
    const [billingCycle, setBillingCycle] = useState('MONTHLY');
    
    // Seat states for Enterprise
    const [teamSeats, setTeamSeats] = useState(5);
    const [customSeats, setCustomSeats] = useState(10);
    const [customRate, setCustomRate] = useState(149); // custom rate per seat >= 149

    const handleSubscribe = (plan, seats, calculatedAmount) => {
        const user = localStorage.getItem('user');
        if (!user) {
            navigate('/signin');
            return;
        }

        // Determine correct billing cycle. (Education Research is monthly-only)
        const finalBilling = plan.id === 'EDUCATION_RESEARCH' ? 'MONTHLY' : billingCycle;
        const totalCredits = plan.isPerSeat ? plan.quota * seats : plan.quota;
        
        navigate('/checkout', {
            state: {
                tier: plan.id,
                billingCycle: finalBilling,
                seats: plan.isPerSeat ? seats : 1,
                amount: calculatedAmount.toFixed(2),
                planName: plan.name,
                credits: totalCredits
            }
        });
    };

    return (
        <section id="pricing" className="pricing-section" style={{ padding: '6rem 2rem', position: 'relative' }}>
            <h2 className="pricing-title" style={{ textAlign: 'center', fontSize: '3rem', marginBottom: '1.5rem', fontWeight: '800' }}>
                Flexible <span style={{ color: '#d946ef' }}>Pricing</span> Plans
            </h2>
            <p style={{ color: '#94a3b8', fontSize: '1.1rem', marginBottom: '3rem', textAlign: 'center', maxWidth: '600px', margin: '0 auto 3rem auto' }}>
                Select a plan tailored to your needs. Upgrade, downgrade, or cancel at any time.
            </p>

            {/* Category Tabs */}
            <div className="pricing-tabs-container">
                <button 
                    className={`pricing-tab-btn ${category === 'PERSONAL' ? 'active' : ''}`}
                    onClick={() => setCategory('PERSONAL')}
                >
                    <FiZap style={{ marginRight: '6px', verticalAlign: 'middle' }} /> Personal
                </button>
                <button 
                    className={`pricing-tab-btn ${category === 'EDUCATION' ? 'active' : ''}`}
                    onClick={() => setCategory('EDUCATION')}
                >
                    <FiBookOpen style={{ marginRight: '6px', verticalAlign: 'middle' }} /> Education
                </button>
                <button 
                    className={`pricing-tab-btn ${category === 'ENTERPRISE' ? 'active' : ''}`}
                    onClick={() => setCategory('ENTERPRISE')}
                >
                    <FiAward style={{ marginRight: '6px', verticalAlign: 'middle' }} /> Enterprise
                </button>
            </div>

            {/* Billing Toggle */}
            <div className="billing-toggle-container">
                <button 
                    className={`billing-toggle-btn ${billingCycle === 'MONTHLY' ? 'active' : ''}`}
                    onClick={() => setBillingCycle('MONTHLY')}
                >
                    Monthly
                </button>
                <button 
                    className={`billing-toggle-btn ${billingCycle === 'ANNUAL' ? 'active' : ''}`}
                    onClick={() => setBillingCycle('ANNUAL')}
                >
                    Annual
                    <span className="pricing-discount-badge">Save</span>
                </button>
            </div>

            {/* Plans Display */}
            <motion.div
                className="pricing-container"
                style={{ display: 'flex', justifyContent: 'center', gap: '2rem', flexWrap: 'wrap', minHeight: '450px' }}
                initial={{ opacity: 0 }}
                animate={{ opacity: 1 }}
                transition={{ duration: 0.4 }}
            >
                <AnimatePresence mode="wait">
                    {plansConfig[category].map((plan) => {
                        const isAnnualAvailable = plan.annualPrice !== null && plan.id !== 'FREE';
                        const currentCycle = plan.id === 'FREE' ? 'MONTHLY' : (plan.id === 'EDUCATION_RESEARCH' ? 'MONTHLY' : billingCycle);
                        
                        let unitPrice = currentCycle === 'ANNUAL' && isAnnualAvailable ? plan.annualPrice : plan.monthlyPrice;
                        if (plan.isCustom) {
                            unitPrice = customRate;
                        }

                        // Determine seats
                        let seats = 1;
                        if (plan.id === 'ENTERPRISE_TEAM') seats = teamSeats;
                        if (plan.id === 'ENTERPRISE_CUSTOM') seats = customSeats;

                        // Calculate total amount
                        let calculatedAmount = 0;
                        if (plan.id === 'FREE') {
                            calculatedAmount = 0.00;
                        } else if (currentCycle === 'ANNUAL') {
                            calculatedAmount = unitPrice * 12 * seats;
                        } else {
                            calculatedAmount = unitPrice * seats;
                        }

                        const isFeatured = plan.id === 'PERSONAL_STANDARD' || plan.id === 'EDUCATION_STUDENT' || plan.id === 'ENTERPRISE_TEAM';

                        return (
                            <motion.div
                                key={plan.id}
                                className={`pricing-card glass-panel ${isFeatured ? 'featured' : ''}`}
                                style={{
                                    padding: '2.5rem',
                                    flex: '1',
                                    minWidth: '320px',
                                    maxWidth: '360px',
                                    display: 'flex',
                                    flexDirection: 'column',
                                    gap: '1.5rem',
                                    position: 'relative',
                                    borderColor: isFeatured ? '#d946ef' : 'rgba(255,255,255,0.1)',
                                    boxShadow: isFeatured ? '0 0 30px rgba(217, 70, 239, 0.15)' : '0 8px 32px 0 rgba(0, 0, 0, 0.3)'
                                }}
                                initial={{ y: 30, opacity: 0 }}
                                animate={{ y: 0, opacity: 1 }}
                                exit={{ y: -30, opacity: 0 }}
                                transition={{ duration: 0.3 }}
                                whileHover={{ y: -10, transition: { duration: 0.2 } }}
                            >
                                {isFeatured && (
                                    <span style={{
                                        position: 'absolute',
                                        top: '-12px',
                                        left: '50%',
                                        transform: 'translateX(-50%)',
                                        background: 'linear-gradient(135deg, #d946ef, #3b82f6)',
                                        color: '#fff',
                                        fontSize: '0.8rem',
                                        fontWeight: 'bold',
                                        padding: '4px 12px',
                                        borderRadius: '20px',
                                        boxShadow: '0 4px 10px rgba(217, 70, 239, 0.3)'
                                    }}>
                                        Popular Choice
                                    </span>
                                )}

                                <h3 style={{ fontSize: '1.6rem', color: isFeatured ? '#d946ef' : '#fff', fontWeight: '700' }}>{plan.name}</h3>
                                <p style={{ color: '#94a3b8', fontSize: '0.9rem', minHeight: '40px' }}>{plan.desc}</p>
                                
                                <div style={{ margin: '1rem 0' }}>
                                    {plan.id === 'FREE' ? (
                                        <p className="price" style={{ fontSize: '2.8rem', fontWeight: '800' }}>$0.00</p>
                                    ) : plan.isCustom ? (
                                        <div>
                                            <p className="price" style={{ fontSize: '2.5rem', fontWeight: '800', marginBottom: '0.2rem' }}>
                                                Custom
                                            </p>
                                            <p style={{ color: '#94a3b8', fontSize: '0.85rem' }}>Bespoke billing ($149.00+ per seat)</p>
                                        </div>
                                    ) : (
                                        <div>
                                            <p className="price" style={{ fontSize: '2.8rem', fontWeight: '800', display: 'flex', alignItems: 'baseline', justifyContent: 'center' }}>
                                                ${unitPrice.toFixed(2)}
                                                <span style={{ fontSize: '1rem', color: '#94a3b8', marginLeft: '4px' }}>/mo</span>
                                            </p>
                                            {currentCycle === 'ANNUAL' && (
                                                <p style={{ color: '#34d399', fontSize: '0.85rem', fontWeight: '600', marginTop: '0.2rem' }}>
                                                    Billed annually (${(unitPrice * 12).toFixed(2)})
                                                </p>
                                            )}
                                            {plan.id === 'EDUCATION_RESEARCH' && billingCycle === 'ANNUAL' && (
                                                <p style={{ color: '#f59e0b', fontSize: '0.85rem', fontWeight: '500', marginTop: '0.2rem' }}>
                                                    (Annual rate N/A. Showing Monthly)
                                                </p>
                                            )}
                                        </div>
                                    )}
                                </div>

                                <ul style={{ listStyle: 'none', display: 'flex', flexDirection: 'column', gap: '0.8rem', color: '#cbd5e1', padding: 0, margin: '1rem 0', textAlign: 'left' }}>
                                    {plan.features.map((feat, idx) => (
                                        <li key={idx} style={{ display: 'flex', alignItems: 'center', gap: '10px', fontSize: '0.92rem' }}>
                                            <span style={{ color: '#34d399', fontWeight: 'bold' }}>✓</span>
                                            {feat}
                                        </li>
                                    ))}
                                </ul>

                                {/* Enterprise Custom Rate Input */}
                                {plan.isCustom && (
                                    <div className="seat-selector-container" style={{ marginBottom: '1rem' }}>
                                        <label htmlFor="custom-rate-input">Custom Price per Seat</label>
                                        <input
                                            id="custom-rate-input"
                                            className="custom-price-input"
                                            type="number"
                                            min="149"
                                            value={customRate}
                                            onChange={(e) => setCustomRate(Math.max(149, parseInt(e.target.value) || 149))}
                                        />
                                    </div>
                                )}

                                {/* Enterprise Seat Selector */}
                                {plan.isPerSeat && (
                                    <div className="seat-selector-container">
                                        <label>Seats: <span style={{ color: '#d946ef', fontWeight: 'bold' }}>{seats}</span> ({ (plan.quota * seats).toLocaleString() } Credits)</label>
                                        <div className="seat-input-row">
                                            <input
                                                type="range"
                                                min="1"
                                                max="100"
                                                value={seats}
                                                onChange={(e) => {
                                                    const val = parseInt(e.target.value);
                                                    if (plan.id === 'ENTERPRISE_TEAM') setTeamSeats(val);
                                                    if (plan.id === 'ENTERPRISE_CUSTOM') setCustomSeats(val);
                                                }}
                                            />
                                            <input
                                                type="number"
                                                min="1"
                                                max="100"
                                                value={seats}
                                                onChange={(e) => {
                                                    const val = Math.min(100, Math.max(1, parseInt(e.target.value) || 1));
                                                    if (plan.id === 'ENTERPRISE_TEAM') setTeamSeats(val);
                                                    if (plan.id === 'ENTERPRISE_CUSTOM') setCustomSeats(val);
                                                }}
                                            />
                                        </div>
                                    </div>
                                )}

                                {/* Summary details for Per Seat or Annual */}
                                {plan.id !== 'FREE' && (plan.isPerSeat || currentCycle === 'ANNUAL') && (
                                    <p style={{ fontSize: '0.9rem', color: '#94a3b8', margin: '0 0 1rem 0' }}>
                                        Total Billed: <span style={{ color: '#fff', fontWeight: 'bold' }}>${calculatedAmount.toFixed(2)}</span>
                                    </p>
                                )}

                                <button
                                    className={`btn ${isFeatured ? 'btn-primary' : 'btn-ghost'}`}
                                    style={{ marginTop: 'auto', width: '100%', border: isFeatured ? 'none' : '1px solid rgba(255,255,255,0.2)' }}
                                    onClick={() => handleSubscribe(plan, seats, calculatedAmount)}
                                >
                                    {plan.id === 'FREE' ? 'Choose Free Plan' : 'Subscribe Now'}
                                </button>
                            </motion.div>
                        );
                    })}
                </AnimatePresence>
            </motion.div>
        </section>
    );
};

export default Pricing;
