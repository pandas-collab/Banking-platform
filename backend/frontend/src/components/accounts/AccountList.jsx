import React, { useEffect, useState } from 'react';
import { useSelector, useDispatch } from 'react-redux';
import { fetchAccounts, selectAccount, clearError } from '../../store/slices/accountSlice';
import CreateAccount from './CreateAccount';

const AccountList = ({ onAccountSelect }) => {
  const dispatch = useDispatch();
  const { accounts, loading, error } = useSelector(state => state.accounts);
  const [showCreateModal, setShowCreateModal] = useState(false);

  useEffect(() => {
    dispatch(fetchAccounts());
  }, [dispatch]);

  const handleAccountClick = (account) => {
    dispatch(selectAccount(account));
    if (onAccountSelect) {
      onAccountSelect(account);
    }
  };

  const formatCurrency = (amount, currency = 'USD') => {
    return new Intl.NumberFormat('en-US', {
      style: 'currency',
      currency: currency
    }).format(amount);
  };

  const getStatusColor = (status) => {
    switch (status?.toLowerCase()) {
      case 'active': return 'green';
      case 'inactive': return 'orange';
      case 'closed': return 'red';
      case 'frozen': return 'blue';
      default: return 'gray';
    }
  };

  const handleCreateSuccess = () => {
    dispatch(fetchAccounts());
  };

  if (loading) {
    return (
      <div className="account-list loading">
        <div className="spinner"></div>
        <p>Loading accounts...</p>
      </div>
    );
  }

  return (
    <div className="account-list">
      <div className="list-header">
        <h2>My Accounts</h2>
        <button
          className="btn btn-primary"
          onClick={() => setShowCreateModal(true)}
        >
          Create Account
        </button>
      </div>

      {error && (
        <div className="alert alert-error">
          <p>{error}</p>
          <button onClick={() => dispatch(clearError())} className="close-btn">&times;</button>
        </div>
      )}

      <div className="accounts-grid">
        {accounts.map(account => (
          <div
            key={account.id}
            className="account-card"
            onClick={() => handleAccountClick(account)}
          >
            <div className="card-header">
              <div className="account-type">{account.account_type}</div>
              <div className={`status ${getStatusColor(account.status)}`}>
                {account.status}
              </div>
            </div>

            <div className="account-number">
              {account.account_number}
            </div>

            <div className="balance">
              <span className="label">Available Balance</span>
              <span className="amount">
                {formatCurrency(account.balance, account.currency)}
              </span>
            </div>

            <div className="card-footer">
              <span className="currency">{account.currency}</span>
              <span className="created-date">
                Opened: {new Date(account.created_at).toLocaleDateString()}
              </span>
            </div>
          </div>
        ))}
      </div>

      {accounts.length === 0 && !loading && (
        <div className="no-accounts">
          <p>No accounts found. Create your first account to get started.</p>
          <button
            className="btn btn-primary"
            onClick={() => setShowCreateModal(true)}
          >
            Create Account
          </button>
        </div>
      )}

      {showCreateModal && (
        <CreateAccount
          onClose={() => setShowCreateModal(false)}
          onSuccess={handleCreateSuccess}
        />
      )}
    </div>
  );
};

export default AccountList;
