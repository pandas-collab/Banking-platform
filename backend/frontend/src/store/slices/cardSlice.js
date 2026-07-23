import { createSlice, createAsyncThunk } from '@reduxjs/toolkit';
import cardService from '../../services/cardService';

export const fetchCards = createAsyncThunk(
  'cards/fetchCards',
  async (_, { rejectWithValue }) => {
    try {
      return await cardService.getCards();
    } catch (error) {
      return rejectWithValue(error.message);
    }
  }
);

export const blockCard = createAsyncThunk(
  'cards/blockCard',
  async ({ cardId, reason }, { rejectWithValue }) => {
    try {
      return await cardService.blockCard(cardId, reason);
    } catch (error) {
      return rejectWithValue(error.message);
    }
  }
);

export const createCard = createAsyncThunk(
  'cards/createCard',
  async (cardData, { rejectWithValue }) => {
    try {
      return await cardService.createCard(cardData);
    } catch (error) {
      return rejectWithValue(error.message);
    }
  }
);

const initialState = {
  cards: [],
  currentCard: null,
  loading: false,
  error: null
};

const cardSlice = createSlice({
  name: 'cards',
  initialState,
  reducers: {
    clearError: (state) => {
      state.error = null;
    },
    setCurrentCard: (state, action) => {
      state.currentCard = action.payload;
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
      .addCase(blockCard.fulfilled, (state, action) => {
        const index = state.cards.findIndex(card => card.id === action.payload.id);
        if (index !== -1) {
          state.cards[index] = action.payload;
        }
      })
      .addCase(createCard.fulfilled, (state, action) => {
        state.cards.push(action.payload);
      });
  }
});

export const { clearError, setCurrentCard } = cardSlice.actions;
export default cardSlice.reducer;
