import { createSlice, createAsyncThunk } from '@reduxjs/toolkit';
import loanService from '../../services/loanService';

export const fetchLoans = createAsyncThunk(
  'loans/fetchLoans',
  async (_, { rejectWithValue }) => {
    try {
      return await loanService.getLoans();
    } catch (error) {
      return rejectWithValue(error.message);
    }
  }
);

export const applyForLoan = createAsyncThunk(
  'loans/applyForLoan',
  async (loanData, { rejectWithValue }) => {
    try {
      return await loanService.applyForLoan(loanData);
    } catch (error) {
      return rejectWithValue(error.message);
    }
  }
);

export const fetchRepaymentSchedule = createAsyncThunk(
  'loans/fetchRepaymentSchedule',
  async (loanId, { rejectWithValue }) => {
    try {
      return await loanService.getRepaymentSchedule(loanId);
    } catch (error) {
      return rejectWithValue(error.message);
    }
  }
);

const initialState = {
  loans: [],
  currentLoan: null,
  repaymentSchedule: [],
  loading: false,
  error: null
};

const loanSlice = createSlice({
  name: 'loans',
  initialState,
  reducers: {
    clearError: (state) => {
      state.error = null;
    },
    setCurrentLoan: (state, action) => {
      state.currentLoan = action.payload;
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
      .addCase(applyForLoan.fulfilled, (state, action) => {
        state.loans.push(action.payload);
      })
      .addCase(fetchRepaymentSchedule.fulfilled, (state, action) => {
        state.repaymentSchedule = action.payload;
      });
  }
});

export const { clearError, setCurrentLoan } = loanSlice.actions;
export default loanSlice.reducer;
