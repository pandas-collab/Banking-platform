import { createSlice, createAsyncThunk } from '@reduxjs/toolkit';
import accountService from '../../services/accountService';

export const fetchAccounts = createAsyncThunk(
  'accounts/fetchAccounts',
  async (_, { rejectWithValue }) => {
    try {
      return await accountService.getAccounts();
    } catch (error) {
      return rejectWithValue(error.message);
    }
  }
);

export const fetchAccountById = createAsyncThunk(
  'accounts/fetchAccountById',
  async (accountId, { rejectWithValue }) => {
    try {
      return await accountService.getAccountById(accountId);
    } catch (error) {
      return rejectWithValue(error.message);
    }
  }
);

export const createAccount = createAsyncThunk(
  'accounts/createAccount',
  async (accountData, { rejectWithValue }) => {
    try {
      return await accountService.createAccount(accountData);
    } catch (error) {
      return rejectWithValue(error.message);
    }
  }
);

export const updateAccount = createAsyncThunk(
  'accounts/updateAccount',
  async ({ accountId, updateData }, { rejectWithValue }) => {
    try {
      return await accountService.updateAccount(accountId, updateData);
    } catch (error) {
      return rejectWithValue(error.message);
    }
  }
);

export const deleteAccount = createAsyncThunk(
  'accounts/deleteAccount',
  async (accountId, { rejectWithValue }) => {
    try {
      await accountService.deleteAccount(accountId);
      return accountId;
    } catch (error) {
      return rejectWithValue(error.message);
    }
  }
);

export const transfer = createAsyncThunk(
  'accounts/transfer',
  async (transferData, { rejectWithValue }) => {
    try {
      return await accountService.transfer(transferData);
    } catch (error) {
      return rejectWithValue(error.message);
    }
  }
);

const initialState = {
  accounts: [],
  currentAccount: null,
  loading: false,
  error: null,
  transferStatus: 'idle'
};

const accountSlice = createSlice({
  name: 'accounts',
  initialState,
  reducers: {
    clearError: (state) => {
      state.error = null;
    },
    clearCurrentAccount: (state) => {
      state.currentAccount = null;
    },
    setCurrentAccount: (state, action) => {
      state.currentAccount = action.payload;
    },
    resetTransferStatus: (state) => {
      state.transferStatus = 'idle';
    }
  },
  extraReducers: (builder) => {
    builder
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
      .addCase(fetchAccountById.pending, (state) => {
        state.loading = true;
        state.error = null;
      })
      .addCase(fetchAccountById.fulfilled, (state, action) => {
        state.loading = false;
        state.currentAccount = action.payload;
      })
      .addCase(fetchAccountById.rejected, (state, action) => {
        state.loading = false;
        state.error = action.payload;
      })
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
      .addCase(updateAccount.fulfilled, (state, action) => {
        const index = state.accounts.findIndex(acc => acc.id === action.payload.id);
        if (index !== -1) {
          state.accounts[index] = action.payload;
        }
        if (state.currentAccount && state.currentAccount.id === action.payload.id) {
          state.currentAccount = action.payload;
        }
      })
      .addCase(deleteAccount.fulfilled, (state, action) => {
        state.accounts = state.accounts.filter(acc => acc.id !== action.payload);
        if (state.currentAccount && state.currentAccount.id === action.payload) {
          state.currentAccount = null;
        }
      })
      .addCase(transfer.pending, (state) => {
        state.transferStatus = 'pending';
        state.error = null;
      })
      .addCase(transfer.fulfilled, (state) => {
        state.transferStatus = 'fulfilled';
      })
      .addCase(transfer.rejected, (state, action) => {
        state.transferStatus = 'rejected';
        state.error = action.payload;
      });
  }
});

export const { clearError, clearCurrentAccount, setCurrentAccount, resetTransferStatus } = accountSlice.actions;
export default accountSlice.reducer;
