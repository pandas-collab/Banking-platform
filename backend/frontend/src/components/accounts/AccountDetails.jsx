import React, { useEffect } from 'react';
import { useSelector, useDispatch } from 'react-redux';
import { fetchAccountDetails, clearError } from '../../store/slices/accountSlice';
import BalanceCard from './BalanceCard';
import MiniStatement from '../transactions/MiniStatement';

const AccountDetails = ({ accountId }) => {
  const dispatch = useDispatch();
  const { selectedAccount, loading, error } = useSelector(state => state.accounts);

  useEffect(() => {
    if (accountId) {
      dispatch(fetchAccountDetails(accountId));
    }
  }, [dispatch, accountId]);

  if (loading) {
    return (
      <div className="account-details loading">
        <div className="spinner"></div>
        <p>Loading account details...</p>
      </div>
    );
  }

  if (error) {
    return (
      <div className="account-details error">
        <div className="alert alert-error">
          <p>Error: {error}</p>
          <button onClick={() => dispatch(clearError())} className="btn btn-primary">
            Retry
          </button>
        </div>
      </div>
    );
  }

  if (!selectedAccount) {
    return (
      <div className="account-details">
        <p>No account selected or found.</p>
      </div>
    );
  }

  return (
    <div className="account-details">
      <div className="details-header">
        <h2>Account Details</h2>
      </div>

      <div className="details-content">
        <div className="balance-section">
          <BalanceCard accountId={accountId} />
        </div>

        <div className="transactions-section">
          <h3>Recent Transactions</h3>
          <MiniStatement accountId={accountId} />
        </div>
      </div>
    </div>
  );
};

export default AccountDetails;
