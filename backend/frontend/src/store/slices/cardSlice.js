import { createSlice, createAsyncThunk } from '@reduxjs/toolkit';

const initialState = {
  cards: [],
  currentCard: null,
  loading: false,
  error: null
};

export const fetchCards = createAsyncThunk(
  'cards/fetchCards',
  async (_, { rejectWithValue }) => {
    try {
      // Mock API call - replace with actual API
      const mockCards = [
        {
          id: 1,
          card_number: '****-****-****-1234',
          last_four_digits: '1234',
          card_type: 'debit',
          status: 'active',
          expiry_date: '12/25',
          account_id: 1,
          created_at: '2023-01-15'
        },
        {
          id: 2,
          card_number: '****-****-****-5678',
          last_four_digits: '5678',
          card_type: 'credit',
          status: 'blocked',
          expiry_date: '08/26',
          account_id: 2,
          created_at: '2023-03-10'
        }
      ];

      return mockCards;
    } catch (error) {
      return rejectWithValue(error.message);
    }
  }
);

export const requestCard = createAsyncThunk(
  'cards/requestCard',
  async (cardData, { rejectWithValue }) => {
    try {
      // Mock API call - replace with actual API
      const newCard = {
        id: Date.now(),
        card_number: '****-****-****-' + Math.random().toString().substr(2, 4),
        last_four_digits: Math.random().toString().substr(2, 4),
        card_type: cardData.card_type,
        status: 'pending',
        expiry_date: '12/28',
        account_id: cardData.account_id,
        delivery_address: cardData.delivery_address,
        created_at: new Date().toISOString()
      };

      return newCard;
    } catch (error) {
      return rejectWithValue(error.message);
    }
  }
);

export const blockCard = createAsyncThunk(
  'cards/blockCard',
  async (blockData, { rejectWithValue }) => {
    try {
      // Mock API call - replace with actual API
      const updatedCard = {
        id: blockData.card_id,
        status: 'blocked',
        block_reason: blockData.reason,
        blocked_at: new Date().toISOString(),
        blocked_by: blockData.blocked_by
      };

      return updatedCard;
    } catch (error) {
      return rejectWithValue(error.message);
    }
  }
);

export const unblockCard = createAsyncThunk(
  'cards/unblockCard',
  async (cardId, { rejectWithValue }) => {
    try {
      // Mock API call - replace with actual API
      const updatedCard = {
        id: cardId,
        status: 'active',
        block_reason: null,
        unblocked_at: new Date().toISOString()
      };

      return updatedCard;
    } catch (error) {
      return rejectWithValue(error.message);
    }
  }
);

export const fetchCardTransactions = createAsyncThunk(
  'cards/fetchCardTransactions',
  async ({ cardId, limit = 50 }, { rejectWithValue }) => {
    try {
      // Mock API call - replace with actual API
      const mockTransactions = [
        {
          id: 1,
          card_id: cardId,
          merchant: 'Amazon',
          amount: 49.99,
          type: 'purchase',
          status: 'completed',
          created_at: '2023-12-15T10:30:00Z'
        },
        {
          id: 2,
          card_id: cardId,
          merchant: 'Starbucks',
          amount: 5.75,
          type: 'purchase',
          status: 'completed',
          created_at: '2023-12-14T08:15:00Z'
        }
      ];

      return mockTransactions;
    } catch (error) {
      return rejectWithValue(error.message);
    }
  }
);

export const updateCardLimits = createAsyncThunk(
  'cards/updateCardLimits',
  async ({ cardId, limits }, { rejectWithValue }) => {
    try {
      // Mock API call - replace with actual API
      const updatedCard = {
        id: cardId,
        daily_limit: limits.daily_limit,
        monthly_limit: limits.monthly_limit,
        per_transaction_limit: limits.per_transaction_limit,
        updated_at: new Date().toISOString()
      };

      return updatedCard;
    } catch (error) {
      return rejectWithValue(error.message);
    }
  }
);

const cardSlice = createSlice({
  name: 'cards',
  initialState,
  reducers: {
    clearError: (state) => {
      state.error = null;
    },
    setCurrentCard: (state, action) => {
      state.currentCard = action.payload;
    },
    clearCurrentCard: (state) => {
      state.currentCard = null;
    },
    updateCardStatus: (state, action) => {
      const { cardId, status } = action.payload;
      const card = state.cards.find(card => card.id === cardId);
      if (card) {
        card.status = status;
      }
      if (state.currentCard && state.currentCard.id === cardId) {
        state.currentCard.status = status;
      }
    }
  },
  extraReducers: (builder) => {
    builder
      // Fetch cards
      .addCase(fetchCards.pending, (state) => {
        state.loading = true;
        state.error = null;
      })
      .addCase(fetchCards.fulfilled, (state, action) => {
        state.loading = false;
        state.cards = action.payload;
      })
      .addCase(fetchCards.rejected, (state, action) => {
        state.loading = false;
        state.error = action.payload;
      })

      // Request card
      .addCase(requestCard.pending, (state) => {
        state.loading = true;
        state.error = null;
      })
      .addCase(requestCard.fulfilled, (state, action) => {
        state.loading = false;
        state.cards.push(action.payload);
      })
      .addCase(requestCard.rejected, (state, action) => {
        state.loading = false;
        state.error = action.payload;
      })

      // Block card
      .addCase(blockCard.pending, (state) => {
        state.loading = true;
        state.error = null;
      })
      .addCase(blockCard.fulfilled, (state, action) => {
        state.loading = false;

        // Update in cards list
        const index = state.cards.findIndex(card => card.id === action.payload.id);
        if (index !== -1) {
          state.cards[index] = { ...state.cards[index], ...action.payload };
        }

        // Update current card if it's the same
        if (state.currentCard && state.currentCard.id === action.payload.id) {
          state.currentCard = { ...state.currentCard, ...action.payload };
        }
      })
      .addCase(blockCard.rejected, (state, action) => {
        state.loading = false;
        state.error = action.payload;
      })

      // Unblock card
      .addCase(unblockCard.pending, (state) => {
        state.loading = true;
        state.error = null;
      })
      .addCase(unblockCard.fulfilled, (state, action) => {
        state.loading = false;

        // Update in cards list
        const index = state.cards.findIndex(card => card.id === action.payload.id);
        if (index !== -1) {
          state.cards[index] = { ...state.cards[index], ...action.payload };
        }

        // Update current card if it's the same
        if (state.currentCard && state.currentCard.id === action.payload.id) {
          state.currentCard = { ...state.currentCard, ...action.payload };
        }
      })
      .addCase(unblockCard.rejected, (state, action) => {
        state.loading = false;
        state.error = action.payload;
      })

      // Update card limits
      .addCase(updateCardLimits.pending, (state) => {
        state.loading = true;
        state.error = null;
      })
      .addCase(updateCardLimits.fulfilled, (state, action) => {
        state.loading = false;

        // Update in cards list
        const index = state.cards.findIndex(card => card.id === action.payload.id);
        if (index !== -1) {
          state.cards[index] = { ...state.cards[index], ...action.payload };
        }

        // Update current card if it's the same
        if (state.currentCard && state.currentCard.id === action.payload.id) {
          state.currentCard = { ...state.currentCard, ...action.payload };
        }
      })
      .addCase(updateCardLimits.rejected, (state, action) => {
        state.loading = false;
        state.error = action.payload;
      });
  }
});

export const {
  clearError,
  setCurrentCard,
  clearCurrentCard,
  updateCardStatus
} = cardSlice.actions;

export default cardSlice.reducer;
