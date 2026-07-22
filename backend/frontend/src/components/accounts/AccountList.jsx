import React, { useEffect, useState } from 'react';
import { useDispatch, useSelector } from 'react-redux';
import {
  Paper,
  Table,
  TableBody,
  TableCell,
  TableContainer,
  TableHead,
  TableRow,
  Button,
  Chip,
  Box,
  Typography
} from '@mui/material';
import { fetchAccountsByCustomer } from '../../store/slices/accountSlice';
import { formatCurrency, formatDate } from '../../utils/formatters';
import CreateAccount from './CreateAccount';

const AccountList = ({ customerId }) => {
  const dispatch = useDispatch();
  const { accounts, loading } = useSelector(state => state.accounts || {});
  const [createDialogOpen, setCreateDialogOpen] = useState(false);

  useEffect(() => {
    if (customerId) {
      dispatch(fetchAccountsByCustomer(customerId));
    }
  }, [dispatch, customerId]);

  const getStatusColor = (status) => {
    switch (status?.toLowerCase()) {
      case 'active': return 'success';
      case 'inactive': return 'default';
      case 'closed': return 'error';
      default: return 'default';
    }
  };

  if (loading) {
    return <Typography>Loading accounts...</Typography>;
  }

  return (
    <Box>
      <Box sx={{ display: 'flex', justifyContent: 'space-between', mb: 2 }}>
        <Typography variant="h6">Accounts</Typography>
        <Button
          variant="contained"
          onClick={() => setCreateDialogOpen(true)}
        >
          Create Account
        </Button>
      </Box>

      <Paper>
        <TableContainer>
          <Table>
            <TableHead>
              <TableRow>
                <TableCell>Account Number</TableCell>
                <TableCell>Type</TableCell>
                <TableCell align="right">Balance</TableCell>
                <TableCell>Status</TableCell>
                <TableCell>Created</TableCell>
              </TableRow>
            </TableHead>
            <TableBody>
              {accounts.map((account) => (
                <TableRow key={account.id}>
                  <TableCell>{account.account_number}</TableCell>
                  <TableCell>{account.account_type}</TableCell>
                  <TableCell align="right">
                    {formatCurrency(account.balance)}
                  </TableCell>
                  <TableCell>
                    <Chip
                      label={account.status}
                      color={getStatusColor(account.status)}
                      size="small"
                    />
                  </TableCell>
                  <TableCell>{formatDate(account.created_at)}</TableCell>
                </TableRow>
              ))}
            </TableBody>
          </Table>
        </TableContainer>
      </Paper>

      <CreateAccount
        open={createDialogOpen}
        onClose={() => setCreateDialogOpen(false)}
        customerId={customerId}
      />
    </Box>
  );
};

export default AccountList;
