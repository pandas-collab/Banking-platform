import { createSlice, createAsyncThunk } from '@reduxjs/toolkit';

// Async thunks
export const fetchTransactions = createAsyncThunk(
  'transactions/fetchTransactions',
  async ({ accountId, limit = 10 }, { rejectWithValue }) => {
    try {
      const response = await fetch(`/api/v1/transactions?account_id=${accountId}&limit=${limit}`, {
        headers: { 'Authorization': `Bearer ${localStorage.getItem('token')}` }
      });
      if (!response.ok) throw new Error('Failed to fetch transactions');
      return await response.json();
    } catch (error) {
      return rejectWithValue(error.message);
    }
  }
);

export const fetchMiniStatement = createAsyncThunk(
  'transactions/fetchMiniStatement',
  async (accountId, { rejectWithValue }) => {
    try {
      const response = await fetch(`/api/v1/transactions/mini-statement/${accountId}`, {
        headers: { 'Authorization': `Bearer ${localStorage.getItem('token')}` }
      });
      if (!response.ok) throw new Error('Failed to fetch mini statement');
      return await response.json();
    } catch (error) {
      return rejectWithValue(error.message);
    }
  }
);

const transactionSlice = createSlice({
  name: 'transactions',
  initialState: {
    transactions: [],
    miniStatement: null,
    loading: false,
    error: null
  },
  reducers: {
    clearError: (state) => {
      state.error = null;
    },
    clearMiniStatement: (state) => {
      state.miniStatement = null;
    }
  },
  extraReducers: (builder) => {
    builder
      .addCase(fetchTransactions.pending, (state) => {
        state.loading = true;
        state.error = null;
      })
      .addCase(fetchTransactions.fulfilled, (state, action) => {
        state.loading = false;
        state.transactions = action.payload;
      })
      .addCase(fetchTransactions.rejected, (state, action) => {
        state.loading = false;
        state.error = action.payload;
      })
      .addCase(fetchMiniStatement.pending, (state) => {
        state.loading = true;
        state.error = null;
      })
      .addCase(fetchMiniStatement.fulfilled, (state, action) => {
        state.loading = false;
        state.miniStatement = action.payload;
      })
      .addCase(fetchMiniStatement.rejected, (state, action) => {
        state.loading = false;
        state.error = action.payload;
      });
  }
});

export const { clearError, clearMiniStatement } = transactionSlice.actions;
export default transactionSlice.reducer;
