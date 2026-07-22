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
    <Card elevation={3}>
      <CardContent>
        <Typography variant="h6" gutterBottom>
          Account Balance
        </Typography>
        <Box sx={{ mt: 2 }}>
          <Typography variant="body2" color="text.secondary">
            Account Number: {account.account_number}
          </Typography>
          <Typography variant="h4" color="primary" sx={{ mt: 1 }}>
            {formatCurrency(account.balance)}
          </Typography>
          <Typography variant="body2" color="text.secondary" sx={{ mt: 1 }}>
            Available Balance
          </Typography>
        </Box>
      </CardContent>
    </Card>
  );
};

export default BalanceCard;
