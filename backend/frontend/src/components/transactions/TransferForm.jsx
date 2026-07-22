import React, { useState, useEffect } from 'react';
import { useDispatch, useSelector } from 'react-redux';
import {
  Paper,
  TextField,
  Button,
  FormControl,
  InputLabel,
  Select,
  MenuItem,
  Box,
  Typography,
  Alert,
  Divider
} from '@mui/material';
import { createTransfer } from '../../store/slices/transactionSlice';
import { fetchAccountsByCustomer } from '../../store/slices/accountSlice';
import { formatCurrency } from '../../utils/formatters';

const TransferForm = ({ customerId }) => {
  const dispatch = useDispatch();
  const { accounts } = useSelector(state => state.accounts || {});
  const { transferLoading } = useSelector(state => state.transactions || {});

  const [formData, setFormData] = useState({
    from_account_id: '',
    to_account_number: '',
    amount: '',
    description: '',
    transfer_type: 'internal'
  });
  const [errors, setErrors] = useState({});
  const [selectedAccount, setSelectedAccount] = useState(null);

  useEffect(() => {
    if (customerId) {
      dispatch(fetchAccountsByCustomer(customerId));
    }
  }, [dispatch, customerId]);

  useEffect(() => {
    if (formData.from_account_id && accounts) {
      const account = accounts.find(acc => acc.id === formData.from_account_id);
      setSelectedAccount(account);
    }
  }, [formData.from_account_id, accounts]);

  const handleChange = (e) => {
    const { name, value } = e.target;
    setFormData(prev => ({
      ...prev,
      [name]: value
    }));

    if (errors[name]) {
      setErrors(prev => ({
        ...prev,
        [name]: ''
      }));
    }
  };

  const validateForm = () => {
    const newErrors = {};

    if (!formData.from_account_id) {
      newErrors.from_account_id = 'Please select source account';
    }

    if (!formData.to_account_number) {
      newErrors.to_account_number = 'Destination account is required';
    }

    if (!formData.amount) {
      newErrors.amount = 'Amount is required';
    } else {
      const amount = parseFloat(formData.amount);
      if (amount <= 0) {
        newErrors.amount = 'Amount must be greater than 0';
      } else if (selectedAccount && amount > selectedAccount.balance) {
        newErrors.amount = 'Insufficient balance';
      }
    }

    if (!formData.description.trim()) {
      newErrors.description = 'Description is required';
    }

    setErrors(newErrors);
    return Object.keys(newErrors).length === 0;
  };

  const handleSubmit = async (e) => {
    e.preventDefault();

    if (!validateForm()) return;

    try {
      await dispatch(createTransfer({
        ...formData,
        amount: parseFloat(formData.amount)
      })).unwrap();

      // Reset form on success
      setFormData({
        from_account_id: '',
        to_account_number: '',
        amount: '',
        description: '',
        transfer_type: 'internal'
      });
      setSelectedAccount(null);
    } catch (error) {
      setErrors({ submit: error.message || 'Transfer failed' });
    }
  };

  return (
    <Paper sx={{ p: 3 }}>
      <Typography variant="h6" gutterBottom>
        Transfer Money
      </Typography>

      <form onSubmit={handleSubmit}>
        <Box sx={{ display: 'flex', flexDirection: 'column', gap: 2 }}>
          {errors.submit && (
            <Alert severity="error">{errors.submit}</Alert>
          )}

          <FormControl fullWidth error={!!errors.from_account_id}>
            <InputLabel>From Account</InputLabel>
            <Select
              name="from_account_id"
              value={formData.from_account_id}
              onChange={handleChange}
              label="From Account"
            >
              {(accounts || []).map((account) => (
                <MenuItem key={account.id} value={account.id}>
                  {account.account_number} - {account.account_type}
                  ({formatCurrency(account.balance)})
                </MenuItem>
              ))}
            </Select>
          </FormControl>

          {selectedAccount && (
            <Alert severity="info">
              Available Balance: {formatCurrency(selectedAccount.balance)}
            </Alert>
          )}

          <FormControl fullWidth>
            <InputLabel>Transfer Type</InputLabel>
            <Select
              name="transfer_type"
              value={formData.transfer_type}
              onChange={handleChange}
              label="Transfer Type"
            >
              <MenuItem value="internal">Internal Transfer</MenuItem>
              <MenuItem value="external">External Transfer</MenuItem>
            </Select>
          </FormControl>

          <TextField
            name="to_account_number"
            label="Destination Account Number"
            value={formData.to_account_number}
            onChange={handleChange}
            error={!!errors.to_account_number}
            helperText={errors.to_account_number}
            fullWidth
          />

          <TextField
            name="amount"
            label="Amount"
            type="number"
            value={formData.amount}
            onChange={handleChange}
            error={!!errors.amount}
            helperText={errors.amount}
            fullWidth
            inputProps={{ min: 0, step: 0.01 }}
          />

          <TextField
            name="description"
            label="Description"
            multiline
            rows={2}
            value={formData.description}
            onChange={handleChange}
            error={!!errors.description}
            helperText={errors.description}
            fullWidth
          />

          <Divider />

          <Box sx={{ display: 'flex', gap: 2, justifyContent: 'flex-end' }}>
            <Button
              type="button"
              variant="outlined"
              onClick={() => {
                setFormData({
                  from_account_id: '',
                  to_account_number: '',
                  amount: '',
                  description: '',
                  transfer_type: 'internal'
                });
                setErrors({});
                setSelectedAccount(null);
              }}
            >
              Clear
            </Button>
            <Button
              type="submit"
              variant="contained"
              disabled={transferLoading}
            >
              {transferLoading ? 'Processing...' : 'Transfer Money'}
            </Button>
          </Box>
        </Box>
      </form>
    </Paper>
  );
};

export default TransferForm;
