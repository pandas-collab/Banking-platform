import { createSlice, createAsyncThunk } from '@reduxjs/toolkit';

const initialState = {
  accounts: [],
  currentAccount: null,
  loading: false,
  error: null
};

export const fetchAccounts = createAsyncThunk(
  'accounts/fetchAccounts',
  async (_, { rejectWithValue }) => {
    try {
      // Mock API call - replace with actual API
      const mockAccounts = [
        {
          id: 1,
          account_number: '1234567890',
          account_type: 'savings',
          balance: 5000.00,
          available_balance: 4800.00,
          status: 'active',
          created_at: '2023-01-15'
        },
        {
          id: 2,
          account_number: '0987654321',
          account_type: 'checking',
          balance: 1200.50,
          available_balance: 1200.50,
          status: 'active',
          created_at: '2023-02-20'
        }
      ];

      return mockAccounts;
    } catch (error) {
      return rejectWithValue(error.message);
    }
  }
);

export const createAccount = createAsyncThunk(
  'accounts/createAccount',
  async (accountData, { rejectWithValue }) => {
    try {
      // Mock API call - replace with actual API
      const newAccount = {
        id: Date.now(),
        account_number: Math.random().toString().substr(2, 10),
        account_type: accountData.account_type,
        balance: accountData.initial_deposit || 0,
        available_balance: accountData.initial_deposit || 0,
        currency: accountData.currency || 'USD',
        status: 'active',
        created_at: new Date().toISOString()
      };

      return newAccount;
    } catch (error) {
      return rejectWithValue(error.message);
    }
  }
);

export const fetchAccountById = createAsyncThunk(
  'accounts/fetchAccountById',
  async (accountId, { rejectWithValue }) => {
    try {
      // Mock API call - replace with actual API
      const mockAccount = {
        id: accountId,
        account_number: '1234567890',
        account_type: 'savings',
        balance: 5000.00,
        available_balance: 4800.00,
        status: 'active',
        created_at: '2023-01-15',
        last_transaction_date: '2023-12-15'
      };

      return mockAccount;
    } catch (error) {
      return rejectWithValue(error.message);
    }
  }
);

export const updateAccount = createAsyncThunk(
  'accounts/updateAccount',
  async ({ accountId, updateData }, { rejectWithValue }) => {
    try {
      // Mock API call - replace with actual API
      const updatedAccount = {
        id: accountId,
        ...updateData,
        updated_at: new Date().toISOString()
      };

      return updatedAccount;
    } catch (error) {
      return rejectWithValue(error.message);
    }
  }
);

const accountSlice = createSlice({
  name: 'accounts',
  initialState,
  reducers: {
    clearError: (state) => {
      state.error = null;
    },
    setCurrentAccount: (state, action) => {
      state.currentAccount = action.payload;
    },
    clearCurrentAccount: (state) => {
      state.currentAccount = null;
    },
    updateAccountBalance: (state, action) => {
      const { accountId, newBalance } = action.payload;
      const account = state.accounts.find(acc => acc.id === accountId);
      if (account) {
        account.balance = newBalance;
        account.available_balance = newBalance;
      }
      if (state.currentAccount && state.currentAccount.id === accountId) {
        state.currentAccount.balance = newBalance;
        state.currentAccount.available_balance = newBalance;
      }
    }
  },
  extraReducers: (builder) => {
    builder
      // Fetch accounts
      .addCase(fetchAccounts.pending, (state) => {
        state.loading = true;
        state.error = null;
      })
      .addCase(fetchAccounts.fulfilled, (state, action) => {
        state.loading = false;
        state.accounts = action.payload;
      })
      .addCase(fetchAccounts.rejected, (state, action) => {
        state.loading = false;
        state.error = action.payload;
      })

      // Create account
      .addCase(createAccount.pending, (state) => {
        state.loading = true;
        state.error = null;
      })
      .addCase(createAccount.fulfilled, (state, action) => {
        state.loading = false;
        state.accounts.push(action.payload);
      })
      .addCase(createAccount.rejected, (state, action) => {
        state.loading = false;
        state.error = action.payload;
      })

      // Fetch account by ID
      .addCase(fetchAccountById.pending, (state) => {
        state.loading = true;
        state.error = null;
      })
      .addCase(fetchAccountById.fulfilled, (state, action) => {
        state.loading = false;
        state.currentAccount = action.payload;

        // Update in accounts list if it exists
        const index = state.accounts.findIndex(acc => acc.id === action.payload.id);
        if (index !== -1) {
          state.accounts[index] = action.payload;
        }
      })
      .addCase(fetchAccountById.rejected, (state, action) => {
        state.loading = false;
        state.error = action.payload;
      })

      // Update account
      .addCase(updateAccount.pending, (state) => {
        state.loading = true;
        state.error = null;
      })
      .addCase(updateAccount.fulfilled, (state, action) => {
        state.loading = false;

        // Update in accounts list
        const index = state.accounts.findIndex(acc => acc.id === action.payload.id);
        if (index !== -1) {
          state.accounts[index] = { ...state.accounts[index], ...action.payload };
        }

        // Update current account if it's the same
        if (state.currentAccount && state.currentAccount.id === action.payload.id) {
          state.currentAccount = { ...state.currentAccount, ...action.payload };
        }
      })
      .addCase(updateAccount.rejected, (state, action) => {
        state.loading = false;
        state.error = action.payload;
      });
  }
});

export const {
  clearError,
  setCurrentAccount,
  clearCurrentAccount,
  updateAccountBalance
} = accountSlice.actions;

export default accountSlice.reducer;
