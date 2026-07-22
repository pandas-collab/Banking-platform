import React, { useEffect } from 'react';
import { useDispatch, useSelector } from 'react-redux';
import { Paper, Typography, Grid, Box, Divider } from '@mui/material';
import { fetchAccountDetails } from '../../store/slices/accountSlice';
import { formatCurrency, formatDate } from '../../utils/formatters';
import BalanceCard from './BalanceCard';

const AccountDetails = ({ accountId }) => {
  const dispatch = useDispatch();
  const { selectedAccount, loading } = useSelector(state => state.accounts || {});

  useEffect(() => {
    if (accountId) {
      dispatch(fetchAccountDetails(accountId));
    }
  }, [dispatch, accountId]);

  if (loading || !selectedAccount) {
    return <Typography>Loading account details...</Typography>;
  }

  return (
    <Box>
      <Grid container spacing={3}>
        <Grid item xs={12} md={6}>
          <BalanceCard account={selectedAccount} />
        </Grid>
        <Grid item xs={12} md={6}>
          <Paper sx={{ p: 3 }}>
            <Typography variant="h6" gutterBottom>
              Account Information
            </Typography>
            <Divider sx={{ mb: 2 }} />
            <Box sx={{ display: 'flex', flexDirection: 'column', gap: 1 }}>
              <Typography variant="body2">
                <strong>Account Type:</strong> {selectedAccount.account_type}
              </Typography>
              <Typography variant="body2">
                <strong>Status:</strong> {selectedAccount.status}
              </Typography>
              <Typography variant="body2">
                <strong>Created:</strong> {formatDate(selectedAccount.created_at)}
              </Typography>
              <Typography variant="body2">
                <strong>Branch:</strong> {selectedAccount.branch_code}
              </Typography>
            </Box>
          </Paper>
        </Grid>
      </Grid>
    </Box>
  );
};

export default AccountDetails;
