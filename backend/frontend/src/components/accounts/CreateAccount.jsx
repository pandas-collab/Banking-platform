import React, { useState } from 'react';
import { useDispatch } from 'react-redux';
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
import { createAccount } from '../../store/slices/accountSlice';

const CreateAccount = ({ open, onClose, customerId }) => {
  const dispatch = useDispatch();
  const [formData, setFormData] = useState({
    account_type: '',
    initial_deposit: '',
    branch_code: ''
  });
  const [errors, setErrors] = useState({});
  const [loading, setLoading] = useState(false);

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
    if (!formData.account_type) newErrors.account_type = 'Account type is required';
    if (!formData.initial_deposit) newErrors.initial_deposit = 'Initial deposit is required';
    if (parseFloat(formData.initial_deposit) < 0) newErrors.initial_deposit = 'Amount must be positive';
    if (!formData.branch_code) newErrors.branch_code = 'Branch code is required';

    setErrors(newErrors);
    return Object.keys(newErrors).length === 0;
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (!validateForm()) return;

    setLoading(true);
    try {
      await dispatch(createAccount({
        customer_id: customerId,
        ...formData,
        initial_deposit: parseFloat(formData.initial_deposit)
      })).unwrap();

      setFormData({ account_type: '', initial_deposit: '', branch_code: '' });
      onClose();
    } catch (error) {
      setErrors({ submit: error.message || 'Failed to create account' });
    } finally {
      setLoading(false);
    }
  };

  return (
    <Dialog open={open} onClose={onClose} maxWidth="sm" fullWidth>
      <DialogTitle>Create New Account</DialogTitle>
      <form onSubmit={handleSubmit}>
        <DialogContent>
          <Box sx={{ display: 'flex', flexDirection: 'column', gap: 2, mt: 1 }}>
            {errors.submit && (
              <Alert severity="error">{errors.submit}</Alert>
            )}

            <FormControl fullWidth error={!!errors.account_type}>
              <InputLabel>Account Type</InputLabel>
              <Select
                name="account_type"
                value={formData.account_type}
                onChange={handleChange}
                label="Account Type"
              >
                <MenuItem value="savings">Savings</MenuItem>
                <MenuItem value="current">Current</MenuItem>
                <MenuItem value="fixed_deposit">Fixed Deposit</MenuItem>
              </Select>
            </FormControl>

            <TextField
              name="initial_deposit"
              label="Initial Deposit"
              type="number"
              value={formData.initial_deposit}
              onChange={handleChange}
              error={!!errors.initial_deposit}
              helperText={errors.initial_deposit}
              fullWidth
              inputProps={{ min: 0, step: 0.01 }}
            />

            <TextField
              name="branch_code"
              label="Branch Code"
              value={formData.branch_code}
              onChange={handleChange}
              error={!!errors.branch_code}
              helperText={errors.branch_code}
              fullWidth
            />
          </Box>
        </DialogContent>
        <DialogActions>
          <Button onClick={onClose} disabled={loading}>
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
