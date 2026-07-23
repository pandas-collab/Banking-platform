import React, { useState } from 'react';
import {
  Dialog,
  DialogTitle,
  DialogContent,
  DialogActions,
  Button,
  TextField,
  Alert,
  Typography,
  Box,
  FormControl,
  InputLabel,
  Select,
  MenuItem
} from '@mui/material';
import { useDispatch } from 'react-redux';
import { blockCard } from '../../store/slices/cardSlice';

const BlockCard = ({ open, onClose, card }) => {
  const dispatch = useDispatch();
  const [reason, setReason] = useState('');
  const [customReason, setCustomReason] = useState('');
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');

  const predefinedReasons = [
    'Lost Card',
    'Stolen Card',
    'Suspicious Activity',
    'Damaged Card',
    'Temporary Block',
    'Other'
  ];

  const handleSubmit = async (event) => {
    event.preventDefault();
    setLoading(true);
    setError('');

    try {
      if (!reason) {
        throw new Error('Please select a reason for blocking the card');
      }

      if (reason === 'Other' && !customReason.trim()) {
        throw new Error('Please provide a custom reason');
      }

      const blockReason = reason === 'Other' ? customReason : reason;

      await dispatch(blockCard({
        cardId: card.id,
        reason: blockReason
      })).unwrap();

      handleClose();
    } catch (err) {
      setError(err.message || 'Failed to block card');
    } finally {
      setLoading(false);
    }
  };

  const handleClose = () => {
    setReason('');
    setCustomReason('');
    setError('');
    onClose();
  };

  if (!card) {
    return null;
  }

  return (
    <Dialog open={open} onClose={handleClose} maxWidth="sm" fullWidth>
      <DialogTitle>Block Card</DialogTitle>
      <form onSubmit={handleSubmit}>
        <DialogContent>
          {error && (
            <Alert severity="error" sx={{ mb: 2 }}>
              {error}
            </Alert>
          )}

          <Alert severity="warning" sx={{ mb: 3 }}>
            <Typography variant="body2">
              <strong>Warning:</strong> Blocking this card will prevent all transactions.
              This action can be reversed by unblocking the card.
            </Typography>
          </Alert>

          <Box sx={{ mb: 3 }}>
            <Typography variant="subtitle1" gutterBottom>
              Card Details
            </Typography>
            <Typography variant="body2" color="text.secondary">
              Card Number: ****-****-****-{card.lastFour || '0000'}
            </Typography>
            <Typography variant="body2" color="text.secondary">
              Card Type: {card.type || 'N/A'}
            </Typography>
            <Typography variant="body2" color="text.secondary">
              Status: {card.status || 'Active'}
            </Typography>
          </Box>

          <FormControl fullWidth required sx={{ mb: 2 }}>
            <InputLabel>Reason for Blocking</InputLabel>
            <Select
              value={reason}
              onChange={(e) => setReason(e.target.value)}
              label="Reason for Blocking"
            >
              {predefinedReasons.map((reasonOption) => (
                <MenuItem key={reasonOption} value={reasonOption}>
                  {reasonOption}
                </MenuItem>
              ))}
            </Select>
          </FormControl>

          {reason === 'Other' && (
            <TextField
              label="Custom Reason"
              value={customReason}
              onChange={(e) => setCustomReason(e.target.value)}
              fullWidth
              multiline
              rows={3}
              required
              placeholder="Please specify the reason for blocking this card..."
            />
          )}
        </DialogContent>
        <DialogActions>
          <Button onClick={handleClose} disabled={loading}>
            Cancel
          </Button>
          <Button
            type="submit"
            variant="contained"
            color="error"
            disabled={loading}
          >
            {loading ? 'Blocking...' : 'Block Card'}
          </Button>
        </DialogActions>
      </form>
    </Dialog>
  );
};

export default BlockCard;
