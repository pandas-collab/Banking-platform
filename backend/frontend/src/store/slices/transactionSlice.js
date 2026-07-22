import { createSlice, createAsyncThunk } from '@reduxjs/toolkit';

const API_BASE_URL = process.env.REACT_APP_API_URL || 'http://localhost:8000/api/v1';

export const fetchTransactionHistory = createAsyncThunk(
  'transactions/fetchHistory',
  async ({ accountId, limit, offset }, { rejectWithValue }) => {
    try {
      const params = new URLSearchParams({
        limit: limit || 50,
        offset: offset || 0
      });

      const response = await fetch(`${API_BASE_URL}/transactions/account/${accountId}?${params}`, {
        headers: {
          'Authorization': `Bearer ${localStorage.getItem('token')}`,
          'Content-Type': 'application/json'
        }
      });

      if (!response.ok) {
        throw new Error('Failed to fetch transactions');
      }

      return await response.json();
    } catch (error) {
      return rejectWithValue(error.message);
    }
  }
);

export const fetchMiniStatement = createAsyncThunk(
  'transactions/fetchMiniStatement',
  async ({ accountId, limit = 10 }, { rejectWithValue }) => {
    try {
      const response = await fetch(`${API_BASE_URL}/transactions/account/${accountId}/mini-statement?limit=${limit}`, {
        headers: {
          'Authorization': `Bearer ${localStorage.getItem('token')}`,
          'Content-Type': 'application/json'
        }
      });

      if (!response.ok) {
        throw new Error('Failed to fetch mini statement');
      }

      return await response.json();
    } catch (error) {
      return rejectWithValue(error.message);
    }
  }
);

export const createTransfer = createAsyncThunk(
  'transactions/createTransfer',
  async (transferData, { rejectWithValue }) => {
    try {
      const response = await fetch(`${API_BASE_URL}/transactions/transfer`, {
        method: 'POST',
        headers: {
          'Authorization': `Bearer ${localStorage.getItem('token')}`,
          'Content-Type': 'application/json'
        },
        body: JSON.stringify(transferData)
      });

      if (!response.ok) {
        const errorData = await response.json();
        throw new Error(errorData.detail || 'Transfer failed');
      }

      return await response.json();
    } catch (error) {
      return rejectWithValue(error.message);
    }
  }
);

export const createDeposit = createAsyncThunk(
  'transactions/createDeposit',
  async (depositData, { rejectWithValue }) => {
    try {
      const response = await fetch(`${API_BASE_URL}/transactions/deposit`, {
        method: 'POST',
        headers: {
          'Authorization': `Bearer ${localStorage.getItem('token')}`,
          'Content-Type': 'application/json'
        },
        body: JSON.stringify(depositData)
      });

      if (!response.ok) {
        const errorData = await response.json();
        throw new Error(errorData.detail || 'Deposit failed');
      }

      return await response.json();
    } catch (error) {
      return rejectWithValue(error.message);
    }
  }
);

export const createWithdrawal = createAsyncThunk(
  'transactions/createWithdrawal',
  async (withdrawalData, { rejectWithValue }) => {
    try {
      const response = await fetch(`${API_BASE_URL}/transactions/withdrawal`, {
        method: 'POST',
        headers: {
          'Authorization': `Bearer ${localStorage.getItem('token')}`,
          'Content-Type': 'application/json'
        },
        body: JSON.stringify(withdrawalData)
      });

      if (!response.ok) {
        const errorData = await response.json();
        throw new Error(errorData.detail || 'Withdrawal failed');
      }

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
    miniStatement: [],
    loading: false,
    transferLoading: false,
    error: null,
    totalCount: 0
  },
  reducers: {
    clearError: (state) => {
      state.error = null;
    },
    clearTransactions: (state) => {
      state.transactions = [];
      state.miniStatement = [];
      state.totalCount = 0;
    }
  },
  extraReducers: (builder) => {
    builder
      .addCase(fetchTransactionHistory.pending, (state) => {
        state.loading = true;
        state.error = null;
      })
      .addCase(fetchTransactionHistory.fulfilled, (state, action) => {
        state.loading = false;
        state.transactions = action.payload.transactions || action.payload;
        state.totalCount = action.payload.total || action.payload.length;
      })
      .addCase(fetchTransactionHistory.rejected, (state, action) => {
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
      })
      .addCase(createTransfer.pending, (state) => {
        state.transferLoading = true;
        state.error = null;
      })
      .addCase(createTransfer.fulfilled, (state, action) => {
        state.transferLoading = false;
        state.transactions.unshift(action.payload);
      })
      .addCase(createTransfer.rejected, (state, action) => {
        state.transferLoading = false;
        state.error = action.payload;
      })
      .addCase(createDeposit.pending, (state) => {
        state.loading = true;
        state.error = null;
      })
      .addCase(createDeposit.fulfilled, (state, action) => {
        state.loading = false;
        state.transactions.unshift(action.payload);
      })
      .addCase(createDeposit.rejected, (state, action) => {
        state.loading = false;
        state.error = action.payload;
      })
      .addCase(createWithdrawal.pending, (state) => {
        state.loading = true;
        state.error = null;
      })
      .addCase(createWithdrawal.fulfilled, (state, action) => {
        state.loading = false;
        state.transactions.unshift(action.payload);
      })
      .addCase(createWithdrawal.rejected, (state, action) => {
        state.loading = false;
        state.error = action.payload;
      });
  }
});

export const { clearError, clearTransactions } = transactionSlice.actions;
export default transactionSlice.reducer;
