import React, { useState } from 'react';
import { useDispatch, useSelector } from 'react-redux';
import { blockCard, clearError } from '../../store/slices/cardSlice';

const BlockCard = ({ card, onClose }) => {
  const dispatch = useDispatch();
  const { loading, error } = useSelector(state => state.cards);

  const [reason, setReason] = useState('');
  const [showConfirm, setShowConfirm] = useState(false);

  const blockReasons = [
    { value: 'LOST', label: 'Lost Card' },
    { value: 'STOLEN', label: 'Stolen Card' },
    { value: 'DAMAGED', label: 'Damaged Card' },
    { value: 'SUSPICIOUS', label: 'Suspicious Activity' },
    { value: 'OTHER', label: 'Other' }
  ];

  const handleBlockCard = async () => {
    if (!reason) return;

    try {
      await dispatch(blockCard({ cardId: card.id, reason })).unwrap();
      if (onClose) onClose();
    } catch (error) {
      // Error handled by Redux
    }
  };

  if (!card) {
    return null;
  }

  return (
    <div className="block-card-modal">
      <div className="modal-content">
        <div className="modal-header">
          <h3>Block Card</h3>
          <button className="close-button" onClick={onClose}></button>
        </div>

        <div className="card-info">
          <div className="card-display">
            <div className="card-number">
              ****{card.card_number?.slice(-4)}
            </div>
            <div className="card-type">{card.card_type}</div>
            <div className="card-status">{card.status}</div>
          </div>
        </div>

        {error && (
          <div className="error-message">
            {error}
          </div>
        )}

        {!showConfirm ? (
          <div className="block-form">
            <div className="form-group">
              <label htmlFor="reason">Reason for blocking:</label>
              <select
                id="reason"
                value={reason}
                onChange={(e) => setReason(e.target.value)}
                required
              >
                <option value="">Select reason</option>
                {blockReasons.map(r => (
                  <option key={r.value} value={r.value}>
                    {r.label}
                  </option>
                ))}
              </select>
            </div>

            <div className="form-actions">
              <button
                type="button"
                className="cancel-button"
                onClick={onClose}
              >
                Cancel
              </button>
              <button
                type="button"
                className="block-button"
                onClick={() => setShowConfirm(true)}
                disabled={!reason}
              >
                Block Card
              </button>
            </div>
          </div>
        ) : (
          <div className="confirmation">
            <div className="warning-message">
              <p><strong>Warning:</strong> This action will immediately block your card.</p>
              <p>You will not be able to use this card for any transactions.</p>
              <p>Are you sure you want to continue?</p>
            </div>

            <div className="confirmation-actions">
              <button
                type="button"
                className="cancel-button"
                onClick={() => setShowConfirm(false)}
              >
                Cancel
              </button>
              <button
                type="button"
                className="confirm-block-button"
                onClick={handleBlockCard}
                disabled={loading}
              >
                {loading ? 'Blocking Card...' : 'Yes, Block Card'}
              </button>
            </div>
          </div>
        )}
      </div>
    </div>
  );
};

export default BlockCard;
