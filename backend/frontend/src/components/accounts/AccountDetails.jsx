import React, { useEffect } from 'react';
import { Card, CardContent, Typography, Box, Divider, Chip, CircularProgress } from '@mui/material';

const AccountDetails = ({ account, loading }) => {
  const formatCurrency = (amount) => {
    return new Intl.NumberFormat('en-US', {
      style: 'currency',
      currency: 'USD',
    }).format(amount || 0);
  };

  const formatDate = (dateString) => {
    return new Date(dateString).toLocaleDateString('en-US', {
      year: 'numeric',
      month: 'long',
      day: 'numeric',
    });
  };

  const getStatusChip = (status) => {
    const statusConfig = {
      active: { label: 'Active', color: 'success' },
      inactive: { label: 'Inactive', color: 'default' },
      suspended: { label: 'Suspended', color: 'error' },
      closed: { label: 'Closed', color: 'error' }
    };

    const config = statusConfig[status] || statusConfig.active;
    return <Chip label={config.label} color={config.color} size="small" />;
  };

  if (loading) {
    return (
      <Card>
        <CardContent>
          <Box display="flex" justifyContent="center" alignItems="center" minHeight={200}>
            <CircularProgress />
          </Box>
        </CardContent>
      </Card>
    );
  }

  if (!account) {
    return (
      <Card>
        <CardContent>
          <Typography variant="body1" color="text.secondary">
            No account selected
          </Typography>
        </CardContent>
      </Card>
    );
  }

  return (
    <Card>
      <CardContent>
        <Typography variant="h5" component="h2" gutterBottom>
          Account Details
        </Typography>

        <Box mb={2}>
          <Typography variant="h6" color="primary">
            {account.name || 'Unnamed Account'}
          </Typography>
          {getStatusChip(account.status)}
        </Box>

        <Divider sx={{ my: 2 }} />

        <Box display="grid" gridTemplateColumns={{ xs: '1fr', md: '1fr 1fr' }} gap={2}>
          <Box>
            <Typography variant="body2" color="text.secondary">
              Account Number
            </Typography>
            <Typography variant="body1" fontWeight="bold">
              {account.accountNumber}
            </Typography>
          </Box>

          <Box>
            <Typography variant="body2" color="text.secondary">
              Account Type
            </Typography>
            <Typography variant="body1" fontWeight="bold">
              {account.accountType}
            </Typography>
          </Box>

          <Box>
            <Typography variant="body2" color="text.secondary">
              Current Balance
            </Typography>
            <Typography variant="h6" color="primary" fontWeight="bold">
              {formatCurrency(account.balance)}
            </Typography>
          </Box>

          <Box>
            <Typography variant="body2" color="text.secondary">
              Available Balance
            </Typography>
            <Typography variant="h6" color="success.main" fontWeight="bold">
              {formatCurrency(account.availableBalance || account.balance)}
            </Typography>
          </Box>

          <Box>
            <Typography variant="body2" color="text.secondary">
              Created Date
            </Typography>
            <Typography variant="body1">
              {formatDate(account.createdAt)}
            </Typography>
          </Box>

          <Box>
            <Typography variant="body2" color="text.secondary">
              Last Updated
            </Typography>
            <Typography variant="body1">
              {formatDate(account.updatedAt)}
            </Typography>
          </Box>

          {account.interestRate && (
            <Box>
              <Typography variant="body2" color="text.secondary">
                Interest Rate
              </Typography>
              <Typography variant="body1" fontWeight="bold">
                {account.interestRate}%
              </Typography>
            </Box>
          )}

          {account.overdraftLimit && (
            <Box>
              <Typography variant="body2" color="text.secondary">
                Overdraft Limit
              </Typography>
              <Typography variant="body1" fontWeight="bold">
                {formatCurrency(account.overdraftLimit)}
              </Typography>
            </Box>
          )}
        </Box>
      </CardContent>
    </Card>
  );
};

export default AccountDetails;
