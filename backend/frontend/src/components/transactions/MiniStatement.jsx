import React, { useState, useEffect } from 'react';
import { useSelector, useDispatch } from 'react-redux';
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
  FormControl,
  Select,
  MenuItem,
  InputLabel,
  Alert
} from '@mui/material';
import { fetchTransactions } from '../../store/slices/transactionSlice';

const MiniStatement = ({ accountId, limit = 10 }) => {
  const dispatch = useDispatch();
  const { transactions, loading, error } = useSelector(state => state.transactions);
  const [selectedPeriod, setSelectedPeriod] = useState('7');

  useEffect(() => {
    if (accountId) {
      dispatch(fetchTransactions({ accountId, limit, period: selectedPeriod }));
    }
  }, [dispatch, accountId, limit, selectedPeriod]);

  const formatCurrency = (amount) => {
    return new Intl.NumberFormat('en-US', {
      style: 'currency',
      currency: 'USD'
    }).format(Math.abs(amount));
  };

  const getTransactionTypeChip = (type) => {
    const typeConfig = {
      credit: { label: 'Credit', color: 'success' },
      debit: { label: 'Debit', color: 'error' },
      transfer: { label: 'Transfer', color: 'info' },
      fee: { label: 'Fee', color: 'warning' }
    };

    const config = typeConfig[type] || { label: type, color: 'default' };
    return <Chip label={config.label} color={config.color} size="small" />;
  };

  const getAmountDisplay = (transaction) => {
    const isCredit = transaction.type === 'credit' || transaction.amount > 0;
    return (
      <Box sx={{
        color: isCredit ? 'success.main' : 'error.main',
        fontWeight: 'medium'
      }}>
        {isCredit ? '+' : '-'}{formatCurrency(transaction.amount)}
      </Box>
    );
  };

  if (loading) {
    return (
      <Box sx={{ p: 2 }}>
        <Typography>Loading transactions...</Typography>
      </Box>
    );
  }

  if (error) {
    return (
      <Alert severity="error" sx={{ m: 2 }}>
        {error}
      </Alert>
    );
  }

  return (
    <Box>
      <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', mb: 2 }}>
        <Typography variant="h6">
          Mini Statement
        </Typography>
        <FormControl size="small" sx={{ minWidth: 120 }}>
          <InputLabel>Period</InputLabel>
          <Select
            value={selectedPeriod}
            onChange={(e) => setSelectedPeriod(e.target.value)}
            label="Period"
          >
            <MenuItem value="7">Last 7 days</MenuItem>
            <MenuItem value="30">Last 30 days</MenuItem>
            <MenuItem value="90">Last 3 months</MenuItem>
          </Select>
        </FormControl>
      </Box>

      <Paper>
        <TableContainer>
          <Table>
            <TableHead>
              <TableRow>
                <TableCell>Date</TableCell>
                <TableCell>Description</TableCell>
                <TableCell>Type</TableCell>
                <TableCell align="right">Amount</TableCell>
                <TableCell align="right">Balance</TableCell>
              </TableRow>
            </TableHead>
            <TableBody>
              {transactions.length === 0 ? (
                <TableRow>
                  <TableCell colSpan={5} align="center">
                    <Typography color="textSecondary">
                      No transactions found for the selected period
                    </Typography>
                  </TableCell>
                </TableRow>
              ) : (
                transactions.slice(0, limit).map((transaction) => (
                  <TableRow key={transaction.id}>
                    <TableCell>
                      {new Date(transaction.created_at).toLocaleDateString()}
                    </TableCell>
                    <TableCell>
                      <Typography variant="body2">
                        {transaction.description}
                      </Typography>
                      {transaction.reference && (
                        <Typography variant="caption" color="textSecondary">
                          Ref: {transaction.reference}
                        </Typography>
                      )}
                    </TableCell>
                    <TableCell>
                      {getTransactionTypeChip(transaction.type)}
                    </TableCell>
                    <TableCell align="right">
                      {getAmountDisplay(transaction)}
                    </TableCell>
                    <TableCell align="right">
                      {formatCurrency(transaction.running_balance || 0)}
                    </TableCell>
                  </TableRow>
                ))
              )}
            </TableBody>
          </Table>
        </TableContainer>
      </Paper>

      {transactions.length > limit && (
        <Box sx={{ p: 2, textAlign: 'center' }}>
          <Typography variant="body2" color="textSecondary">
            Showing {limit} of {transactions.length} transactions
          </Typography>
        </Box>
      )}
    </Box>
  );
};

export default MiniStatement;
