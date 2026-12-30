import React, { useState } from 'react';
import './Pricing.css'; // We'll add modal styles here

const PaymentModal = ({ plan, amount, onClose, onConfirm }) => {
    const [formData, setFormData] = useState({
        name: '',
        cardNumber: '',
        expiry: '',
        cvv: ''
    });

    const handleChange = (e) => {
        setFormData({ ...formData, [e.target.name]: e.target.value });
    };

    const handleSubmit = (e) => {
        e.preventDefault();
        onConfirm({ ...formData, amount, plan });
    };

    return (
        <div className="modal-overlay">
            <div className="modal-content">
                <h3>Subscribe to {plan}</h3>
                <p className="modal-price">Total: ${amount}</p>
                <form onSubmit={handleSubmit}>
                    <div className="form-group">
                        <label>Cardholder Name</label>
                        <input
                            type="text"
                            name="name"
                            value={formData.name}
                            onChange={handleChange}
                            required
                        />
                    </div>
                    <div className="form-group">
                        <label>Card Number</label>
                        <input
                            type="text"
                            name="cardNumber"
                            value={formData.cardNumber}
                            onChange={handleChange}
                            maxLength="16"
                            placeholder="1234 5678 9101 1121"
                            required
                        />
                    </div>
                    <div className="form-row">
                        <div className="form-group">
                            <label>Expiry</label>
                            <input
                                type="text"
                                name="expiry"
                                value={formData.expiry}
                                onChange={handleChange}
                                placeholder="MM/YY"
                                maxLength="5"
                                required
                            />
                        </div>
                        <div className="form-group">
                            <label>CVV</label>
                            <input
                                type="text"
                                name="cvv"
                                value={formData.cvv}
                                onChange={handleChange}
                                maxLength="3"
                                required
                            />
                        </div>
                    </div>
                    <div className="modal-actions">
                        <button type="button" className="btn btn-ghost" onClick={onClose}>Cancel</button>
                        <button type="submit" className="btn btn-primary">Pay ${amount}</button>
                    </div>
                </form>
            </div>
        </div>
    );
};

export default PaymentModal;
