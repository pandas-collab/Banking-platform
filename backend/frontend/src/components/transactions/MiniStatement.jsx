import React, { useState, useEffect } from 'react';
import {
  Paper,
  Typography,
  List,
  ListItem,
  ListItemText,
  Divider,
  Box,
  Chip,
  IconButton
} from '@mui/material';
import { Refresh } from '@mui/icons-material';
import { formatCurrency, formatDate } from '../../utils/formatters';

const MiniStatement = ({ accountId }) => {
  const [transactions, setTransactions] = useState([]);
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    if (accountId) {
      fetchTransactions();
    }
  }, [accountId]);

  const fetchTransactions = async () => {
    setLoading(true);
    try {
      // Mock transaction data
      const mockTransactions = [
        {
          id: 1,
          type: 'debit',
          amount: 50.00,
          description: 'ATM Withdrawal',
          date: new Date().toISOString(),
          balance: 1450.00
        },
        {
          id: 2,
          type: 'credit',
          amount: 2500.00,
          description: 'Salary Deposit',
          date: new Date(Date.now() - 86400000).toISOString(),
          balance: 1500.00
        },
        {
          id: 3,
          type: 'debit',
          amount: 25.99,
          description: 'Online Purchase',
          date: new Date(Date.now() - 172800000).toISOString(),
          balance: -1000.00
        },
        {
          id: 4,
          type: 'debit',
          amount: 100.00,
          description: 'Transfer to Savings',
          date: new Date(Date.now() - 259200000).toISOString(),
          balance: -974.01
        },
        {
          id: 5,
          type: 'credit',
          amount: 15.50,
          description: 'Cashback Reward',
          date: new Date(Date.now() - 345600000).toISOString(),
          balance: -874.01
        }
      ];
      setTransactions(mockTransactions);
    } catch (error) {
      console.error('Failed to fetch transactions:', error);
    } finally {
      setLoading(false);
    }
  };

  const getTransactionColor = (type) => {
    return type === 'credit' ? 'success' : 'error';
  };

  const getTransactionSign = (type) => {
    return type === 'credit' ? '+' : '-';
  };

  return (
    <Paper sx={{ p: 2, height: 400, overflow: 'auto' }}>
      <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', mb: 2 }}>
        <Typography variant="h6">Mini Statement</Typography>
        <IconButton onClick={fetchTransactions} disabled={loading}>
          <Refresh />
        </IconButton>
      </Box>

      {!accountId ? (
        <Typography variant="body2" color="text.secondary" sx={{ textAlign: 'center', mt: 4 }}>
          Select an account to view transactions
        </Typography>
      ) : transactions.length === 0 ? (
        <Typography variant="body2" color="text.secondary" sx={{ textAlign: 'center', mt: 4 }}>
          No recent transactions
        </Typography>
      ) : (
        <List dense>
          {transactions.map((transaction, index) => (
            <React.Fragment key={transaction.id}>
              <ListItem sx={{ px: 0 }}>
                <ListItemText
                  primary={
                    <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                      <Typography variant="body2" sx={{ fontWeight: 'medium' }}>
                        {transaction.description}
                      </Typography>
                      <Chip
                        label={`${getTransactionSign(transaction.type)}${formatCurrency(transaction.amount)}`}
                        color={getTransactionColor(transaction.type)}
                        size="small"
                        sx={{ minWidth: 80 }}
                      />
                    </Box>
                  }
                  secondary={
                    <Box sx={{ display: 'flex', justifyContent: 'space-between', mt: 0.5 }}>
                      <Typography variant="caption" color="text.secondary">
                        {formatDate(transaction.date)}
                      </Typography>
                      <Typography variant="caption" color="text.secondary">
                        Balance: {formatCurrency(transaction.balance)}
                      </Typography>
                    </Box>
                  }
                />
              </ListItem>
              {index < transactions.length - 1 && <Divider />}
            </React.Fragment>
          ))}
        </List>
      )}
    </Paper>
  );
};

export default MiniStatement;
