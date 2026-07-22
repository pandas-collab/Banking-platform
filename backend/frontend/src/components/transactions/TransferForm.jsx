import React, { useState, useEffect } from 'react';
import { useDispatch, useSelector } from 'react-redux';
import { createTransfer, clearError, clearTransferSuccess } from '../../store/slices/transactionSlice';
import { fetchAccounts } from '../../store/slices/accountSlice';

const TransferForm = () => {
  const dispatch = useDispatch();
  const { loading, error, transferSuccess } = useSelector(state => state.transactions);
  const { accounts } = useSelector(state => state.accounts);

  const [formData, setFormData] = useState({
    from_account_id: '',
    to_account_number: '',
    amount: '',
    description: '',
    transfer_type: 'INTERNAL'
  });

  useEffect(() => {
    dispatch(fetchAccounts());
  }, [dispatch]);

  useEffect(() => {
    if (transferSuccess) {
      setFormData({
        from_account_id: '',
        to_account_number: '',
        amount: '',
        description: '',
        transfer_type: 'INTERNAL'
      });
      setTimeout(() => {
        dispatch(clearTransferSuccess());
      }, 3000);
    }
  }, [transferSuccess, dispatch]);

  const handleSubmit = async (e) => {
    e.preventDefault();

    const transferData = {
      ...formData,
      amount: parseFloat(formData.amount)
    };

    dispatch(createTransfer(transferData));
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
    <div className="transfer-form">
      <h2>Transfer Funds</h2>

      {error && (
        <div className="error-message">
          {error}
        </div>
      )}

      {transferSuccess && (
        <div className="success-message">
          Transfer completed successfully!
        </div>
      )}

      <form onSubmit={handleSubmit}>
        <div className="form-group">
          <label htmlFor="from_account_id">From Account</label>
          <select
            id="from_account_id"
            name="from_account_id"
            value={formData.from_account_id}
            onChange={handleInputChange}
            required
          >
            <option value="">Select account</option>
            {accounts.map(account => (
              <option key={account.id} value={account.id}>
                {account.account_type} - ****{account.account_number?.slice(-4)}
                ({account.currency} {account.balance})
              </option>
            ))}
          </select>
        </div>

        <div className="form-group">
          <label htmlFor="to_account_number">To Account Number</label>
          <input
            type="text"
            id="to_account_number"
            name="to_account_number"
            value={formData.to_account_number}
            onChange={handleInputChange}
            placeholder="Enter recipient account number"
            required
          />
        </div>

        <div className="form-group">
          <label htmlFor="amount">Amount</label>
          <input
            type="number"
            id="amount"
            name="amount"
            value={formData.amount}
            onChange={handleInputChange}
            min="0.01"
            step="0.01"
            placeholder="0.00"
            required
          />
        </div>

        <div className="form-group">
          <label htmlFor="transfer_type">Transfer Type</label>
          <select
            id="transfer_type"
            name="transfer_type"
            value={formData.transfer_type}
            onChange={handleInputChange}
            required
          >
            <option value="INTERNAL">Internal Transfer</option>
            <option value="EXTERNAL">External Transfer</option>
            <option value="WIRE">Wire Transfer</option>
          </select>
        </div>

        <div className="form-group">
          <label htmlFor="description">Description (Optional)</label>
          <textarea
            id="description"
            name="description"
            value={formData.description}
            onChange={handleInputChange}
            placeholder="Enter transfer description"
            rows="3"
          />
        </div>

        <button
          type="submit"
          disabled={loading}
          className="submit-button"
        >
          {loading ? 'Processing Transfer...' : 'Transfer Funds'}
        </button>
      </form>
    </div>
  );
};

export default TransferForm;
