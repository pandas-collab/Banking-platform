import React, { useState, useEffect } from 'react';
import axios from 'axios';

const LoanApproval = () => {
  const [loans, setLoans] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [selectedLoan, setSelectedLoan] = useState(null);
  const [approvalNotes, setApprovalNotes] = useState('');

  const API_BASE = process.env.REACT_APP_API_URL || 'http://localhost:8000/api/v1';

  useEffect(() => {
    fetchPendingLoans();
  }, []);

  const fetchPendingLoans = async () => {
    try {
      setLoading(true);
      const token = localStorage.getItem('token');
      const response = await axios.get(`${API_BASE}/admin/loans/pending`, {
        headers: { Authorization: `Bearer ${token}` }
      });
      setLoans(response.data);
      setError(null);
    } catch (err) {
      setError(err.response?.data?.message || 'Failed to fetch pending loans');
    } finally {
      setLoading(false);
    }
  };

  const approveLoan = async (loanId, approved) => {
    try {
      const token = localStorage.getItem('token');
      const action = approved ? 'approve' : 'reject';

      await axios.post(`${API_BASE}/admin/loans/${loanId}/${action}`,
        { notes: approvalNotes },
        { headers: { Authorization: `Bearer ${token}` } }
      );

      setLoans(loans.filter(loan => loan.id !== loanId));
      setSelectedLoan(null);
      setApprovalNotes('');
    } catch (err) {
      setError(err.response?.data?.message || 'Failed to process loan approval');
    }
  };

  const formatCurrency = (amount, currency = 'USD') => {
    return new Intl.NumberFormat('en-US', {
      style: 'currency',
      currency: currency
    }).format(amount || 0);
  };

  const calculateMonthlyPayment = (principal, rate, term) => {
    const monthlyRate = rate / 100 / 12;
    const numPayments = term * 12;

    if (monthlyRate === 0) return principal / numPayments;

    return principal * (monthlyRate * Math.pow(1 + monthlyRate, numPayments)) /
           (Math.pow(1 + monthlyRate, numPayments) - 1);
  };

  if (loading) {
    return <div className="loading">Loading pending loans...</div>;
  }

  return (
    <div className="loan-approval">
      <div className="page-header">
        <h2>Loan Approval</h2>
        <p>Review and approve pending loan applications</p>
      </div>

      {error && (
        <div className="error-message">
          {error}
        </div>
      )}

      <div className="loans-list">
        {loans.length === 0 ? (
          <div className="no-loans">
            <p>No pending loan applications</p>
          </div>
        ) : (
          <div className="loans-grid">
            {loans.map((loan) => (
              <div key={loan.id} className="loan-card">
                <div className="loan-header">
                  <h4>Loan Application #{loan.id}</h4>
                  <span className="loan-type">{loan.loan_type}</span>
                </div>

                <div className="loan-details">
                  <div className="detail-row">
                    <label>Applicant:</label>
                    <span>{loan.customer_name || loan.customer_email}</span>
                  </div>
                  <div className="detail-row">
                    <label>Amount:</label>
                    <span>{formatCurrency(loan.principal_amount)}</span>
                  </div>
                  <div className="detail-row">
                    <label>Interest Rate:</label>
                    <span>{loan.interest_rate}%</span>
                  </div>
                  <div className="detail-row">
                    <label>Term:</label>
                    <span>{loan.term_months} months</span>
                  </div>
                  <div className="detail-row">
                    <label>Monthly Payment:</label>
                    <span>
                      {formatCurrency(
                        calculateMonthlyPayment(
                          loan.principal_amount,
                          loan.interest_rate,
                          loan.term_months / 12
                        )
                      )}
                    </span>
                  </div>
                  <div className="detail-row">
                    <label>Applied:</label>
                    <span>{new Date(loan.created_at).toLocaleDateString()}</span>
                  </div>
                </div>

                <div className="loan-actions">
                  <button
                    className="review-button"
                    onClick={() => setSelectedLoan(loan)}
                  >
                    Review Application
                  </button>
                </div>
              </div>
            ))}
          </div>
        )}
      </div>

      {selectedLoan && (
        <div className="approval-modal">
          <div className="modal-content">
            <div className="modal-header">
              <h3>Review Loan Application #{selectedLoan.id}</h3>
              <button onClick={() => setSelectedLoan(null)}></button>
            </div>

            <div className="loan-review">
              <div className="applicant-info">
                <h4>Applicant Information</h4>
                <div className="info-grid">
                  <div className="info-item">
                    <label>Name:</label>
                    <span>{selectedLoan.customer_name}</span>
                  </div>
                  <div className="info-item">
                    <label>Email:</label>
                    <span>{selectedLoan.customer_email}</span>
                  </div>
                  <div className="info-item">
                    <label>Phone:</label>
                    <span>{selectedLoan.customer_phone || 'Not provided'}</span>
                  </div>
                </div>
              </div>

              <div className="loan-info">
                <h4>Loan Details</h4>
                <div className="info-grid">
                  <div className="info-item">
                    <label>Loan Type:</label>
                    <span>{selectedLoan.loan_type}</span>
                  </div>
                  <div className="info-item">
                    <label>Principal Amount:</label>
                    <span>{formatCurrency(selectedLoan.principal_amount)}</span>
                  </div>
                  <div className="info-item">
                    <label>Interest Rate:</label>
                    <span>{selectedLoan.interest_rate}% per annum</span>
                  </div>
                  <div className="info-item">
                    <label>Term:</label>
                    <span>{selectedLoan.term_months} months</span>
                  </div>
                  <div className="info-item">
                    <label>Purpose:</label>
                    <span>{selectedLoan.purpose || 'Not specified'}</span>
                  </div>
                </div>
              </div>

              {selectedLoan.documents && selectedLoan.documents.length > 0 && (
                <div className="documents-section">
                  <h4>Documents</h4>
                  <div className="documents-list">
                    {selectedLoan.documents.map((doc, index) => (
                      <div key={index} className="document-item">
                        <span>{doc.type}: {doc.filename}</span>
                        <button className="view-doc-button">View</button>
                      </div>
                    ))}
                  </div>
                </div>
              )}

              <div className="approval-section">
                <h4>Approval Notes</h4>
                <textarea
                  value={approvalNotes}
                  onChange={(e) => setApprovalNotes(e.target.value)}
                  placeholder="Enter approval or rejection notes..."
                  rows="4"
                  className="notes-textarea"
                />

                <div className="approval-actions">
                  <button
                    className="reject-button"
                    onClick={() => approveLoan(selectedLoan.id, false)}
                  >
                    Reject Application
                  </button>
                  <button
                    className="approve-button"
                    onClick={() => approveLoan(selectedLoan.id, true)}
                  >
                    Approve Loan
                  </button>
                </div>
              </div>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};

export default LoanApproval;
