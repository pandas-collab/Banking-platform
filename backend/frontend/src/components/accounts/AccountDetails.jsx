import React, { useEffect } from 'react';
import {
  Paper,
  Typography,
  Box,
  Grid,
  Card,
  CardContent,
  Divider,
  Chip
} from '@mui/material';
import { useParams } from 'react-router-dom';
import { useDispatch, useSelector } from 'react-redux';
import { fetchAccountById } from '../../store/slices/accountSlice';
import { formatCurrency, formatDate } from '../../utils/formatters';
import BalanceCard from './BalanceCard';
import MiniStatement from '../transactions/MiniStatement';

const AccountDetails = () => {
  const { accountId } = useParams();
  const dispatch = useDispatch();
  const { currentAccount, loading, error } = useSelector(state => state.accounts);

  useEffect(() => {
    if (accountId) {
      dispatch(fetchAccountById(accountId));
    }
  }, [dispatch, accountId]);

  if (loading) {
    return (
      <Box sx={{ p: 3 }}>
        <Typography>Loading account details...</Typography>
      </Box>
    );
  }

  if (error) {
    return (
      <Box sx={{ p: 3 }}>
        <Typography color="error">Error: {error}</Typography>
      </Box>
    );
  }

  if (!currentAccount) {
    return (
      <Box sx={{ p: 3 }}>
        <Typography>Account not found</Typography>
      </Box>
    );
  }

  const getAccountTypeColor = (type) => {
    switch (type?.toLowerCase()) {
      case 'savings':
        return 'success';
      case 'checking':
        return 'primary';
      case 'business':
        return 'secondary';
      default:
        return 'default';
    }
  };

  const getStatusColor = (status) => {
    switch (status?.toLowerCase()) {
      case 'active':
        return 'success';
      case 'inactive':
        return 'default';
      case 'suspended':
        return 'error';
      default:
        return 'default';
    }
  };

  return (
    <Box sx={{ p: 3 }}>
      <Typography variant="h4" gutterBottom>
        Account Details
      </Typography>

      <Grid container spacing={3}>
        <Grid item xs={12} md={6}>
          <BalanceCard account={currentAccount} />
        </Grid>

        <Grid item xs={12} md={6}>
          <Card>
            <CardContent>
              <Typography variant="h6" gutterBottom>
                Account Information
              </Typography>
              <Box sx={{ mb: 2 }}>
                <Typography variant="body2" color="text.secondary">
                  Account Number
                </Typography>
                <Typography variant="body1" sx={{ fontFamily: 'monospace' }}>
                  {currentAccount.accountNumber || 'N/A'}
                </Typography>
              </Box>

              <Box sx={{ mb: 2 }}>
                <Typography variant="body2" color="text.secondary">
                  Account Type
                </Typography>
                <Chip
                  label={currentAccount.accountType || 'N/A'}
                  color={getAccountTypeColor(currentAccount.accountType)}
                  size="small"
                  sx={{ mt: 0.5 }}
                />
              </Box>

              <Box sx={{ mb: 2 }}>
                <Typography variant="body2" color="text.secondary">
                  Status
                </Typography>
                <Chip
                  label={currentAccount.status || 'N/A'}
                  color={getStatusColor(currentAccount.status)}
                  size="small"
                  sx={{ mt: 0.5 }}
                />
              </Box>

              <Box sx={{ mb: 2 }}>
                <Typography variant="body2" color="text.secondary">
                  Currency
                </Typography>
                <Typography variant="body1">
                  {currentAccount.currency || 'USD'}
                </Typography>
              </Box>

              <Divider sx={{ my: 2 }} />

              <Box sx={{ mb: 1 }}>
                <Typography variant="body2" color="text.secondary">
                  Opened Date
                </Typography>
                <Typography variant="body1">
                  {formatDate(currentAccount.createdAt)}
                </Typography>
              </Box>

              <Box>
                <Typography variant="body2" color="text.secondary">
                  Last Updated
                </Typography>
                <Typography variant="body1">
                  {formatDate(currentAccount.updatedAt)}
                </Typography>
              </Box>
            </CardContent>
          </Card>
        </Grid>

        <Grid item xs={12}>
          <MiniStatement accountId={accountId} />
        </Grid>
      </Grid>
    </Box>
  );
};

export default AccountDetails;
