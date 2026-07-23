import React, { useEffect } from 'react';
import { useSelector, useDispatch } from 'react-redux';
import { fetchAccountDetails } from '../../store/slices/accountSlice';

const BalanceCard = ({ accountId }) => {
  const dispatch = useDispatch();
  const { selectedAccount, loading, error } = useSelector(state => state.accounts);

  useEffect(() => {
    if (accountId) {
      dispatch(fetchAccountDetails(accountId));
    }
  }, [dispatch, accountId]);

  if (loading) {
    return (
      <div className="balance-card loading">
        <div className="spinner"></div>
        <p>Loading balance...</p>
      </div>
    );
  }

  if (error) {
    return (
      <div className="balance-card error">
        <p>Error loading balance: {error}</p>
      </div>
    );
  }

  if (!selectedAccount) {
    return (
      <div className="balance-card">
        <p>No account selected</p>
      </div>
    );
  }

  const formatCurrency = (amount) => {
    return new Intl.NumberFormat('en-US', {
      style: 'currency',
      currency: selectedAccount.currency || 'USD'
    }).format(amount);
  };

  return (
    <div className="balance-card">
      <div className="card-header">
        <h3>Account Balance</h3>
        <span className="account-type">{selectedAccount.account_type}</span>
      </div>
      <div className="balance-amount">
        <span className="currency-symbol">{selectedAccount.currency || 'USD'}</span>
        <span className="amount">{formatCurrency(selectedAccount.balance)}</span>
      </div>
      <div className="account-info">
        <div className="info-item">
          <span className="label">Account Number:</span>
          <span className="value">{selectedAccount.account_number}</span>
        </div>
        <div className="info-item">
          <span className="label">Status:</span>
          <span className={`status ${selectedAccount.status?.toLowerCase()}`}>
            {selectedAccount.status}
          </span>
        </div>
        <div className="info-item">
          <span className="label">Available Balance:</span>
          <span className="value">{formatCurrency(selectedAccount.available_balance || selectedAccount.balance)}</span>
        </div>
      </div>
    </div>
  );
};

export default BalanceCard;
