import React, { useEffect } from 'react';
import { useDispatch, useSelector } from 'react-redux';
import { fetchAccounts, selectAccount } from '../../store/slices/accountSlice';

const AccountList = ({ onAccountSelect }) => {
  const dispatch = useDispatch();
  const { accounts, loading, error } = useSelector(state => state.accounts);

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
    }).format(amount || 0);
  };

  if (loading) {
    return <div className="loading">Loading accounts...</div>;
  }

  if (error) {
    return <div className="error">Error: {error}</div>;
  }

  if (accounts.length === 0) {
    return (
      <div className="no-accounts">
        <p>No accounts found. Create your first account to get started.</p>
      </div>
    );
  }

  return (
    <div className="account-list">
      <h2>Your Accounts</h2>
      <div className="accounts-grid">
        {accounts.map((account) => (
          <div
            key={account.id}
            className="account-item"
            onClick={() => handleAccountClick(account)}
          >
            <div className="account-header">
              <span className="account-type">{account.account_type}</span>
              <span className={`status ${account.status?.toLowerCase()}`}>
                {account.status}
              </span>
            </div>
            <div className="account-number">
              ****{account.account_number?.slice(-4)}
            </div>
            <div className="account-balance">
              {formatCurrency(account.balance, account.currency)}
            </div>
            <div className="account-currency">
              {account.currency}
            </div>
          </div>
        ))}
      </div>
    </div>
  );
};

export default AccountList;
