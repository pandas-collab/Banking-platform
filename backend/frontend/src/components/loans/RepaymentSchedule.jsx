import React from 'react';
import {
  Paper,
  Table,
  TableBody,
  TableCell,
  TableContainer,
  TableHead,
  TableRow,
  Typography,
  Chip,
  Box
} from '@mui/material';
import { formatCurrency, formatDate } from '../../utils/formatters';

const RepaymentSchedule = ({ loan, schedule = [] }) => {
  if (!loan) {
    return (
      <Paper sx={{ p: 3 }}>
        <Typography variant="h6">No loan data available</Typography>
      </Paper>
    );
  }

  const getStatusColor = (status) => {
    switch (status?.toLowerCase()) {
      case 'paid':
        return 'success';
      case 'overdue':
        return 'error';
      case 'upcoming':
        return 'info';
      default:
        return 'default';
    }
  };

  return (
    <Paper sx={{ p: 3 }}>
      <Typography variant="h5" gutterBottom>
        Repayment Schedule
      </Typography>

      <Box sx={{ mb: 3 }}>
        <Typography variant="subtitle1" gutterBottom>
          Loan Details
        </Typography>
        <Typography variant="body2" color="text.secondary">
          Loan Amount: {formatCurrency(loan.principal || 0)}
        </Typography>
        <Typography variant="body2" color="text.secondary">
          Interest Rate: {loan.interestRate || 0}%
        </Typography>
        <Typography variant="body2" color="text.secondary">
          Term: {loan.termMonths || 0} months
        </Typography>
      </Box>

      <TableContainer>
        <Table>
          <TableHead>
            <TableRow>
              <TableCell>Payment #</TableCell>
              <TableCell>Due Date</TableCell>
              <TableCell align="right">Principal</TableCell>
              <TableCell align="right">Interest</TableCell>
              <TableCell align="right">Total Payment</TableCell>
              <TableCell align="right">Balance</TableCell>
              <TableCell>Status</TableCell>
            </TableRow>
          </TableHead>
          <TableBody>
            {schedule.length > 0 ? (
              schedule.map((payment, index) => (
                <TableRow key={payment.id || index}>
                  <TableCell>{payment.paymentNumber || index + 1}</TableCell>
                  <TableCell>{formatDate(payment.dueDate)}</TableCell>
                  <TableCell align="right">
                    {formatCurrency(payment.principalAmount || 0)}
                  </TableCell>
                  <TableCell align="right">
                    {formatCurrency(payment.interestAmount || 0)}
                  </TableCell>
                  <TableCell align="right">
                    {formatCurrency((payment.principalAmount || 0) + (payment.interestAmount || 0))}
                  </TableCell>
                  <TableCell align="right">
                    {formatCurrency(payment.remainingBalance || 0)}
                  </TableCell>
                  <TableCell>
                    <Chip
                      label={payment.status || 'Pending'}
                      color={getStatusColor(payment.status)}
                      size="small"
                    />
                  </TableCell>
                </TableRow>
              ))
            ) : (
              <TableRow>
                <TableCell colSpan={7} align="center">
                  <Typography variant="body2" color="text.secondary">
                    No repayment schedule available
                  </Typography>
                </TableCell>
              </TableRow>
            )}
          </TableBody>
        </Table>
      </TableContainer>
    </Paper>
  );
};

export default RepaymentSchedule;
