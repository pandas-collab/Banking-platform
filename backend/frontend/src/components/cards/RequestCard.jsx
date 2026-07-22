import React, { useState } from 'react';
import { useDispatch, useSelector } from 'react-redux';
import {
  Dialog,
  DialogTitle,
  DialogContent,
  DialogActions,
  Button,
  TextField,
  Select,
  MenuItem,
  FormControl,
  InputLabel,
  Alert,
  Box,
  Typography,
  Stepper,
  Step,
  StepLabel
} from '@mui/material';
import { requestCard } from '../../store/slices/cardSlice';

const RequestCard = ({ open, onClose }) => {
  const dispatch = useDispatch();
  const { accounts } = useSelector(state => state.accounts);
  const { loading, error } = useSelector(state => state.cards);

  const [activeStep, setActiveStep] = useState(0);
  const [formData, setFormData] = useState({
    account_id: '',
    card_type: '',
    delivery_address: {
      street: '',
      city: '',
      state: '',
      postal_code: '',
      country: 'US'
    },
    pin: '',
    confirm_pin: ''
  });

  const steps = ['Select Account & Card Type', 'Delivery Address', 'Set PIN'];

  const cardTypes = [
    { value: 'debit', label: 'Debit Card' },
    { value: 'credit', label: 'Credit Card' },
    { value: 'prepaid', label: 'Prepaid Card' }
  ];

  const handleChange = (field, value) => {
    if (field.includes('.')) {
      const [parent, child] = field.split('.');
      setFormData(prev => ({
        ...prev,
        [parent]: {
          ...prev[parent],
          [child]: value
        }
      }));
    } else {
      setFormData(prev => ({
        ...prev,
        [field]: value
      }));
    }
  };

  const handleNext = () => {
    if (activeStep === 0 && (!formData.account_id || !formData.card_type)) {
      return;
    }
    if (activeStep === 1) {
      const { street, city, state, postal_code } = formData.delivery_address;
      if (!street || !city || !state || !postal_code) {
        return;
      }
    }
    setActiveStep(prev => prev + 1);
  };

  const handleBack = () => {
    setActiveStep(prev => prev - 1);
  };

  const handleSubmit = async () => {
    if (formData.pin !== formData.confirm_pin) {
      return;
    }

    if (formData.pin.length !== 4) {
      return;
    }

    try {
      const requestData = {
        account_id: formData.account_id,
        card_type: formData.card_type,
        delivery_address: formData.delivery_address,
        pin: formData.pin
      };

      await dispatch(requestCard(requestData)).unwrap();

      setFormData({
        account_id: '',
        card_type: '',
        delivery_address: {
          street: '',
          city: '',
          state: '',
          postal_code: '',
          country: 'US'
        },
        pin: '',
        confirm_pin: ''
      });
      setActiveStep(0);
      onClose();
    } catch (err) {
      console.error('Failed to request card:', err);
    }
  };

  const renderStepContent = () => {
    switch (activeStep) {
      case 0:
        return (
          <Box sx={{ display: 'flex', flexDirection: 'column', gap: 2 }}>
            <FormControl fullWidth required>
              <InputLabel>Select Account</InputLabel>
              <Select
                value={formData.account_id}
                onChange={(e) => handleChange('account_id', e.target.value)}
                label="Select Account"
              >
                {accounts.map(account => (
                  <MenuItem key={account.id} value={account.id}>
                    {account.account_type} - {account.account_number}
                  </MenuItem>
                ))}
              </Select>
            </FormControl>

            <FormControl fullWidth required>
              <InputLabel>Card Type</InputLabel>
              <Select
                value={formData.card_type}
                onChange={(e) => handleChange('card_type', e.target.value)}
                label="Card Type"
              >
                {cardTypes.map(type => (
                  <MenuItem key={type.value} value={type.value}>
                    {type.label}
                  </MenuItem>
                ))}
              </Select>
            </FormControl>
          </Box>
        );

      case 1:
        return (
          <Box sx={{ display: 'flex', flexDirection: 'column', gap: 2 }}>
            <Typography variant="h6" gutterBottom>
              Delivery Address
            </Typography>
            <TextField
              label="Street Address"
              value={formData.delivery_address.street}
              onChange={(e) => handleChange('delivery_address.street', e.target.value)}
              required
              fullWidth
            />
            <Box sx={{ display: 'flex', gap: 2 }}>
              <TextField
                label="City"
                value={formData.delivery_address.city}
                onChange={(e) => handleChange('delivery_address.city', e.target.value)}
                required
                fullWidth
              />
              <TextField
                label="State"
                value={formData.delivery_address.state}
                onChange={(e) => handleChange('delivery_address.state', e.target.value)}
                required
                fullWidth
              />
            </Box>
            <TextField
              label="Postal Code"
              value={formData.delivery_address.postal_code}
              onChange={(e) => handleChange('delivery_address.postal_code', e.target.value)}
              required
              fullWidth
            />
          </Box>
        );

      case 2:
        return (
          <Box sx={{ display: 'flex', flexDirection: 'column', gap: 2 }}>
            <Typography variant="h6" gutterBottom>
              Set Your PIN
            </Typography>
            <TextField
              label="PIN (4 digits)"
              type="password"
              value={formData.pin}
              onChange={(e) => handleChange('pin', e.target.value)}
              inputProps={{ maxLength: 4, pattern: '[0-9]{4}' }}
              required
              fullWidth
            />
            <TextField
              label="Confirm PIN"
              type="password"
              value={formData.confirm_pin}
              onChange={(e) => handleChange('confirm_pin', e.target.value)}
              inputProps={{ maxLength: 4, pattern: '[0-9]{4}' }}
              required
              fullWidth
              error={formData.pin !== formData.confirm_pin && formData.confirm_pin.length > 0}
              helperText={
                formData.pin !== formData.confirm_pin && formData.confirm_pin.length > 0
                  ? "PINs don't match"
                  : ""
              }
            />
          </Box>
        );

      default:
        return null;
    }
  };

  return (
    <Dialog open={open} onClose={onClose} maxWidth="md" fullWidth>
      <DialogTitle>Request New Card</DialogTitle>
      <DialogContent>
        {error && (
          <Alert severity="error" sx={{ mb: 2 }}>
            {error}
          </Alert>
        )}

        <Stepper activeStep={activeStep} sx={{ mb: 4 }}>
          {steps.map((label) => (
            <Step key={label}>
              <StepLabel>{label}</StepLabel>
            </Step>
          ))}
        </Stepper>

        {renderStepContent()}
      </DialogContent>

      <DialogActions>
        <Button onClick={onClose} disabled={loading}>
          Cancel
        </Button>
        {activeStep > 0 && (
          <Button onClick={handleBack} disabled={loading}>
            Back
          </Button>
        )}
        {activeStep < steps.length - 1 ? (
          <Button onClick={handleNext} variant="contained">
            Next
          </Button>
        ) : (
          <Button
            onClick={handleSubmit}
            variant="contained"
            disabled={loading || formData.pin !== formData.confirm_pin || formData.pin.length !== 4}
          >
            {loading ? 'Submitting...' : 'Submit Request'}
          </Button>
        )}
      </DialogActions>
    </Dialog>
  );
};

export default RequestCard;
