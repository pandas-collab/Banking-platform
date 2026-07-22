import React, { useState } from 'react';
import { useDispatch, useSelector } from 'react-redux';
import { createAccount, clearError } from '../../store/slices/accountSlice';

const CreateAccount = ({ onSuccess }) => {
  const dispatch = useDispatch();
  const { loading, error } = useSelector(state => state.accounts);

  const [formData, setFormData] = useState({
    account_type: 'SAVINGS',
    initial_deposit: '',
    currency: 'USD'
  });

  const accountTypes = [
    { value: 'SAVINGS', label: 'Savings Account' },
    { value: 'CHECKING', label: 'Checking Account' },
    { value: 'BUSINESS', label: 'Business Account' }
  ];

  const handleSubmit = async (e) => {
    e.preventDefault();

    const accountData = {
      ...formData,
      initial_deposit: parseFloat(formData.initial_deposit) || 0
    };

    try {
      await dispatch(createAccount(accountData)).unwrap();
      setFormData({ account_type: 'SAVINGS', initial_deposit: '', currency: 'USD' });
      if (onSuccess) onSuccess();
    } catch (error) {
      // Error handled by Redux
    }
  };

  const handleInputChange = (e) => {
    const { name, value } = e.target;
    setFormData(prev => ({
      ...prev,
      [name]: value
    }));

    if (error) {
      dispatch(clearError());
    }
  };

  return (
    <div className="create-account-form">
      <h2>Create New Account</h2>

      {error && (
        <div className="error-message">
          {error}
        </div>
      )}

      <form onSubmit={handleSubmit}>
        <div className="form-group">
          <label htmlFor="account_type">Account Type</label>
          <select
            id="account_type"
            name="account_type"
            value={formData.account_type}
            onChange={handleInputChange}
            required
          >
            {accountTypes.map(type => (
              <option key={type.value} value={type.value}>
                {type.label}
              </option>
            ))}
          </select>
        </div>

        <div className="form-group">
          <label htmlFor="initial_deposit">Initial Deposit</label>
          <input
            type="number"
            id="initial_deposit"
            name="initial_deposit"
            value={formData.initial_deposit}
            onChange={handleInputChange}
            min="0"
            step="0.01"
            placeholder="0.00"
          />
        </div>

        <div className="form-group">
          <label htmlFor="currency">Currency</label>
          <select
            id="currency"
            name="currency"
            value={formData.currency}
            onChange={handleInputChange}
            required
          >
            <option value="USD">USD - US Dollar</option>
            <option value="EUR">EUR - Euro</option>
            <option value="GBP">GBP - British Pound</option>
          </select>
        </div>

        <button
          type="submit"
          disabled={loading}
          className="submit-button"
        >
          {loading ? 'Creating Account...' : 'Create Account'}
        </button>
      </form>
    </div>
  );
};

export default CreateAccount;
