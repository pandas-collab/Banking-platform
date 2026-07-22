import React, { useState, useEffect } from 'react';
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
  Dialog,
  DialogTitle,
  DialogContent,
  DialogActions,
  TextField,
  Box,
  Typography
} from '@mui/material';
import { fetchPendingLoans, approveLoan, rejectLoan } from '../../store/slices/adminSlice';
import { formatCurrency, formatDate } from '../../utils/formatters';

const LoanApproval = () => {
  const dispatch = useDispatch();
  const { pendingLoans, loading } = useSelector(state => state.admin || {});
  const [selectedLoan, setSelectedLoan] = useState(null);
  const [dialogOpen, setDialogOpen] = useState(false);
  const [action, setAction] = useState('');
  const [comments, setComments] = useState('');

  useEffect(() => {
    dispatch(fetchPendingLoans());
  }, [dispatch]);

  const handleApprove = (loan) => {
    setSelectedLoan(loan);
    setAction('approve');
    setDialogOpen(true);
  };

  const handleReject = (loan) => {
    setSelectedLoan(loan);
    setAction('reject');
    setDialogOpen(true);
  };

  const handleSubmit = async () => {
    if (!selectedLoan) return;

    try {
      if (action === 'approve') {
        await dispatch(approveLoan({
          loanId: selectedLoan.id,
          comments
        })).unwrap();
      } else {
        await dispatch(rejectLoan({
          loanId: selectedLoan.id,
          comments
        })).unwrap();
      }

      setDialogOpen(false);
      setComments('');
      dispatch(fetchPendingLoans());
    } catch (error) {
      console.error('Failed to process loan:', error);
    }
  };

  if (loading) {
    return <Typography>Loading pending loans...</Typography>;
  }

  return (
    <Box>
      <Typography variant="h6" gutterBottom>
        Loan Approvals
      </Typography>

      <Paper>
        <TableContainer>
          <Table>
            <TableHead>
              <TableRow>
                <TableCell>Loan ID</TableCell>
                <TableCell>Customer</TableCell>
                <TableCell>Type</TableCell>
                <TableCell align="right">Amount</TableCell>
                <TableCell>Purpose</TableCell>
                <TableCell>Applied Date</TableCell>
                <TableCell>Actions</TableCell>
              </TableRow>
            </TableHead>
            <TableBody>
              {(pendingLoans || []).map((loan) => (
                <TableRow key={loan.id}>
                  <TableCell>{loan.id}</TableCell>
                  <TableCell>{loan.customer_name}</TableCell>
                  <TableCell>
                    <Chip label={loan.loan_type} size="small" />
                  </TableCell>
                  <TableCell align="right">
                    {formatCurrency(loan.principal_amount)}
                  </TableCell>
                  <TableCell>{loan.purpose}</TableCell>
                  <TableCell>{formatDate(loan.created_at)}</TableCell>
                  <TableCell>
                    <Button
                      size="small"
                      color="success"
                      onClick={() => handleApprove(loan)}
                      sx={{ mr: 1 }}
                    >
                      Approve
                    </Button>
                    <Button
                      size="small"
                      color="error"
                      onClick={() => handleReject(loan)}
                    >
                      Reject
                    </Button>
                  </TableCell>
                </TableRow>
              ))}
            </TableBody>
          </Table>
        </TableContainer>
      </Paper>

      <Dialog open={dialogOpen} onClose={() => setDialogOpen(false)} maxWidth="sm" fullWidth>
        <DialogTitle>
          {action === 'approve' ? 'Approve Loan' : 'Reject Loan'}
        </DialogTitle>
        <DialogContent>
          {selectedLoan && (
            <Box sx={{ mb: 2 }}>
              <Typography variant="body2">
                Loan Amount: {formatCurrency(selectedLoan.principal_amount)}
              </Typography>
              <Typography variant="body2">
                Customer: {selectedLoan.customer_name}
              </Typography>
            </Box>
          )}

          <TextField
            fullWidth
            multiline
            rows={3}
            label="Comments"
            value={comments}
            onChange={(e) => setComments(e.target.value)}
            placeholder="Add comments for this decision..."
          />
        </DialogContent>
        <DialogActions>
          <Button onClick={() => setDialogOpen(false)}>Cancel</Button>
          <Button
            onClick={handleSubmit}
            variant="contained"
            color={action === 'approve' ? 'success' : 'error'}
          >
            {action === 'approve' ? 'Approve' : 'Reject'}
          </Button>
        </DialogActions>
      </Dialog>
    </Box>
  );
};

export default LoanApproval;
