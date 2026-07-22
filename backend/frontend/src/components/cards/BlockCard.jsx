import React, { useState } from 'react';
import { useDispatch } from 'react-redux';
import {
  Dialog,
  DialogTitle,
  DialogContent,
  DialogActions,
  Button,
  Typography,
  FormControl,
  InputLabel,
  Select,
  MenuItem,
  TextField,
  Alert,
  Box
} from '@mui/material';
import { blockCard } from '../../store/slices/cardSlice';

const BlockCard = ({ open, onClose, card }) => {
  const dispatch = useDispatch();
  const [reason, setReason] = useState('');
  const [customReason, setCustomReason] = useState('');
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');

  const blockReasons = [
    { value: 'lost', label: 'Card Lost' },
    { value: 'stolen', label: 'Card Stolen' },
    { value: 'damaged', label: 'Card Damaged' },
    { value: 'suspicious', label: 'Suspicious Activity' },
    { value: 'customer_request', label: 'Customer Request' },
    { value: 'other', label: 'Other' }
  ];

  const handleBlock = async () => {
    if (!reason) {
      setError('Please select a reason for blocking the card');
      return;
    }

    if (reason === 'other' && !customReason.trim()) {
      setError('Please provide a custom reason');
      return;
    }

    try {
      setLoading(true);
      setError('');

      const blockData = {
        card_id: card.id,
        reason: reason === 'other' ? customReason : reason,
        blocked_by: 'customer' // or 'admin' depending on context
      };

      await dispatch(blockCard(blockData)).unwrap();

      onClose();
      setReason('');
      setCustomReason('');
    } catch (err) {
      setError(err.message || 'Failed to block card');
    } finally {
      setLoading(false);
    }
  };

  const handleClose = () => {
    if (!loading) {
      onClose();
      setReason('');
      setCustomReason('');
      setError('');
    }
  };

  return (
    <Dialog open={open} onClose={handleClose} maxWidth="sm" fullWidth>
      <DialogTitle>Block Card</DialogTitle>
      <DialogContent>
        {error && (
          <Alert severity="error" sx={{ mb: 2 }}>
            {error}
          </Alert>
        )}

        {card && (
          <Box sx={{ mb: 3 }}>
            <Typography variant="h6" gutterBottom>
              Card Details
            </Typography>
            <Typography variant="body2" color="textSecondary">
              Card Number: ****-****-****-{card.last_four_digits}
            </Typography>
            <Typography variant="body2" color="textSecondary">
              Card Type: {card.card_type}
            </Typography>
            <Typography variant="body2" color="textSecondary">
              Status: {card.status}
            </Typography>
          </Box>
        )}

        <Alert severity="warning" sx={{ mb: 2 }}>
          <Typography variant="body2">
            <strong>Warning:</strong> Blocking this card will prevent all transactions.
            This action cannot be easily reversed and may require issuing a new card.
          </Typography>
        </Alert>

        <FormControl fullWidth sx={{ mb: 2 }}>
          <InputLabel>Reason for Blocking</InputLabel>
          <Select
            value={reason}
            onChange={(e) => setReason(e.target.value)}
            label="Reason for Blocking"
          >
            {blockReasons.map((reasonOption) => (
              <MenuItem key={reasonOption.value} value={reasonOption.value}>
                {reasonOption.label}
              </MenuItem>
            ))}
          </Select>
        </FormControl>

        {reason === 'other' && (
          <TextField
            fullWidth
            label="Custom Reason"
            value={customReason}
            onChange={(e) => setCustomReason(e.target.value)}
            multiline
            rows={3}
            placeholder="Please specify the reason for blocking this card"
          />
        )}
      </DialogContent>

      <DialogActions>
        <Button onClick={handleClose} disabled={loading}>
          Cancel
        </Button>
        <Button
          onClick={handleBlock}
          variant="contained"
          color="error"
          disabled={loading || !reason}
        >
          {loading ? 'Blocking...' : 'Block Card'}
        </Button>
      </DialogActions>
    </Dialog>
  );
};

export default BlockCard;
