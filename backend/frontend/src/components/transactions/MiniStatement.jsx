import React, { useEffect, useState } from 'react';
import { useSelector, useDispatch } from 'react-redux';
import { fetchMiniStatement, clearMiniStatement } from '../../store/slices/transactionSlice';

const MiniStatement = ({ accountId }) => {
  const dispatch = useDispatch();
  const { miniStatement, loading, error } = useSelector(state => state.transactions);
  const [showDetails, setShowDetails] = useState({});

  useEffect(() => {
    if (accountId) {
      dispatch(fetchMiniStatement(accountId));
    }

    return () => {
      dispatch(clearMiniStatement());
    };
  }, [dispatch, accountId]);

  const formatCurrency = (amount) => {
    return new Intl.NumberFormat('en-US', {
      style: 'currency',
      currency: 'USD'
    }).format(Math.abs(amount));
  };

  const formatDate = (dateString) => {
    return new Date(dateString).toLocaleDateString('en-US', {
      month: 'short',
      day: 'numeric',
      year: 'numeric'
    });
  };

  const formatTime = (dateString) => {
    return new Date(dateString).toLocaleTimeString('en-US', {
      hour: '2-digit',
      minute: '2-digit'
    });
  };

  const getTransactionType = (amount) => {
    return amount >= 0 ? 'credit' : 'debit';
  };

  const toggleDetails = (transactionId) => {
    setShowDetails(prev => ({
      ...prev,
      [transactionId]: !prev[transactionId]
    }));
  };

  if (!accountId) {
    return (
      <div className="mini-statement">
        <p>Please select an account to view transactions.</p>
      </div>
    );
  }

  if (loading) {
    return (
      <div className="mini-statement loading">
        <div className="spinner"></div>
        <p>Loading transactions...</p>
      </div>
    );
  }

  if (error) {
    return (
      <div className="mini-statement error">
        <div className="alert alert-error">
          <p>Error loading transactions: {error}</p>
        </div>
      </div>
    );
  }

  if (!miniStatement || !miniStatement.transactions) {
    return (
      <div className="mini-statement">
        <p>No transactions found for this account.</p>
      </div>
    );
  }

  const { account_info, transactions, summary } = miniStatement;

  return (
    <div className="mini-statement">
      <div className="statement-header">
        <h3>Mini Statement</h3>
        <div className="account-info">
          <div className="info-item">
            <span className="label">Account:</span>
            <span className="value">{account_info?.account_number}</span>
          </div>
          <div className="info-item">
            <span className="label">Balance:</span>
            <span className="value">{formatCurrency(account_info?.balance || 0)}</span>
          </div>
        </div>
      </div>

      {summary && (
        <div className="transaction-summary">
          <div className="summary-grid">
            <div className="summary-item credit">
              <span className="label">Total Credits</span>
              <span className="value">{formatCurrency(summary.total_credits)}</span>
              <span className="count">({summary.credit_count} transactions)</span>
            </div>
            <div className="summary-item debit">
              <span className="label">Total Debits</span>
              <span className="value">{formatCurrency(summary.total_debits)}</span>
              <span className="count">({summary.debit_count} transactions)</span>
            </div>
          </div>
        </div>
      )}

      <div className="transactions-list">
        {transactions.map(transaction => (
          <div key={transaction.id} className={`transaction-item ${getTransactionType(transaction.amount)}`}>
            <div className="transaction-main" onClick={() => toggleDetails(transaction.id)}>
              <div className="transaction-info">
                <div className="description">
                  <span className="type">{transaction.transaction_type}</span>
                  <span className="desc">{transaction.description}</span>
                </div>
                <div className="date-time">
                  <span className="date">{formatDate(transaction.created_at)}</span>
                  <span className="time">{formatTime(transaction.created_at)}</span>
                </div>
              </div>

              <div className="transaction-amount">
                <span className={`amount ${getTransactionType(transaction.amount)}`}>
                  {transaction.amount >= 0 ? '+' : '-'}{formatCurrency(transaction.amount)}
                </span>
                <span className="balance">Bal: {formatCurrency(transaction.balance_after)}</span>
              </div>

              <div className="expand-icon">
                <span className={showDetails[transaction.id] ? 'expanded' : ''}></span>
              </div>
            </div>

            {showDetails[transaction.id] && (
              <div className="transaction-details">
                <div className="details-grid">
                  <div className="detail-item">
                    <span className="label">Reference:</span>
                    <span className="value">{transaction.reference_number}</span>
                  </div>
                  <div className="detail-item">
                    <span className="label">Status:</span>
                    <span className={`status ${transaction.status?.toLowerCase()}`}>
                      {transaction.status}
                    </span>
                  </div>
                  {transaction.from_account && (
                    <div className="detail-item">
                      <span className="label">From:</span>
                      <span className="value">{transaction.from_account}</span>
                    </div>
                  )}
                  {transaction.to_account && (
                    <div className="detail-item">
                      <span className="label">To:</span>
                      <span className="value">{transaction.to_account}</span>
                    </div>
                  )}
                  {transaction.category && (
                    <div className="detail-item">
                      <span className="label">Category:</span>
                      <span className="value">{transaction.category}</span>
                    </div>
                  )}
                  {transaction.notes && (
                    <div className="detail-item">
                      <span className="label">Notes:</span>
                      <span className="value">{transaction.notes}</span>
                    </div>
                  )}
                </div>
              </div>
            )}
          </div>
        ))}
      </div>

      {transactions.length === 0 && (
        <div className="no-transactions">
          <p>No recent transactions found.</p>
        </div>
      )}

      <div className="statement-footer">
        <p className="disclaimer">
          This mini statement shows the last {transactions.length} transactions.
          For a complete statement, please visit your nearest branch or download from online banking.
        </p>
      </div>
    </div>
  );
};

export default MiniStatement;
