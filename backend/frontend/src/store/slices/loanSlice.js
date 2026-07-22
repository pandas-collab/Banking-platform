import { createSlice, createAsyncThunk } from '@reduxjs/toolkit';

const API_BASE_URL = process.env.REACT_APP_API_URL || 'http://localhost:8000/api/v1';

export const fetchLoansByCustomer = createAsyncThunk(
  'loans/fetchByCustomer',
  async (customerId, { rejectWithValue }) => {
    try {
      const response = await fetch(`${API_BASE_URL}/loans/customer/${customerId}`, {
        headers: {
          'Authorization': `Bearer ${localStorage.getItem('token')}`,
          'Content-Type': 'application/json'
        }
      });

      if (!response.ok) {
        throw new Error('Failed to fetch loans');
      }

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
      const response = await fetch(`${API_BASE_URL}/loans/${loanId}/repayments`, {
        headers: {
          'Authorization': `Bearer ${localStorage.getItem('token')}`,
          'Content-Type': 'application/json'
        }
      });

      if (!response.ok) {
        throw new Error('Failed to fetch repayment schedule');
      }

      return await response.json();
    } catch (error) {
      return rejectWithValue(error.message);
    }
  }
);

export const applyForLoan = createAsyncThunk(
  'loans/apply',
  async (loanData, { rejectWithValue }) => {
    try {
      const response = await fetch(`${API_BASE_URL}/loans`, {
        method: 'POST',
        headers: {
          'Authorization': `Bearer ${localStorage.getItem('token')}`,
          'Content-Type': 'application/json'
        },
        body: JSON.stringify(loanData)
      });

      if (!response.ok) {
        const errorData = await response.json();
        throw new Error(errorData.detail || 'Failed to apply for loan');
      }

      return await response.json();
    } catch (error) {
      return rejectWithValue(error.message);
    }
  }
);

export const makeRepayment = createAsyncThunk(
  'loans/makeRepayment',
  async ({ loanId, amount }, { rejectWithValue }) => {
    try {
      const response = await fetch(`${API_BASE_URL}/loans/${loanId}/repay`, {
        method: 'POST',
        headers: {
          'Authorization': `Bearer ${localStorage.getItem('token')}`,
          'Content-Type': 'application/json'
        },
        body: JSON.stringify({ amount })
      });

      if (!response.ok) {
        const errorData = await response.json();
        throw new Error(errorData.detail || 'Failed to make repayment');
      }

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
    repaymentSchedule: [],
    loading: false,
    repaymentLoading: false,
    error: null
  },
  reducers: {
    clearError: (state) => {
      state.error = null;
    }
  },
  extraReducers: (builder) => {
    builder
      .addCase(fetchLoansByCustomer.pending, (state) => {
        state.loading = true;
        state.error = null;
      })
      .addCase(fetchLoansByCustomer.fulfilled, (state, action) => {
        state.loading = false;
        state.loans = action.payload;
      })
      .addCase(fetchLoansByCustomer.rejected, (state, action) => {
        state.loading = false;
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
      })
      .addCase(applyForLoan.pending, (state) => {
        state.loading = true;
        state.error = null;
      })
      .addCase(applyForLoan.fulfilled, (state, action) => {
        state.loading = false;
        state.loans.push(action.payload);
      })
      .addCase(applyForLoan.rejected, (state, action) => {
        state.loading = false;
        state.error = action.payload;
      })
      .addCase(makeRepayment.pending, (state) => {
        state.repaymentLoading = true;
        state.error = null;
      })
      .addCase(makeRepayment.fulfilled, (state, action) => {
        state.repaymentLoading = false;
        const index = state.loans.findIndex(loan => loan.id === action.payload.id);
        if (index !== -1) {
          state.loans[index] = action.payload;
        }
      })
      .addCase(makeRepayment.rejected, (state, action) => {
        state.repaymentLoading = false;
        state.error = action.payload;
      });
  }
});

export const { clearError } = loanSlice.actions;
export default loanSlice.reducer;
