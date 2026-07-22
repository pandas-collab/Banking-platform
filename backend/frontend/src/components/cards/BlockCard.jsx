import React, { useState } from 'react';
import { useDispatch } from 'react-redux';
import {
  Dialog,
  DialogTitle,
  DialogContent,
  DialogActions,
  Button,
  Typography,
  TextField,
  Box,
  Alert
} from '@mui/material';
import { blockCard } from '../../store/slices/cardSlice';

const BlockCard = ({ open, onClose, card }) => {
  const dispatch = useDispatch();
  const [reason, setReason] = useState('');
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');

  const handleBlock = async () => {
    if (!reason.trim()) {
      setError('Please provide a reason for blocking the card');
      return;
    }

    setLoading(true);
    setError('');

    try {
      await dispatch(blockCard({
        cardId: card.id,
        reason: reason.trim()
      })).unwrap();

      setReason('');
      onClose();
    } catch (err) {
      setError(err.message || 'Failed to block card');
    } finally {
      setLoading(false);
    }
  };

  const handleClose = () => {
    setReason('');
    setError('');
    onClose();
  };

  return (
    <Dialog open={open} onClose={handleClose} maxWidth="sm" fullWidth>
      <DialogTitle>Block Card</DialogTitle>
      <DialogContent>
        <Box sx={{ mb: 2 }}>
          <Typography variant="body1" gutterBottom>
            Are you sure you want to block this card?
          </Typography>
          <Typography variant="body2" color="text.secondary">
            Card Number: **** **** **** {card?.card_number?.slice(-4)}
          </Typography>
          <Typography variant="body2" color="text.secondary">
            Card Type: {card?.card_type}
          </Typography>
        </Box>

        {error && (
          <Alert severity="error" sx={{ mb: 2 }}>
            {error}
          </Alert>
        )}

        <TextField
          fullWidth
          multiline
          rows={3}
          label="Reason for blocking"
          placeholder="Please provide a reason for blocking this card..."
          value={reason}
          onChange={(e) => setReason(e.target.value)}
          error={!!error && !reason.trim()}
          helperText={error && !reason.trim() ? 'Reason is required' : ''}
        />
      </DialogContent>
      <DialogActions>
        <Button onClick={handleClose} disabled={loading}>
          Cancel
        </Button>
        <Button
          onClick={handleBlock}
          variant="contained"
          color="error"
          disabled={loading || !reason.trim()}
        >
          {loading ? 'Blocking...' : 'Block Card'}
        </Button>
      </DialogActions>
    </Dialog>
  );
};

export default BlockCard;
