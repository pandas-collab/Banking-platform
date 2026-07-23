import { createSlice, createAsyncThunk } from '@reduxjs/toolkit';

// Async thunks
export const fetchCards = createAsyncThunk(
  'cards/fetchCards',
  async (_, { rejectWithValue }) => {
    try {
      const response = await fetch('/api/v1/cards', {
        headers: { 'Authorization': `Bearer ${localStorage.getItem('token')}` }
      });
      if (!response.ok) throw new Error('Failed to fetch cards');
      return await response.json();
    } catch (error) {
      return rejectWithValue(error.message);
    }
  }
);

export const blockCard = createAsyncThunk(
  'cards/blockCard',
  async ({ cardId, reason }, { rejectWithValue }) => {
    try {
      const response = await fetch(`/api/v1/cards/${cardId}/block`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'Authorization': `Bearer ${localStorage.getItem('token')}`
        },
        body: JSON.stringify({ reason })
      });
      if (!response.ok) throw new Error('Failed to block card');
      return await response.json();
    } catch (error) {
      return rejectWithValue(error.message);
    }
  }
);

export const unblockCard = createAsyncThunk(
  'cards/unblockCard',
  async (cardId, { rejectWithValue }) => {
    try {
      const response = await fetch(`/api/v1/cards/${cardId}/unblock`, {
        method: 'POST',
        headers: { 'Authorization': `Bearer ${localStorage.getItem('token')}` }
      });
      if (!response.ok) throw new Error('Failed to unblock card');
      return await response.json();
    } catch (error) {
      return rejectWithValue(error.message);
    }
  }
);

const cardSlice = createSlice({
  name: 'cards',
  initialState: {
    cards: [],
    loading: false,
    error: null,
    blockLoading: false
  },
  reducers: {
    clearError: (state) => {
      state.error = null;
    }
  },
  extraReducers: (builder) => {
    builder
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
      .addCase(blockCard.pending, (state) => {
        state.blockLoading = true;
        state.error = null;
      })
      .addCase(blockCard.fulfilled, (state, action) => {
        state.blockLoading = false;
        const index = state.cards.findIndex(card => card.id === action.payload.id);
        if (index !== -1) {
          state.cards[index] = action.payload;
        }
      })
      .addCase(blockCard.rejected, (state, action) => {
        state.blockLoading = false;
        state.error = action.payload;
      })
      .addCase(unblockCard.fulfilled, (state, action) => {
        const index = state.cards.findIndex(card => card.id === action.payload.id);
        if (index !== -1) {
          state.cards[index] = action.payload;
        }
      });
  }
});

export const { clearError } = cardSlice.actions;
export default cardSlice.reducer;
