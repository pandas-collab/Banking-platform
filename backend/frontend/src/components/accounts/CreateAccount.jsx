import React, { useState } from 'react';
import { useDispatch, useSelector } from 'react-redux';
import { createAccount, clearError } from '../../store/slices/accountSlice';

const CreateAccount = ({ onClose, onSuccess }) => {
  const dispatch = useDispatch();
  const { createLoading, error } = useSelector(state => state.accounts);

  const [formData, setFormData] = useState({
    account_type: 'SAVINGS',
    initial_deposit: '',
    currency: 'USD'
  });

  const [errors, setErrors] = useState({});

  const accountTypes = [
    { value: 'SAVINGS', label: 'Savings Account' },
    { value: 'CHECKING', label: 'Checking Account' },
    { value: 'BUSINESS', label: 'Business Account' }
  ];

  const currencies = [
    { value: 'USD', label: 'US Dollar' },
    { value: 'EUR', label: 'Euro' },
    { value: 'GBP', label: 'British Pound' }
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

  const validateForm = () => {
    const newErrors = {};

    if (!formData.account_type) {
      newErrors.account_type = 'Account type is required';
    }

    if (!formData.initial_deposit) {
      newErrors.initial_deposit = 'Initial deposit is required';
    } else if (parseFloat(formData.initial_deposit) < 0) {
      newErrors.initial_deposit = 'Initial deposit must be positive';
    } else if (parseFloat(formData.initial_deposit) < 10) {
      newErrors.initial_deposit = 'Minimum initial deposit is $10';
    }

    if (!formData.currency) {
      newErrors.currency = 'Currency is required';
    }

    setErrors(newErrors);
    return Object.keys(newErrors).length === 0;
  };

  const handleSubmit = async (e) => {
    e.preventDefault();

    if (!validateForm()) {
      return;
    }

    try {
      const result = await dispatch(createAccount({
        ...formData,
        initial_deposit: parseFloat(formData.initial_deposit)
      })).unwrap();

      if (onSuccess) {
        onSuccess(result);
      }

      if (onClose) {
        onClose();
      }
    } catch (err) {
      console.error('Failed to create account:', err);
    }
  };

  const handleCancel = () => {
    dispatch(clearError());
    if (onClose) {
      onClose();
    }
  };

  return (
    <div className="create-account-modal">
      <div className="modal-content">
        <div className="modal-header">
          <h2>Create New Account</h2>
          <button className="close-button" onClick={handleCancel}>&times;</button>
        </div>

        <form onSubmit={handleSubmit} className="create-account-form">
          <div className="form-group">
            <label htmlFor="account_type">Account Type *</label>
            <select
              id="account_type"
              name="account_type"
              value={formData.account_type}
              onChange={handleChange}
              className={errors.account_type ? 'error' : ''}
            >
              {accountTypes.map(type => (
                <option key={type.value} value={type.value}>
                  {type.label}
                </option>
              ))}
            </select>
            {errors.account_type && <span className="error-message">{errors.account_type}</span>}
          </div>

          <div className="form-group">
            <label htmlFor="currency">Currency *</label>
            <select
              id="currency"
              name="currency"
              value={formData.currency}
              onChange={handleChange}
              className={errors.currency ? 'error' : ''}
            >
              {currencies.map(currency => (
                <option key={currency.value} value={currency.value}>
                  {currency.label}
                </option>
              ))}
            </select>
            {errors.currency && <span className="error-message">{errors.currency}</span>}
          </div>

          <div className="form-group">
            <label htmlFor="initial_deposit">Initial Deposit *</label>
            <input
              type="number"
              id="initial_deposit"
              name="initial_deposit"
              value={formData.initial_deposit}
              onChange={handleChange}
              placeholder="Enter amount"
              min="0"
              step="0.01"
              className={errors.initial_deposit ? 'error' : ''}
            />
            {errors.initial_deposit && <span className="error-message">{errors.initial_deposit}</span>}
          </div>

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
              disabled={createLoading}
            >
              Cancel
            </button>
            <button
              type="submit"
              className="btn btn-primary"
              disabled={createLoading}
            >
              {createLoading ? 'Creating...' : 'Create Account'}
            </button>
          </div>
        </form>
      </div>
    </div>
  );
};

export default CreateAccount;
