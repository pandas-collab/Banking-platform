import { createSlice, createAsyncThunk } from '@reduxjs/toolkit';
import axios from 'axios';

const API_BASE = process.env.REACT_APP_API_URL || 'http://localhost:8000/api/v1';

export const fetchTransactions = createAsyncThunk(
  'transactions/fetchTransactions',
  async ({ accountId, limit = 10 }, { rejectWithValue }) => {
    try {
      const token = localStorage.getItem('token');
      const response = await axios.get(`${API_BASE}/transactions/`, {
        params: { account_id: accountId, limit },
        headers: { Authorization: `Bearer ${token}` }
      });
      return response.data;
    } catch (error) {
      return rejectWithValue(error.response?.data?.message || 'Failed to fetch transactions');
    }
  }
);

export const createTransfer = createAsyncThunk(
  'transactions/createTransfer',
  async (transferData, { rejectWithValue }) => {
    try {
      const token = localStorage.getItem('token');
      const response = await axios.post(`${API_BASE}/transactions/transfer`, transferData, {
        headers: { Authorization: `Bearer ${token}` }
      });
      return response.data;
    } catch (error) {
      return rejectWithValue(error.response?.data?.message || 'Transfer failed');
    }
  }
);

const transactionSlice = createSlice({
  name: 'transactions',
  initialState: {
    transactions: [],
    loading: false,
    error: null,
    transferSuccess: false
  },
  reducers: {
    clearError: (state) => {
      state.error = null;
    },
    clearTransferSuccess: (state) => {
      state.transferSuccess = false;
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
      .addCase(createTransfer.pending, (state) => {
        state.loading = true;
        state.error = null;
        state.transferSuccess = false;
      })
      .addCase(createTransfer.fulfilled, (state, action) => {
        state.loading = false;
        state.transferSuccess = true;
        state.transactions.unshift(action.payload);
      })
      .addCase(createTransfer.rejected, (state, action) => {
        state.loading = false;
        state.error = action.payload;
      });
  }
});

export const { clearError, clearTransferSuccess } = transactionSlice.actions;
export default transactionSlice.reducer;
