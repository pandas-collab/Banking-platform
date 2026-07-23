import { createSlice, createAsyncThunk } from '@reduxjs/toolkit';

const initialState = {
  transactions: [],
  currentTransaction: null,
  loading: false,
  error: null,
  pagination: {
    currentPage: 1,
    totalPages: 1,
    totalItems: 0,
    itemsPerPage: 20
  }
};

export const fetchTransactions = createAsyncThunk(
  'transactions/fetchTransactions',
  async ({ accountId, page = 1, limit = 20, period = '30' }, { rejectWithValue }) => {
    try {
      // Mock API call - replace with actual API
      const mockTransactions = [
        {
          id: 1,
          account_id: accountId,
          type: 'credit',
          amount: 500.00,
          description: 'Salary deposit',
          reference: 'SAL2023001',
          running_balance: 5500.00,
          status: 'completed',
          created_at: '2023-12-15T09:00:00Z'
        },
        {
          id: 2,
          account_id: accountId,
          type: 'debit',
          amount: 50.00,
          description: 'ATM withdrawal',
          reference: 'ATM2023001',
          running_balance: 5450.00,
          status: 'completed',
          created_at: '2023-12-14T14:30:00Z'
        },
        {
          id: 3,
          account_id: accountId,
          type: 'debit',
          amount: 25.99,
          description: 'Online purchase',
          reference: 'POS2023001',
          running_balance: 5424.01,
          status: 'completed',
          created_at: '2023-12-13T11:15:00Z'
        },
        {
          id: 4,
          account_id: accountId,
          type: 'transfer',
          amount: 200.00,
          description: 'Transfer to savings',
          reference: 'TXF2023001',
          running_balance: 5224.01,
          status: 'completed',
          created_at: '2023-12-12T16:45:00Z'
        }
      ];

      return {
        transactions: mockTransactions,
        pagination: {
          currentPage: page,
          totalPages: 1,
          totalItems: mockTransactions.length,
          itemsPerPage: limit
        }
      };
    } catch (error) {
      return rejectWithValue(error.message);
    }
  }
);

export const createTransaction = createAsyncThunk(
  'transactions/createTransaction',
  async (transactionData, { rejectWithValue }) => {
    try {
      // Mock API call - replace with actual API
      const newTransaction = {
        id: Date.now(),
        account_id: transactionData.account_id,
        type: transactionData.type,
        amount: transactionData.amount,
        description: transactionData.description,
        reference: `TXN${Date.now()}`,
        status: 'pending',
        created_at: new Date().toISOString()
      };

      return newTransaction;
    } catch (error) {
      return rejectWithValue(error.message);
    }
  }
);

export const fetchTransactionById = createAsyncThunk(
  'transactions/fetchTransactionById',
  async (transactionId, { rejectWithValue }) => {
    try {
      // Mock API call - replace with actual API
      const mockTransaction = {
        id: transactionId,
        account_id: 1,
        type: 'credit',
        amount: 500.00,
        description: 'Salary deposit',
        reference: 'SAL2023001',
        running_balance: 5500.00,
        status: 'completed',
        created_at: '2023-12-15T09:00:00Z',
        metadata: {
          source: 'Direct deposit',
          employer: 'ACME Corp'
        }
      };

      return mockTransaction;
    } catch (error) {
      return rejectWithValue(error.message);
    }
  }
);

export const processTransfer = createAsyncThunk(
  'transactions/processTransfer',
  async (transferData, { rejectWithValue }) => {
    try {
      // Mock API call - replace with actual API
      const transfer = {
        id: Date.now(),
        from_account: transferData.from_account,
        to_account: transferData.to_account,
        amount: transferData.amount,
        description: transferData.description || 'Account transfer',
        reference: `TXF${Date.now()}`,
        status: 'processing',
        created_at: new Date().toISOString()
      };

      return transfer;
    } catch (error) {
      return rejectWithValue(error.message);
    }
  }
);

export const searchTransactions = createAsyncThunk(
  'transactions/searchTransactions',
  async ({ query, filters }, { rejectWithValue }) => {
    try {
      // Mock API call - replace with actual API
      const mockResults = [
        {
          id: 1,
          account_id: 1,
          type: 'credit',
          amount: 500.00,
          description: 'Salary deposit',
          reference: 'SAL2023001',
          running_balance: 5500.00,
          status: 'completed',
          created_at: '2023-12-15T09:00:00Z'
        }
      ].filter(transaction =>
        transaction.description.toLowerCase().includes(query.toLowerCase()) ||
        transaction.reference.toLowerCase().includes(query.toLowerCase())
      );

      return mockResults;
    } catch (error) {
      return rejectWithValue(error.message);
    }
  }
);

const transactionSlice = createSlice({
  name: 'transactions',
  initialState,
  reducers: {
    clearError: (state) => {
      state.error = null;
    },
    setCurrentTransaction: (state, action) => {
      state.currentTransaction = action.payload;
    },
    clearCurrentTransaction: (state) => {
      state.currentTransaction = null;
    },
    updateTransactionStatus: (state, action) => {
      const { transactionId, status } = action.payload;
      const transaction = state.transactions.find(txn => txn.id === transactionId);
      if (transaction) {
        transaction.status = status;
      }
      if (state.currentTransaction && state.currentTransaction.id === transactionId) {
        state.currentTransaction.status = status;
      }
    },
    clearTransactions: (state) => {
      state.transactions = [];
      state.pagination = {
        currentPage: 1,
        totalPages: 1,
        totalItems: 0,
        itemsPerPage: 20
      };
    }
  },
  extraReducers: (builder) => {
    builder
      // Fetch transactions
      .addCase(fetchTransactions.pending, (state) => {
        state.loading = true;
        state.error = null;
      })
      .addCase(fetchTransactions.fulfilled, (state, action) => {
        state.loading = false;
        state.transactions = action.payload.transactions;
        state.pagination = action.payload.pagination;
      })
      .addCase(fetchTransactions.rejected, (state, action) => {
echo 'Fix completed successfully'
