import React, { useEffect } from 'react';
import { useDispatch, useSelector } from 'react-redux';
import { fetchRepaymentSchedule } from '../../store/slices/loanSlice';

const RepaymentSchedule = ({ loanId }) => {
  const dispatch = useDispatch();
  const { repaymentSchedule, loading, error } = useSelector(state => state.loans);

  useEffect(() => {
    if (loanId) {
      dispatch(fetchRepaymentSchedule(loanId));
    }
  }, [dispatch, loanId]);

  const formatCurrency = (amount, currency = 'USD') => {
    return new Intl.NumberFormat('en-US', {
      style: 'currency',
      currency: currency
    }).format(amount || 0);
  };

  const getStatusClass = (status) => {
    switch (status?.toLowerCase()) {
      case 'paid': return 'paid';
      case 'overdue': return 'overdue';
      case 'pending': return 'pending';
      default: return 'pending';
    }
  };

  if (loading) {
    return <div className="loading">Loading repayment schedule...</div>;
  }

  if (error) {
    return <div className="error">Error: {error}</div>;
  }

  if (!repaymentSchedule || repaymentSchedule.length === 0) {
    return (
      <div className="no-schedule">
        <p>No repayment schedule available.</p>
      </div>
    );
  }

  const totalAmount = repaymentSchedule.reduce((sum, payment) => sum + (payment.amount || 0), 0);
  const paidAmount = repaymentSchedule
    .filter(payment => payment.status === 'PAID')
    .reduce((sum, payment) => sum + (payment.amount || 0), 0);

  return (
    <div className="repayment-schedule">
      <div className="schedule-header">
        <h3>Repayment Schedule</h3>
        <div className="schedule-summary">
          <div className="summary-item">
            <label>Total Amount:</label>
            <span>{formatCurrency(totalAmount)}</span>
          </div>
          <div className="summary-item">
            <label>Paid Amount:</label>
            <span>{formatCurrency(paidAmount)}</span>
          </div>
          <div className="summary-item">
            <label>Remaining:</label>
            <span>{formatCurrency(totalAmount - paidAmount)}</span>
          </div>
        </div>
      </div>

      <div className="schedule-table">
        <div className="table-header">
          <div className="col">Payment #</div>
          <div className="col">Due Date</div>
          <div className="col">Principal</div>
          <div className="col">Interest</div>
          <div className="col">Total Amount</div>
          <div className="col">Status</div>
          <div className="col">Paid Date</div>
        </div>

        {repaymentSchedule.map((payment, index) => (
          <div key={payment.id || index} className="table-row">
            <div className="col">{index + 1}</div>
            <div className="col">
              {new Date(payment.due_date).toLocaleDateString()}
            </div>
            <div className="col">
              {formatCurrency(payment.principal_amount)}
            </div>
            <div className="col">
              {formatCurrency(payment.interest_amount)}
            </div>
            <div className="col">
              {formatCurrency(payment.amount)}
            </div>
            <div className="col">
              <span className={`status ${getStatusClass(payment.status)}`}>
                {payment.status}
              </span>
            </div>
            <div className="col">
              {payment.paid_date
                ? new Date(payment.paid_date).toLocaleDateString()
                : '-'
              }
            </div>
          </div>
        ))}
      </div>
    </div>
  );
};

export default RepaymentSchedule;
