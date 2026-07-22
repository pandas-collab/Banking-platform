import { createSlice, createAsyncThunk } from '@reduxjs/toolkit';

const API_BASE_URL = process.env.REACT_APP_API_URL || 'http://localhost:8000/api/v1';

export const fetchCardsByAccount = createAsyncThunk(
  'cards/fetchByAccount',
  async (accountId, { rejectWithValue }) => {
    try {
      const response = await fetch(`${API_BASE_URL}/cards/account/${accountId}`, {
        headers: {
          'Authorization': `Bearer ${localStorage.getItem('token')}`,
          'Content-Type': 'application/json'
        }
      });

      if (!response.ok) {
        throw new Error('Failed to fetch cards');
      }

      return await response.json();
    } catch (error) {
      return rejectWithValue(error.message);
    }
  }
);

export const blockCard = createAsyncThunk(
  'cards/block',
  async ({ cardId, reason }, { rejectWithValue }) => {
    try {
      const response = await fetch(`${API_BASE_URL}/cards/${cardId}/block`, {
        method: 'POST',
        headers: {
          'Authorization': `Bearer ${localStorage.getItem('token')}`,
          'Content-Type': 'application/json'
        },
        body: JSON.stringify({ reason })
      });

      if (!response.ok) {
        const errorData = await response.json();
        throw new Error(errorData.detail || 'Failed to block card');
      }

      return await response.json();
    } catch (error) {
      return rejectWithValue(error.message);
    }
  }
);

export const unblockCard = createAsyncThunk(
  'cards/unblock',
  async (cardId, { rejectWithValue }) => {
    try {
      const response = await fetch(`${API_BASE_URL}/cards/${cardId}/unblock`, {
        method: 'POST',
        headers: {
          'Authorization': `Bearer ${localStorage.getItem('token')}`,
          'Content-Type': 'application/json'
        }
      });

      if (!response.ok) {
        const errorData = await response.json();
        throw new Error(errorData.detail || 'Failed to unblock card');
      }

      return await response.json();
    } catch (error) {
      return rejectWithValue(error.message);
    }
  }
);

export const createCard = createAsyncThunk(
  'cards/create',
  async (cardData, { rejectWithValue }) => {
    try {
      const response = await fetch(`${API_BASE_URL}/cards`, {
        method: 'POST',
        headers: {
          'Authorization': `Bearer ${localStorage.getItem('token')}`,
          'Content-Type': 'application/json'
        },
        body: JSON.stringify(cardData)
      });

      if (!response.ok) {
        const errorData = await response.json();
        throw new Error(errorData.detail || 'Failed to create card');
      }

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
      .addCase(fetchCardsByAccount.pending, (state) => {
        state.loading = true;
        state.error = null;
      })
      .addCase(fetchCardsByAccount.fulfilled, (state, action) => {
        state.loading = false;
        state.cards = action.payload;
      })
      .addCase(fetchCardsByAccount.rejected, (state, action) => {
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
      .addCase(unblockCard.pending, (state) => {
        state.blockLoading = true;
        state.error = null;
      })
      .addCase(unblockCard.fulfilled, (state, action) => {
        state.blockLoading = false;
        const index = state.cards.findIndex(card => card.id === action.payload.id);
        if (index !== -1) {
          state.cards[index] = action.payload;
        }
      })
      .addCase(unblockCard.rejected, (state, action) => {
        state.blockLoading = false;
        state.error = action.payload;
      })
      .addCase(createCard.pending, (state) => {
        state.loading = true;
        state.error = null;
      })
      .addCase(createCard.fulfilled, (state, action) => {
        state.loading = false;
        state.cards.push(action.payload);
      })
      .addCase(createCard.rejected, (state, action) => {
        state.loading = false;
        state.error = action.payload;
      });
  }
});

export const { clearError } = cardSlice.actions;
export default cardSlice.reducer;
