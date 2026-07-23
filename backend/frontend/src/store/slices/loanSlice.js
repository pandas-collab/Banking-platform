import { createSlice, createAsyncThunk } from '@reduxjs/toolkit';

// Async thunks
export const fetchLoans = createAsyncThunk(
  'loans/fetchLoans',
  async (_, { rejectWithValue }) => {
    try {
      const response = await fetch('/api/v1/loans', {
        headers: { 'Authorization': `Bearer ${localStorage.getItem('token')}` }
      });
      if (!response.ok) throw new Error('Failed to fetch loans');
      return await response.json();
    } catch (error) {
      return rejectWithValue(error.message);
    }
  }
);

export const applyForLoan = createAsyncThunk(
  'loans/applyForLoan',
  async (loanData, { rejectWithValue }) => {
    try {
      const response = await fetch('/api/v1/loans/apply', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'Authorization': `Bearer ${localStorage.getItem('token')}`
        },
        body: JSON.stringify(loanData)
      });
      if (!response.ok) throw new Error('Failed to apply for loan');
      return await response.json();
    } catch (error) {
      return rejectWithValue(error.message);
    }
  }
);

export const fetchRepaymentSchedule = createAsyncThunk(
  'loans/fetchRepaymentSchedule',
  async (loanId, { rejectWithValue }) => {
    try {
      const response = await fetch(`/api/v1/loans/${loanId}/repayment-schedule`, {
        headers: { 'Authorization': `Bearer ${localStorage.getItem('token')}` }
      });
      if (!response.ok) throw new Error('Failed to fetch repayment schedule');
      return await response.json();
    } catch (error) {
      return rejectWithValue(error.message);
    }
  }
);

const loanSlice = createSlice({
  name: 'loans',
  initialState: {
    loans: [],
    repaymentSchedule: null,
    loading: false,
    error: null,
    applyLoading: false
  },
  reducers: {
    clearError: (state) => {
      state.error = null;
    },
    clearRepaymentSchedule: (state) => {
      state.repaymentSchedule = null;
    }
  },
  extraReducers: (builder) => {
    builder
      .addCase(fetchLoans.pending, (state) => {
        state.loading = true;
        state.error = null;
      })
      .addCase(fetchLoans.fulfilled, (state, action) => {
        state.loading = false;
        state.loans = action.payload;
      })
      .addCase(fetchLoans.rejected, (state, action) => {
        state.loading = false;
        state.error = action.payload;
      })
      .addCase(applyForLoan.pending, (state) => {
        state.applyLoading = true;
        state.error = null;
      })
      .addCase(applyForLoan.fulfilled, (state, action) => {
        state.applyLoading = false;
        state.loans.push(action.payload);
      })
      .addCase(applyForLoan.rejected, (state, action) => {
        state.applyLoading = false;
        state.error = action.payload;
      })
      .addCase(fetchRepaymentSchedule.pending, (state) => {
        state.loading = true;
        state.error = null;
      })
      .addCase(fetchRepaymentSchedule.fulfilled, (state, action) => {
        state.loading = false;
        state.repaymentSchedule = action.payload;
      })
      .addCase(fetchRepaymentSchedule.rejected, (state, action) => {
        state.loading = false;
        state.error = action.payload;
      });
  }
});

export const { clearError, clearRepaymentSchedule } = loanSlice.actions;
export default loanSlice.reducer;
