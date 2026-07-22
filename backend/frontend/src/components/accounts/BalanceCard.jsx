import React from 'react';
import { useSelector } from 'react-redux';
import { Card, CardContent, Typography, Box } from '@mui/material';

const BalanceCard = ({ accountId }) => {
  const account = useSelector(state =>
    state.accounts.accounts.find(acc => acc.id === accountId)
  );
  const { loading } = useSelector(state => state.accounts);

  if (loading) {
    return (
      <Card>
        <CardContent>
          <Typography>Loading balance...</Typography>
        </CardContent>
      </Card>
    );
  }

  if (!account) {
    return (
      <Card>
        <CardContent>
          <Typography color="error">Account not found</Typography>
        </CardContent>
      </Card>
    );
  }

  const formatCurrency = (amount) => {
    return new Intl.NumberFormat('en-US', {
      style: 'currency',
      currency: 'USD'
    }).format(amount);
  };

  return (
    <Card sx={{ minWidth: 275, mb: 2 }}>
      <CardContent>
        <Typography color="textSecondary" gutterBottom>
          Account Balance
        </Typography>
        <Typography variant="h4" component="div">
          {formatCurrency(account.balance || 0)}
        </Typography>
        <Typography color="textSecondary">
          Account: {account.account_number}
        </Typography>
        <Box sx={{ mt: 2 }}>
          <Typography variant="body2">
            Available Balance: {formatCurrency(account.available_balance || account.balance || 0)}
          </Typography>
          <Typography variant="body2" color="textSecondary">
            Account Type: {account.account_type}
          </Typography>
        </Box>
      </CardContent>
    </Card>
  );
};

export default BalanceCard;
