import React from 'react';
import { Card, CardContent, Typography, Box } from '@mui/material';
import { formatCurrency } from '../../utils/formatters';

const BalanceCard = ({ account }) => {
  if (!account) {
    return (
      <Card>
        <CardContent>
          <Typography variant="h6">No Account Data</Typography>
        </CardContent>
      </Card>
    );
  }

  return (
    <Card sx={{ minWidth: 275, mb: 2 }}>
      <CardContent>
        <Typography variant="h5" component="div" gutterBottom>
          Account Balance
        </Typography>
        <Typography variant="h4" color="primary" sx={{ mb: 1.5 }}>
          {formatCurrency(account.balance || 0)}
        </Typography>
        <Box sx={{ display: 'flex', justifyContent: 'space-between', mt: 2 }}>
          <Typography variant="body2">
            Available: {formatCurrency(account.availableBalance || 0)}
          </Typography>
          <Typography variant="body2">
            Account: {account.accountNumber || 'N/A'}
          </Typography>
        </Box>
        <Typography variant="body2" color="text.secondary" sx={{ mt: 1 }}>
          Last Updated: {new Date().toLocaleDateString()}
        </Typography>
      </CardContent>
    </Card>
  );
};

export default BalanceCard;
