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
import { fetchMiniStatement } from '../../store/slices/transactionSlice';
import { formatCurrency, formatDate } from '../../utils/formatters';

const MiniStatement = ({ accountId, limit = 10 }) => {
  const dispatch = useDispatch();
  const { miniStatement, loading } = useSelector(state => state.transactions || {});

  useEffect(() => {
    if (accountId) {
      dispatch(fetchMiniStatement({ accountId, limit }));
    }
  }, [dispatch, accountId, limit]);

  const getTransactionColor = (type) => {
    switch (type?.toLowerCase()) {
      case 'credit':
      case 'deposit': return 'success';
      case 'debit':
      case 'withdrawal': return 'error';
      case 'transfer': return 'primary';
      default: return 'default';
    }
  };

  const getAmountDisplay = (transaction) => {
    const amount = transaction.amount || 0;
    const type = transaction.transaction_type?.toLowerCase();

    if (type === 'credit' || type === 'deposit') {
      return `+${formatCurrency(amount)}`;
    } else if (type === 'debit' || type === 'withdrawal') {
      return `-${formatCurrency(amount)}`;
    }

    return formatCurrency(amount);
  };

  if (loading) {
    return (
      <Box display="flex" justifyContent="center" alignItems="center" minHeight="200px">
        <CircularProgress />
      </Box>
    );
  }

  if (!miniStatement || miniStatement.length === 0) {
    return (
      <Paper sx={{ p: 3 }}>
        <Typography variant="h6" gutterBottom>
          Mini Statement
        </Typography>
        <Typography color="text.secondary">
          No transactions found for this account.
        </Typography>
      </Paper>
    );
  }

  return (
    <Paper>
      <Box sx={{ p: 2 }}>
        <Typography variant="h6" gutterBottom>
          Mini Statement (Last {limit} transactions)
        </Typography>

        <TableContainer>
          <Table size="small">
            <TableHead>
              <TableRow>
                <TableCell>Date</TableCell>
                <TableCell>Description</TableCell>
                <TableCell>Type</TableCell>
                <TableCell align="right">Amount</TableCell>
                <TableCell align="right">Balance</TableCell>
                <TableCell>Status</TableCell>
              </TableRow>
            </TableHead>
            <TableBody>
              {miniStatement.map((transaction) => (
                <TableRow key={transaction.id}>
                  <TableCell>
                    {formatDate(transaction.transaction_date)}
                  </TableCell>
                  <TableCell>
                    <Typography variant="body2">
                      {transaction.description || 'No description'}
                    </Typography>
                    {transaction.reference_number && (
                      <Typography variant="caption" color="text.secondary">
                        Ref: {transaction.reference_number}
                      </Typography>
                    )}
                  </TableCell>
                  <TableCell>
                    <Chip
                      label={transaction.transaction_type}
                      color={getTransactionColor(transaction.transaction_type)}
                      size="small"
                    />
                  </TableCell>
                  <TableCell align="right">
                    <Typography
                      variant="body2"
                      color={getTransactionColor(transaction.transaction_type) + '.main'}
                    >
                      {getAmountDisplay(transaction)}
                    </Typography>
                  </TableCell>
                  <TableCell align="right">
                    {formatCurrency(transaction.running_balance)}
                  </TableCell>
                  <TableCell>
                    <Chip
                      label={transaction.status || 'Completed'}
                      color={transaction.status === 'completed' ? 'success' : 'default'}
                      size="small"
                    />
                  </TableCell>
                </TableRow>
              ))}
            </TableBody>
          </Table>
        </TableContainer>
      </Box>
    </Paper>
  );
};

export default MiniStatement;
