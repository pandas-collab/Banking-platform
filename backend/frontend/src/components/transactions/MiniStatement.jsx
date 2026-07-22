import React, { useEffect } from 'react';
import { useDispatch, useSelector } from 'react-redux';
import { fetchTransactions } from '../../store/slices/transactionSlice';

const MiniStatement = ({ accountId, limit = 5 }) => {
  const dispatch = useDispatch();
  const { transactions, loading, error } = useSelector(state => state.transactions);

  useEffect(() => {
    if (accountId) {
      dispatch(fetchTransactions({ accountId, limit }));
    }
  }, [dispatch, accountId, limit]);

  const formatCurrency = (amount, currency = 'USD') => {
    return new Intl.NumberFormat('en-US', {
      style: 'currency',
      currency: currency
    }).format(Math.abs(amount) || 0);
  };

  const getTransactionType = (transaction) => {
    if (transaction.type === 'TRANSFER') {
      return transaction.from_account_id === accountId ? 'Outgoing Transfer' : 'Incoming Transfer';
    }
    return transaction.type;
  };

  const getAmountClass = (transaction) => {
    if (transaction.type === 'TRANSFER') {
      return transaction.from_account_id === accountId ? 'debit' : 'credit';
    }
    return transaction.amount < 0 ? 'debit' : 'credit';
  };

  if (loading) {
    return <div className="loading">Loading transactions...</div>;
  }

  if (error) {
    return <div className="error">Error: {error}</div>;
  }

  return (
    <div className="mini-statement">
      <h3>Recent Transactions</h3>

      {transactions.length === 0 ? (
        <div className="no-transactions">
          <p>No transactions found for this account.</p>
        </div>
      ) : (
        <div className="transactions-list">
          {transactions.map((transaction) => (
            <div key={transaction.id} className="transaction-item">
              <div className="transaction-info">
                <div className="transaction-type">
                  {getTransactionType(transaction)}
                </div>
                <div className="transaction-date">
                  {new Date(transaction.created_at).toLocaleDateString()}
                </div>
                {transaction.description && (
                  <div className="transaction-description">
                    {transaction.description}
                  </div>
                )}
              </div>
              <div className={`transaction-amount ${getAmountClass(transaction)}`}>
                <span className="amount-sign">
                  {getAmountClass(transaction) === 'credit' ? '+' : '-'}
                </span>
                {formatCurrency(transaction.amount, transaction.currency)}
              </div>
            </div>
          ))}
        </div>
      )}

      <div className="view-more">
        <button className="link-button">View Full Statement</button>
      </div>
    </div>
  );
};

export default MiniStatement;
