import React from 'react';

const BalanceCard = ({ account, loading = false }) => {
  if (loading) {
    return (
      <div className="balance-card loading">
        <div className="loading-placeholder">Loading balance...</div>
      </div>
    );
  }

  if (!account) {
    return (
      <div className="balance-card error">
        <div className="error-message">Account not found</div>
      </div>
    );
  }

  const formatCurrency = (amount) => {
    return new Intl.NumberFormat('en-US', {
      style: 'currency',
      currency: account.currency || 'USD'
    }).format(amount || 0);
  };

  return (
    <div className="balance-card">
      <div className="card-header">
        <h3>{account.account_type} Account</h3>
        <span className="account-number">****{account.account_number?.slice(-4)}</span>
      </div>
      <div className="balance-display">
        <div className="current-balance">
          <label>Available Balance</label>
          <span className="amount">{formatCurrency(account.balance)}</span>
        </div>
        <div className="account-status">
          <span className={`status ${account.status?.toLowerCase()}`}>
            {account.status}
          </span>
        </div>
      </div>
      <div className="card-footer">
        <small>Last updated: {new Date(account.updated_at).toLocaleString()}</small>
      </div>
    </div>
  );
};

export default BalanceCard;
