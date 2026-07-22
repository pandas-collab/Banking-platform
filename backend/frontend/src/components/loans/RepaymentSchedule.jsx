import React, { useState, useEffect } from 'react';
import { useSelector } from 'react-redux';
import {
  Box,
  Paper,
  Table,
  TableBody,
  TableCell,
  TableContainer,
  TableHead,
  TableRow,
  Typography,
  Chip,
  Button,
  Alert
} from '@mui/material';

const RepaymentSchedule = ({ loanId }) => {
  const loan = useSelector(state =>
    state.loans.loans.find(l => l.id === loanId)
  );
  const [schedule, setSchedule] = useState([]);
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    if (loan) {
      generateSchedule(loan);
    }
  }, [loan]);

  const generateSchedule = (loanData) => {
    setLoading(true);
    try {
      const { principal, interest_rate, term_months } = loanData;
      const monthlyRate = interest_rate / 100 / 12;
      const monthlyPayment = principal * (monthlyRate * Math.pow(1 + monthlyRate, term_months)) /
                            (Math.pow(1 + monthlyRate, term_months) - 1);

      let remainingBalance = principal;
      const scheduleData = [];

      for (let month = 1; month <= term_months; month++) {
        const interestPayment = remainingBalance * monthlyRate;
        const principalPayment = monthlyPayment - interestPayment;
        remainingBalance = Math.max(0, remainingBalance - principalPayment);

        const dueDate = new Date();
        dueDate.setMonth(dueDate.getMonth() + month);

        scheduleData.push({
          installment: month,
          due_date: dueDate.toISOString().split('T')[0],
          principal_amount: principalPayment,
          interest_amount: interestPayment,
          total_amount: monthlyPayment,
          remaining_balance: remainingBalance,
          status: month <= 3 ? 'paid' : 'pending' // Mock some payments as paid
        });
      }

      setSchedule(scheduleData);
    } catch (error) {
      console.error('Error generating schedule:', error);
    } finally {
      setLoading(false);
    }
  };

  const formatCurrency = (amount) => {
    return new Intl.NumberFormat('en-US', {
      style: 'currency',
      currency: 'USD'
    }).format(amount);
  };

  const getStatusChip = (status, dueDate) => {
    const today = new Date();
    const due = new Date(dueDate);

    if (status === 'paid') {
      return <Chip label="Paid" color="success" size="small" />;
    }
    if (due < today) {
      return <Chip label="Overdue" color="error" size="small" />;
    }
    if (due.getTime() - today.getTime() <= 7 * 24 * 60 * 60 * 1000) {
      return <Chip label="Due Soon" color="warning" size="small" />;
    }
    return <Chip label="Pending" color="default" size="small" />;
  };

  const handleMakePayment = (installment) => {
    // This would typically open a payment dialog or redirect to payment page
    console.log('Make payment for installment:', installment);
  };

  if (!loan) {
    return (
      <Alert severity="info">
        No loan selected. Please select a loan to view the repayment schedule.
      </Alert>
    );
  }

  if (loading) {
    return (
      <Box sx={{ p: 2 }}>
        <Typography>Loading repayment schedule...</Typography>
      </Box>
    );
  }

  return (
    <Box sx={{ p: 2 }}>
      <Typography variant="h5" gutterBottom>
        Repayment Schedule
      </Typography>

      <Box sx={{ mb: 3 }}>
        <Typography variant="body1">
          <strong>Loan Amount:</strong> {formatCurrency(loan.principal)}
        </Typography>
        <Typography variant="body1">
          <strong>Interest Rate:</strong> {loan.interest_rate}% per annum
        </Typography>
        <Typography variant="body1">
          <strong>Loan Term:</strong> {loan.term_months} months
        </Typography>
      </Box>

      <Paper>
        <TableContainer>
          <Table>
            <TableHead>
              <TableRow>
                <TableCell>Installment</TableCell>
                <TableCell>Due Date</TableCell>
                <TableCell align="right">Principal</TableCell>
                <TableCell align="right">Interest</TableCell>
                <TableCell align="right">Total Amount</TableCell>
                <TableCell align="right">Remaining Balance</TableCell>
                <TableCell>Status</TableCell>
                <TableCell>Action</TableCell>
              </TableRow>
            </TableHead>
            <TableBody>
              {schedule.map((payment) => (
                <TableRow key={payment.installment}>
                  <TableCell>{payment.installment}</TableCell>
                  <TableCell>{payment.due_date}</TableCell>
                  <TableCell align="right">
                    {formatCurrency(payment.principal_amount)}
                  </TableCell>
                  <TableCell align="right">
                    {formatCurrency(payment.interest_amount)}
                  </TableCell>
                  <TableCell align="right">
                    {formatCurrency(payment.total_amount)}
                  </TableCell>
                  <TableCell align="right">
                    {formatCurrency(payment.remaining_balance)}
                  </TableCell>
                  <TableCell>
                    {getStatusChip(payment.status, payment.due_date)}
                  </TableCell>
                  <TableCell>
                    {payment.status !== 'paid' && (
                      <Button
                        size="small"
                        variant="outlined"
                        onClick={() => handleMakePayment(payment.installment)}
                      >
                        Pay Now
                      </Button>
                    )}
                  </TableCell>
                </TableRow>
              ))}
            </TableBody>
          </Table>
        </TableContainer>
      </Paper>
    </Box>
  );
};

export default RepaymentSchedule;
