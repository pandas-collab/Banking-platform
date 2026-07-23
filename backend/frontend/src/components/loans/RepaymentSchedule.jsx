import React, { useEffect } from 'react';
import { useSelector, useDispatch } from 'react-redux';
import { fetchRepaymentSchedule, clearRepaymentSchedule } from '../../store/slices/loanSlice';

const RepaymentSchedule = ({ loanId }) => {
  const dispatch = useDispatch();
  const { repaymentSchedule, loading, error } = useSelector(state => state.loans);

  useEffect(() => {
    if (loanId) {
      dispatch(fetchRepaymentSchedule(loanId));
    }

    return () => {
      dispatch(clearRepaymentSchedule());
    };
  }, [dispatch, loanId]);

  const formatCurrency = (amount) => {
    return new Intl.NumberFormat('en-US', {
      style: 'currency',
      currency: 'USD'
    }).format(amount);
  };

  const formatDate = (dateString) => {
    return new Date(dateString).toLocaleDateString('en-US', {
      year: 'numeric',
      month: 'short',
      day: 'numeric'
    });
  };

  const getStatusColor = (status) => {
    switch (status?.toLowerCase()) {
      case 'paid': return 'green';
      case 'overdue': return 'red';
      case 'pending': return 'orange';
      default: return 'gray';
    }
  };

  if (loading) {
    return (
      <div className="repayment-schedule loading">
        <div className="spinner"></div>
        <p>Loading repayment schedule...</p>
      </div>
    );
  }

  if (error) {
    return (
      <div className="repayment-schedule error">
        <div className="alert alert-error">
          <p>Error loading repayment schedule: {error}</p>
        </div>
      </div>
    );
  }

  if (!repaymentSchedule) {
    return (
      <div className="repayment-schedule">
        <p>No repayment schedule available.</p>
      </div>
    );
  }

  const { loan_details, schedule } = repaymentSchedule;

  return (
    <div className="repayment-schedule">
      <div className="schedule-header">
        <h3>Repayment Schedule</h3>

        {loan_details && (
          <div className="loan-summary">
            <div className="summary-grid">
              <div className="summary-item">
                <span className="label">Loan Amount:</span>
                <span className="value">{formatCurrency(loan_details.principal_amount)}</span>
              </div>
              <div className="summary-item">
                <span className="label">Interest Rate:</span>
                <span className="value">{loan_details.interest_rate}%</span>
              </div>
              <div className="summary-item">
                <span className="label">Term:</span>
                <span className="value">{loan_details.term_months} months</span>
              </div>
              <div className="summary-item">
                <span className="label">Monthly Payment:</span>
                <span className="value">{formatCurrency(loan_details.monthly_payment)}</span>
              </div>
              <div className="summary-item">
                <span className="label">Total Interest:</span>
                <span className="value">{formatCurrency(loan_details.total_interest)}</span>
              </div>
              <div className="summary-item">
                <span className="label">Total Amount:</span>
                <span className="value">{formatCurrency(loan_details.total_amount)}</span>
              </div>
            </div>
          </div>
        )}
      </div>

      <div className="schedule-table-container">
        <table className="schedule-table">
          <thead>
            <tr>
              <th>Payment #</th>
              <th>Due Date</th>
              <th>Payment Amount</th>
              <th>Principal</th>
              <th>Interest</th>
              <th>Remaining Balance</th>
              <th>Status</th>
              <th>Paid Date</th>
            </tr>
          </thead>
          <tbody>
            {schedule.map((payment, index) => (
              <tr key={payment.id || index} className={payment.status?.toLowerCase()}>
                <td>{payment.payment_number}</td>
                <td>{formatDate(payment.due_date)}</td>
                <td className="amount">{formatCurrency(payment.payment_amount)}</td>
                <td className="amount">{formatCurrency(payment.principal_amount)}</td>
                <td className="amount">{formatCurrency(payment.interest_amount)}</td>
                <td className="amount">{formatCurrency(payment.remaining_balance)}</td>
                <td>
                  <span className={`status-badge ${getStatusColor(payment.status)}`}>
                    {payment.status}
                  </span>
                </td>
                <td>
                  {payment.paid_date ? formatDate(payment.paid_date) : '-'}
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>

      <div className="schedule-footer">
        <div className="summary-totals">
          <div className="total-item">
            <span>Total Payments Made:</span>
            <strong>
              {schedule.filter(p => p.status === 'PAID').length} of {schedule.length}
            </strong>
          </div>
          <div className="total-item">
            <span>Amount Paid:</span>
            <strong>
              {formatCurrency(
                schedule
                  .filter(p => p.status === 'PAID')
                  .reduce((sum, p) => sum + p.payment_amount, 0)
              )}
            </strong>
          </div>
          <div className="total-item">
            <span>Remaining Amount:</span>
            <strong>
              {formatCurrency(
                schedule
                  .filter(p => p.status !== 'PAID')
                  .reduce((sum, p) => sum + p.payment_amount, 0)
              )}
            </strong>
          </div>
        </div>
      </div>
    </div>
  );
};

export default RepaymentSchedule;
