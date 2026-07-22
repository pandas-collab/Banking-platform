import React from 'react';
import {
  Card,
  CardContent,
  Typography,
  List,
  ListItem,
  ListItemText,
  ListItemButton,
  Chip,
  Box,
  Divider,
  CircularProgress
} from '@mui/material';

const AccountList = ({ accounts, onAccountSelect, selectedAccountId, loading }) => {
  const formatCurrency = (amount) => {
    return new Intl.NumberFormat('en-US', {
      style: 'currency',
      currency: 'USD',
    }).format(amount || 0);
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

  return (
    <Card>
      <CardContent>
        <Typography variant="h5" component="h2" gutterBottom>
          Your Accounts
        </Typography>

        {(!accounts || accounts.length === 0) ? (
          <Typography variant="body2" color="text.secondary">
            No accounts found
          </Typography>
        ) : (
          <List>
            {accounts.map((account, index) => (
              <React.Fragment key={account.id}>
                <ListItem disablePadding>
                  <ListItemButton
                    onClick={() => onAccountSelect(account)}
                    selected={selectedAccountId === account.id}
                  >
                    <ListItemText
                      primary={
                        <Box display="flex" justifyContent="space-between" alignItems="center">
                          <Typography variant="body1" fontWeight="bold">
                            {account.name || 'Unnamed Account'}
                          </Typography>
                          <Typography variant="h6" color="primary">
                            {formatCurrency(account.balance)}
                          </Typography>
                        </Box>
                      }
                      secondary={
                        <Box display="flex" justifyContent="space-between" alignItems="center" mt={1}>
                          <Box>
                            <Typography variant="body2" color="text.secondary">
                              {account.accountType}  {account.accountNumber}
                            </Typography>
                          </Box>
                          {getStatusChip(account.status)}
                        </Box>
                      }
                    />
                  </ListItemButton>
                </ListItem>
                {index < accounts.length - 1 && <Divider />}
              </React.Fragment>
            ))}
          </List>
        )}
      </CardContent>
    </Card>
  );
};

export default AccountList;
