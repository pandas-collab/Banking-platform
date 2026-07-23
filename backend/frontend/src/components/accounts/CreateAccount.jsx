import React, { useState } from 'react';
import {
  Dialog,
  DialogTitle,
  DialogContent,
  DialogActions,
  TextField,
  Button,
  FormControl,
  InputLabel,
  Select,
  MenuItem,
  Box,
  Alert
} from '@mui/material';
import { useDispatch } from 'react-redux';
import { createAccount } from '../../store/slices/accountSlice';

const CreateAccount = ({ open, onClose }) => {
  const dispatch = useDispatch();
  const [formData, setFormData] = useState({
    accountType: '',
    initialDeposit: '',
    currency: 'USD'
  });
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);

  const handleChange = (event) => {
    const { name, value } = event.target;
    setFormData(prev => ({
      ...prev,
      [name]: value
    }));
    if (error) setError('');
  };

  const handleSubmit = async (event) => {
    event.preventDefault();
    setLoading(true);
    setError('');

    try {
      if (!formData.accountType) {
        throw new Error('Please select an account type');
      }

      if (parseFloat(formData.initialDeposit) < 0) {
        throw new Error('Initial deposit must be positive');
      }

      await dispatch(createAccount({
        account_type: formData.accountType,
        initial_deposit: parseFloat(formData.initialDeposit) || 0,
        currency: formData.currency
      })).unwrap();

      setFormData({
        accountType: '',
        initialDeposit: '',
        currency: 'USD'
      });
      onClose();
    } catch (err) {
      setError(err.message || 'Failed to create account');
    } finally {
      setLoading(false);
    }
  };

  const handleClose = () => {
    setFormData({
      accountType: '',
      initialDeposit: '',
      currency: 'USD'
    });
    setError('');
    onClose();
  };

  return (
    <Dialog open={open} onClose={handleClose} maxWidth="sm" fullWidth>
      <DialogTitle>Create New Account</DialogTitle>
      <form onSubmit={handleSubmit}>
        <DialogContent>
          {error && (
            <Alert severity="error" sx={{ mb: 2 }}>
              {error}
            </Alert>
          )}
          <Box sx={{ display: 'flex', flexDirection: 'column', gap: 2 }}>
            <FormControl fullWidth required>
              <InputLabel>Account Type</InputLabel>
              <Select
                name="accountType"
                value={formData.accountType}
                onChange={handleChange}
                label="Account Type"
              >
                <MenuItem value="savings">Savings Account</MenuItem>
                <MenuItem value="checking">Checking Account</MenuItem>
                <MenuItem value="business">Business Account</MenuItem>
              </Select>
            </FormControl>

            <TextField
              name="initialDeposit"
              label="Initial Deposit"
              type="number"
              value={formData.initialDeposit}
              onChange={handleChange}
              fullWidth
              inputProps={{ min: 0, step: 0.01 }}
            />

            <FormControl fullWidth>
              <InputLabel>Currency</InputLabel>
              <Select
                name="currency"
                value={formData.currency}
                onChange={handleChange}
                label="Currency"
              >
                <MenuItem value="USD">USD</MenuItem>
                <MenuItem value="EUR">EUR</MenuItem>
                <MenuItem value="GBP">GBP</MenuItem>
              </Select>
            </FormControl>
          </Box>
        </DialogContent>
        <DialogActions>
          <Button onClick={handleClose} disabled={loading}>
            Cancel
          </Button>
          <Button type="submit" variant="contained" disabled={loading}>
            {loading ? 'Creating...' : 'Create Account'}
          </Button>
        </DialogActions>
      </form>
    </Dialog>
  );
};

export default CreateAccount;
