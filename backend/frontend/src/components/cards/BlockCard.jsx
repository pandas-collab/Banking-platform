import React, { useState, useEffect } from 'react';
import { useSelector, useDispatch } from 'react-redux';
import { fetchCards, blockCard, unblockCard, clearError } from '../../store/slices/cardSlice';

const BlockCard = () => {
  const dispatch = useDispatch();
  const { cards, loading, blockLoading, error } = useSelector(state => state.cards);

  const [selectedCard, setSelectedCard] = useState('');
  const [blockReason, setBlockReason] = useState('');
  const [showBlockModal, setShowBlockModal] = useState(false);
  const [cardToBlock, setCardToBlock] = useState(null);

  useEffect(() => {
    dispatch(fetchCards());
  }, [dispatch]);

  const blockReasons = [
    { value: 'LOST', label: 'Lost Card' },
    { value: 'STOLEN', label: 'Stolen Card' },
    { value: 'COMPROMISED', label: 'Security Compromised' },
    { value: 'SUSPICIOUS_ACTIVITY', label: 'Suspicious Activity' },
    { value: 'USER_REQUEST', label: 'User Request' },
    { value: 'OTHER', label: 'Other' }
  ];

  const handleBlockCard = (card) => {
    setCardToBlock(card);
    setShowBlockModal(true);
  };

  const confirmBlockCard = async () => {
    if (!cardToBlock || !blockReason) return;

    try {
      await dispatch(blockCard({
        cardId: cardToBlock.id,
        reason: blockReason
      })).unwrap();

      setShowBlockModal(false);
      setCardToBlock(null);
      setBlockReason('');
    } catch (err) {
      console.error('Failed to block card:', err);
    }
  };

  const handleUnblockCard = async (cardId) => {
    try {
      await dispatch(unblockCard(cardId)).unwrap();
    } catch (err) {
      console.error('Failed to unblock card:', err);
    }
  };

  const formatCardNumber = (cardNumber) => {
    if (!cardNumber) return '';
    return cardNumber.replace(/(\d{4})(\d{4})(\d{4})(\d{4})/, '**** **** **** $4');
  };

  const getStatusColor = (status) => {
    switch (status?.toLowerCase()) {
      case 'active': return 'green';
      case 'blocked': return 'red';
      case 'suspended': return 'orange';
      default: return 'gray';
    }
  };

  if (loading) {
    return (
      <div className="block-card loading">
        <div className="spinner"></div>
        <p>Loading cards...</p>
      </div>
    );
  }

  return (
    <div className="block-card">
      <div className="header">
        <h2>Card Management</h2>
        {error && (
          <div className="alert alert-error">
            {error}
            <button onClick={() => dispatch(clearError())} className="close-btn">&times;</button>
          </div>
        )}
      </div>

      <div className="cards-grid">
        {cards.map(card => (
          <div key={card.id} className="card-item">
            <div className="card-visual">
              <div className={`card-status ${getStatusColor(card.status)}`}>
                {card.status}
              </div>
              <div className="card-number">
                {formatCardNumber(card.card_number)}
              </div>
              <div className="card-details">
                <div className="card-type">{card.card_type}</div>
                <div className="card-holder">{card.card_holder_name}</div>
                <div className="expiry">Expires: {card.expiry_date}</div>
              </div>
            </div>

            <div className="card-actions">
              {card.status === 'ACTIVE' ? (
                <button
                  onClick={() => handleBlockCard(card)}
                  className="btn btn-danger"
                  disabled={blockLoading}
                >
                  {blockLoading ? 'Blocking...' : 'Block Card'}
                </button>
              ) : card.status === 'BLOCKED' ? (
                <button
                  onClick={() => handleUnblockCard(card.id)}
                  className="btn btn-success"
                  disabled={blockLoading}
                >
                  {blockLoading ? 'Unblocking...' : 'Unblock Card'}
                </button>
              ) : (
                <span className="status-message">Card is {card.status.toLowerCase()}</span>
              )}
            </div>
          </div>
        ))}
      </div>

      {cards.length === 0 && (
        <div className="no-cards">
          <p>No cards found. Apply for a card to get started.</p>
        </div>
      )}

      {showBlockModal && (
        <div className="modal-overlay">
          <div className="modal">
            <div className="modal-header">
              <h3>Block Card</h3>
              <button onClick={() => setShowBlockModal(false)} className="close-btn">&times;</button>
            </div>

            <div className="modal-body">
              <p>You are about to block card: <strong>{formatCardNumber(cardToBlock?.card_number)}</strong></p>

              <div className="form-group">
                <label htmlFor="blockReason">Reason for blocking:</label>
                <select
                  id="blockReason"
                  value={blockReason}
                  onChange={(e) => setBlockReason(e.target.value)}
                  required
                >
                  <option value="">Select a reason</option>
                  {blockReasons.map(reason => (
                    <option key={reason.value} value={reason.value}>
                      {reason.label}
                    </option>
                  ))}
                </select>
              </div>
            </div>

            <div className="modal-footer">
              <button
                onClick={() => setShowBlockModal(false)}
                className="btn btn-secondary"
                disabled={blockLoading}
              >
                Cancel
              </button>
              <button
                onClick={confirmBlockCard}
                className="btn btn-danger"
                disabled={blockLoading || !blockReason}
              >
                {blockLoading ? 'Blocking...' : 'Block Card'}
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};

export default BlockCard;
