import React, { useState } from 'react';
import { useDispatch, useSelector } from 'react-redux';
import {
  Dialog,
  DialogTitle,
  DialogContent,
  DialogActions,
  TextField,
  Button,
  Select,
  MenuItem,
  FormControl,
  InputLabel,
  Alert,
  Box
} from '@mui/material';
import { createAccount } from '../../store/slices/accountSlice';

const CreateAccount = ({ open, onClose }) => {
  const dispatch = useDispatch();
  const { loading, error } = useSelector(state => state.accounts);

  const [formData, setFormData] = useState({
    account_type: '',
    initial_deposit: '',
    currency: 'USD'
  });

  const accountTypes = [
    { value: 'savings', label: 'Savings Account' },
    { value: 'checking', label: 'Checking Account' },
    { value: 'business', label: 'Business Account' }
  ];

  const handleChange = (e) => {
    const { name, value } = e.target;
    setFormData(prev => ({
      ...prev,
      [name]: value
    }));
  };

  const handleSubmit = async (e) => {
    e.preventDefault();

    if (!formData.account_type) {
      return;
    }

    try {
      const accountData = {
        account_type: formData.account_type,
        initial_deposit: parseFloat(formData.initial_deposit) || 0,
        currency: formData.currency
      };

      await dispatch(createAccount(accountData)).unwrap();

      setFormData({
        account_type: '',
        initial_deposit: '',
        currency: 'USD'
      });
      onClose();
    } catch (err) {
      console.error('Failed to create account:', err);
    }
  };

  return (
    <Dialog open={open} onClose={onClose} maxWidth="sm" fullWidth>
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
                name="account_type"
                value={formData.account_type}
                onChange={handleChange}
                label="Account Type"
              >
                {accountTypes.map(type => (
                  <MenuItem key={type.value} value={type.value}>
                    {type.label}
                  </MenuItem>
                ))}
              </Select>
            </FormControl>

            <TextField
              name="initial_deposit"
              label="Initial Deposit"
              type="number"
              value={formData.initial_deposit}
              onChange={handleChange}
              inputProps={{ min: 0, step: 0.01 }}
              fullWidth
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
          <Button onClick={onClose} disabled={loading}>
            Cancel
          </Button>
          <Button
            type="submit"
            variant="contained"
            disabled={loading || !formData.account_type}
          >
            {loading ? 'Creating...' : 'Create Account'}
          </Button>
        </DialogActions>
      </form>
    </Dialog>
  );
};

export default CreateAccount;
