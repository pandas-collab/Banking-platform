import React, { useEffect } from 'react';
import { useDispatch, useSelector } from 'react-redux';
import {
  Paper,
  Table,
  TableBody,
  TableCell,
  TableContainer,
  TableHead,
  TableRow,
  Typography,
  Box,
  Chip,
  CircularProgress
} from '@mui/material';
import { fetchRepaymentSchedule } from '../../store/slices/loanSlice';
import { formatCurrency, formatDate } from '../../utils/formatters';

const RepaymentSchedule = ({ loanId }) => {
  const dispatch = useDispatch();
  const { repaymentSchedule, loading } = useSelector(state => state.loans || {});

  useEffect(() => {
    if (loanId) {
      dispatch(fetchRepaymentSchedule(loanId));
    }
  }, [dispatch, loanId]);

  const getStatusColor = (status) => {
    switch (status?.toLowerCase()) {
      case 'paid': return 'success';
      case 'pending': return 'warning';
      case 'overdue': return 'error';
      default: return 'default';
    }
  };

  const calculateTotals = () => {
    if (!repaymentSchedule || !Array.isArray(repaymentSchedule)) {
      return { totalPrincipal: 0, totalInterest: 0, totalAmount: 0 };
    }

    return repaymentSchedule.reduce(
      (totals, payment) => ({
        totalPrincipal: totals.totalPrincipal + (payment.principal_amount || 0),
        totalInterest: totals.totalInterest + (payment.interest_amount || 0),
        totalAmount: totals.totalAmount + (payment.total_amount || 0)
      }),
      { totalPrincipal: 0, totalInterest: 0, totalAmount: 0 }
    );
  };

  if (loading) {
    return (
      <Box display="flex" justifyContent="center" alignItems="center" minHeight="200px">
        <CircularProgress />
      </Box>
    );
  }

  if (!repaymentSchedule || repaymentSchedule.length === 0) {
    return (
      <Paper sx={{ p: 3 }}>
        <Typography variant="h6" gutterBottom>
          Repayment Schedule
        </Typography>
        <Typography color="text.secondary">
          No repayment schedule available for this loan.
        </Typography>
      </Paper>
    );
  }

  const totals = calculateTotals();

  return (
    <Paper>
      <Box sx={{ p: 2 }}>
        <Typography variant="h6" gutterBottom>
          Repayment Schedule
        </Typography>

        <TableContainer>
          <Table>
            <TableHead>
              <TableRow>
                <TableCell>Installment #</TableCell>
                <TableCell>Due Date</TableCell>
                <TableCell align="right">Principal</TableCell>
                <TableCell align="right">Interest</TableCell>
                <TableCell align="right">Total Amount</TableCell>
                <TableCell>Status</TableCell>
                <TableCell>Paid Date</TableCell>
              </TableRow>
            </TableHead>
            <TableBody>
              {repaymentSchedule.map((payment, index) => (
                <TableRow key={payment.id || index}>
                  <TableCell>{index + 1}</TableCell>
                  <TableCell>{formatDate(payment.due_date)}</TableCell>
                  <TableCell align="right">
                    {formatCurrency(payment.principal_amount)}
                  </TableCell>
                  <TableCell align="right">
                    {formatCurrency(payment.interest_amount)}
                  </TableCell>
                  <TableCell align="right">
                    {formatCurrency(payment.total_amount)}
                  </TableCell>
                  <TableCell>
                    <Chip
                      label={payment.status || 'Pending'}
                      color={getStatusColor(payment.status)}
                      size="small"
                    />
                  </TableCell>
                  <TableCell>
                    {payment.paid_date ? formatDate(payment.paid_date) : '-'}
                  </TableCell>
                </TableRow>
              ))}
              <TableRow sx={{ backgroundColor: 'grey.50' }}>
                <TableCell colSpan={2}>
                  <Typography variant="subtitle2">Total</Typography>
                </TableCell>
                <TableCell align="right">
                  <Typography variant="subtitle2">
                    {formatCurrency(totals.totalPrincipal)}
                  </Typography>
                </TableCell>
                <TableCell align="right">
                  <Typography variant="subtitle2">
                    {formatCurrency(totals.totalInterest)}
                  </Typography>
                </TableCell>
                <TableCell align="right">
                  <Typography variant="subtitle2">
                    {formatCurrency(totals.totalAmount)}
                  </Typography>
                </TableCell>
                <TableCell colSpan={2}></TableCell>
              </TableRow>
            </TableBody>
          </Table>
        </TableContainer>
      </Box>
    </Paper>
  );
};

export default RepaymentSchedule;
