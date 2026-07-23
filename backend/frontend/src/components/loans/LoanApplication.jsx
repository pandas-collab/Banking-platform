import React, { useState, useEffect } from 'react';
import { useDispatch, useSelector } from 'react-redux';
import { applyForLoan, clearError } from '../../store/slices/loanSlice';
import { fetchAccounts } from '../../store/slices/accountSlice';

const LoanApplication = ({ onClose, onSuccess }) => {
  const dispatch = useDispatch();
  const { applyLoading, error } = useSelector(state => state.loans);
  const { accounts } = useSelector(state => state.accounts);

  const [formData, setFormData] = useState({
    loan_type: 'PERSONAL',
    amount: '',
    term_months: '12',
    purpose: '',
    employment_status: '',
    annual_income: '',
    account_id: ''
  });

  const [errors, setErrors] = useState({});
  const [currentStep, setCurrentStep] = useState(1);

  useEffect(() => {
    dispatch(fetchAccounts());
  }, [dispatch]);

  const loanTypes = [
    { value: 'PERSONAL', label: 'Personal Loan' },
    { value: 'AUTO', label: 'Auto Loan' },
    { value: 'HOME', label: 'Home Loan' },
    { value: 'BUSINESS', label: 'Business Loan' }
  ];

  const employmentStatuses = [
    { value: 'EMPLOYED', label: 'Employed' },
    { value: 'SELF_EMPLOYED', label: 'Self Employed' },
    { value: 'UNEMPLOYED', label: 'Unemployed' },
    { value: 'RETIRED', label: 'Retired' },
    { value: 'STUDENT', label: 'Student' }
  ];

  const termOptions = [
    { value: '6', label: '6 months' },
    { value: '12', label: '12 months' },
    { value: '24', label: '24 months' },
    { value: '36', label: '36 months' },
    { value: '48', label: '48 months' },
    { value: '60', label: '60 months' }
  ];

  const handleChange = (e) => {
    const { name, value } = e.target;
    setFormData(prev => ({
      ...prev,
      [name]: value
    }));

    // Clear field error when user starts typing
    if (errors[name]) {
      setErrors(prev => ({
        ...prev,
        [name]: ''
      }));
    }
  };

  const validateStep = (step) => {
    const newErrors = {};

    if (step === 1) {
      if (!formData.loan_type) newErrors.loan_type = 'Loan type is required';
      if (!formData.amount) {
        newErrors.amount = 'Loan amount is required';
      } else if (parseFloat(formData.amount) <= 0) {
        newErrors.amount = 'Loan amount must be positive';
      } else if (parseFloat(formData.amount) < 1000) {
        newErrors.amount = 'Minimum loan amount is $1,000';
      }
      if (!formData.term_months) newErrors.term_months = 'Loan term is required';
      if (!formData.purpose) newErrors.purpose = 'Loan purpose is required';
    }

    if (step === 2) {
      if (!formData.employment_status) newErrors.employment_status = 'Employment status is required';
      if (!formData.annual_income) {
        newErrors.annual_income = 'Annual income is required';
      } else if (parseFloat(formData.annual_income) <= 0) {
        newErrors.annual_income = 'Annual income must be positive';
      }
      if (!formData.account_id) newErrors.account_id = 'Please select an account';
    }

    setErrors(newErrors);
    return Object.keys(newErrors).length === 0;
  };

  const handleNextStep = () => {
    if (validateStep(currentStep)) {
      setCurrentStep(2);
    }
  };

  const handlePrevStep = () => {
    setCurrentStep(1);
  };

  const calculateMonthlyPayment = () => {
    const principal = parseFloat(formData.amount) || 0;
    const months = parseInt(formData.term_months) || 1;
    const rate = 0.08 / 12; // 8% annual rate

    if (principal <= 0 || months <= 0) return 0;

    const monthlyPayment = (principal * rate * Math.pow(1 + rate, months)) / (Math.pow(1 + rate, months) - 1);
    return monthlyPayment;
  };

  const handleSubmit = async (e) => {
    e.preventDefault();

    if (!validateStep(2)) {
      return;
    }

    try {
      const result = await dispatch(applyForLoan({
        ...formData,
        amount: parseFloat(formData.amount),
        term_months: parseInt(formData.term_months),
        annual_income: parseFloat(formData.annual_income)
      })).unwrap();

      if (onSuccess) {
        onSuccess(result);
      }

      if (onClose) {
        onClose();
      }
    } catch (err) {
      console.error('Failed to apply for loan:', err);
    }
  };

  const handleCancel = () => {
    dispatch(clearError());
    if (onClose) {
      onClose();
    }
  };

  return (
    <div className="loan-application-modal">
      <div className="modal-content">
        <div className="modal-header">
          <h2>Apply for Loan</h2>
          <button className="close-button" onClick={handleCancel}>&times;</button>
        </div>

        <div className="step-indicator">
          <div className={`step ${currentStep >= 1 ? 'active' : ''}`}>
            <span>1</span> Loan Details
          </div>
          <div className={`step ${currentStep >= 2 ? 'active' : ''}`}>
            <span>2</span> Personal Info
          </div>
        </div>

        <form onSubmit={handleSubmit} className="loan-application-form">
          {currentStep === 1 && (
            <div className="step-content">
              <div className="form-group">
                <label htmlFor="loan_type">Loan Type *</label>
                <select
                  id="loan_type"
                  name="loan_type"
                  value={formData.loan_type}
                  onChange={handleChange}
                  className={errors.loan_type ? 'error' : ''}
                >
                  {loanTypes.map(type => (
                    <option key={type.value} value={type.value}>
                      {type.label}
                    </option>
                  ))}
                </select>
                {errors.loan_type && <span className="error-message">{errors.loan_type}</span>}
              </div>

              <div className="form-group">
                <label htmlFor="amount">Loan Amount *</label>
                <input
                  type="number"
                  id="amount"
                  name="amount"
                  value={formData.amount}
                  onChange={handleChange}
                  placeholder="Enter amount"
                  min="1000"
                  step="100"
                  className={errors.amount ? 'error' : ''}
                />
                {errors.amount && <span className="error-message">{errors.amount}</span>}
              </div>

              <div className="form-group">
                <label htmlFor="term_months">Loan Term *</label>
                <select
                  id="term_months"
                  name="term_months"
                  value={formData.term_months}
                  onChange={handleChange}
                  className={errors.term_months ? 'error' : ''}
                >
                  {termOptions.map(term => (
                    <option key={term.value} value={term.value}>
                      {term.label}
                    </option>
                  ))}
                </select>
                {errors.term_months && <span className="error-message">{errors.term_months}</span>}
              </div>

              <div className="form-group">
                <label htmlFor="purpose">Loan Purpose *</label>
                <textarea
                  id="purpose"
                  name="purpose"
                  value={formData.purpose}
                  onChange={handleChange}
                  placeholder="Describe the purpose of this loan"
                  rows="3"
                  className={errors.purpose ? 'error' : ''}
                />
                {errors.purpose && <span className="error-message">{errors.purpose}</span>}
              </div>

              {formData.amount && formData.term_months && (
                <div className="loan-summary">
                  <h4>Loan Summary</h4>
                  <div className="summary-item">
                    <span>Estimated Monthly Payment:</span>
                    <strong>${calculateMonthlyPayment().toFixed(2)}</strong>
                  </div>
                  <div className="summary-item">
                    <span>Total Interest:</span>
                    <strong>${(calculateMonthlyPayment() * parseInt(formData.term_months) - parseFloat(formData.amount)).toFixed(2)}</strong>
                  </div>
                </div>
              )}
            </div>
          )}

          {currentStep === 2 && (
            <div className="step-content">
              <div className="form-group">
                <label htmlFor="employment_status">Employment Status *</label>
                <select
                  id="employment_status"
                  name="employment_status"
                  value={formData.employment_status}
                  onChange={handleChange}
                  className={errors.employment_status ? 'error' : ''}
                >
                  <option value="">Select employment status</option>
                  {employmentStatuses.map(status => (
                    <option key={status.value} value={status.value}>
                      {status.label}
                    </option>
                  ))}
                </select>
                {errors.employment_status && <span className="error-message">{errors.employment_status}</span>}
              </div>

              <div className="form-group">
                <label htmlFor="annual_income">Annual Income *</label>
                <input
                  type="number"
                  id="annual_income"
                  name="annual_income"
                  value={formData.annual_income}
                  onChange={handleChange}
                  placeholder="Enter annual income"
                  min="0"
                  step="1000"
                  className={errors.annual_income ? 'error' : ''}
                />
                {errors.annual_income && <span className="error-message">{errors.annual_income}</span>}
              </div>

              <div className="form-group">
                <label htmlFor="account_id">Disbursement Account *</label>
                <select
                  id="account_id"
                  name="account_id"
                  value={formData.account_id}
                  onChange={handleChange}
                  className={errors.account_id ? 'error' : ''}
                >
                  <option value="">Select account</option>
                  {accounts.map(account => (
                    <option key={account.id} value={account.id}>
                      {account.account_number} - {account.account_type}
                    </option>
                  ))}
                </select>
                {errors.account_id && <span className="error-message">{errors.account_id}</span>}
              </div>
            </div>
          )}

          {error && (
            <div className="alert alert-error">
              {error}
            </div>
          )}

          <div className="form-actions">
            <button
              type="button"
              onClick={handleCancel}
              className="btn btn-secondary"
              disabled={applyLoading}
            >
              Cancel
            </button>

            {currentStep === 1 ? (
              <button
                type="button"
                onClick={handleNextStep}
                className="btn btn-primary"
              >
                Next Step
              </button>
            ) : (
              <>
                <button
                  type="button"
                  onClick={handlePrevStep}
                  className="btn btn-secondary"
                  disabled={applyLoading}
                >
                  Previous
                </button>
                <button
                  type="submit"
                  className="btn btn-primary"
                  disabled={applyLoading}
                >
                  {applyLoading ? 'Submitting...' : 'Submit Application'}
                </button>
              </>
            )}
          </div>
        </form>
      </div>
    </div>
  );
};

export default LoanApplication;
