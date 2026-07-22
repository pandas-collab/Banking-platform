import React, { useEffect } from 'react';
import { useDispatch, useSelector } from 'react-redux';
import { fetchAccountDetails } from '../../store/slices/accountSlice';
import BalanceCard from './BalanceCard';

const AccountDetails = ({ accountId }) => {
  const dispatch = useDispatch();
  const { selectedAccount, loading, error } = useSelector(state => state.accounts);

  useEffect(() => {
    if (accountId) {
      dispatch(fetchAccountDetails(accountId));
    }
  }, [dispatch, accountId]);

  if (loading) {
    return <div className="loading">Loading account details...</div>;
  }

  if (error) {
    return <div className="error">Error: {error}</div>;
  }

  if (!selectedAccount) {
    return <div className="no-data">No account selected</div>;
  }

  return (
    <div className="account-details">
      <BalanceCard account={selectedAccount} />

      <div className="account-info">
        <h3>Account Information</h3>
        <div className="info-grid">
          <div className="info-item">
            <label>Account Number:</label>
            <span>{selectedAccount.account_number}</span>
          </div>
          <div className="info-item">
            <label>Account Type:</label>
            <span>{selectedAccount.account_type}</span>
          </div>
          <div className="info-item">
            <label>Status:</label>
            <span className={`status ${selectedAccount.status?.toLowerCase()}`}>
              {selectedAccount.status}
            </span>
          </div>
          <div className="info-item">
            <label>Currency:</label>
            <span>{selectedAccount.currency}</span>
          </div>
          <div className="info-item">
            <label>Created:</label>
            <span>{new Date(selectedAccount.created_at).toLocaleDateString()}</span>
          </div>
        </div>
      </div>
    </div>
  );
};

export default AccountDetails;
