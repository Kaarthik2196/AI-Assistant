import React, { useEffect, useState } from 'react';
import { getApiUrl } from '../config/api';
import './PaymentHistory.css';

const PaymentHistory = () => {
    const [transactions, setTransactions] = useState([]);
    const [loading, setLoading] = useState(true);
    const [error, setError] = useState('');

    useEffect(() => {
        const fetchHistory = async () => {
            try {
                const user = JSON.parse(localStorage.getItem('user'));
                if (!user || !user.email) {
                    throw new Error("You must be logged in to view history.");
                }

                const res = await fetch(getApiUrl(`/api/payments/history/?email=${encodeURIComponent(user.email)}`));
                const data = await res.json();

                if (!res.ok) throw new Error(data.error || 'Failed to fetch history');

                setTransactions(data.transactions);
            } catch (err) {
                setError(err.message);
            } finally {
                setLoading(false);
            }
        };

        fetchHistory();
    }, []);

    if (loading) return <div className="history-container"><div className="loader">Loading history...</div></div>;
    if (error) return <div className="history-container"><div className="error-message">{error}</div></div>;

    return (
        <div className="history-container">
            <div className="history-card">
                <div className="history-header">
                    <h2>Payment History</h2>
                    <p>Your recent transactions</p>
                </div>

                {transactions.length === 0 ? (
                    <div className="no-transactions">No transactions found.</div>
                ) : (
                    <div className="transaction-list">
                        {transactions.map(txn => (
                            <div key={txn.id} className="transaction-item">
                                <div className="txn-left">
                                    <div className="txn-method">{txn.method}</div>
                                    <div className="txn-date">{new Date(txn.date).toLocaleDateString()} {new Date(txn.date).toLocaleTimeString()}</div>
                                    <div className="txn-id">ID: {txn.id}</div>
                                </div>
                                <div className="txn-right">
                                    <div className={`txn-amount ${txn.status.toLowerCase()}`}>
                                        ${txn.amount.toFixed(2)}
                                    </div>
                                    <div className={`txn-status ${txn.status.toLowerCase()}`}>
                                        {txn.status}
                                    </div>
                                </div>
                            </div>
                        ))}
                    </div>
                )}
            </div>
        </div>
    );
};

export default PaymentHistory;
