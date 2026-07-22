import React, { useState, useEffect } from 'react';
import {
  Card,
  CardContent,
  Typography,
  Table,
  TableBody,
  TableCell,
  TableContainer,
  TableHead,
  TableRow,
  Paper,
  TextField,
  MenuItem,
  Box,
  Chip,
  Pagination,
  CircularProgress,
  Alert
} from '@mui/material';

const AuditLogs = ({ logs, onFetchLogs, loading, error, totalPages }) => {
  const [filters, setFilters] = useState({
    action: '',
    userId: '',
    startDate: '',
    endDate: '',
    page: 1
  });

  useEffect(() => {
    if (onFetchLogs) {
      onFetchLogs(filters);
    }
  }, [filters, onFetchLogs]);

  const handleFilterChange = (event) => {
    const { name, value } = event.target;
    setFilters(prev => ({
      ...prev,
      [name]: value,
      page: 1 // Reset to first page when filtering
    }));
  };

  const handlePageChange = (event, newPage) => {
    setFilters(prev => ({
      ...prev,
      page: newPage
    }));
  };

  const formatDate = (dateString) => {
    return new Date(dateString).toLocaleString('en-US', {
      year: 'numeric',
      month: 'short',
      day: 'numeric',
      hour: '2-digit',
      minute: '2-digit',
    });
  };

  const getActionChip = (action) => {
    const actionConfig = {
      CREATE: { label: 'Create', color: 'success' },
      UPDATE: { label: 'Update', color: 'warning' },
      DELETE: { label: 'Delete', color: 'error' },
      LOGIN: { label: 'Login', color: 'info' },
      LOGOUT: { label: 'Logout', color: 'default' },
      TRANSFER: { label: 'Transfer', color: 'primary' },
      DEPOSIT: { label: 'Deposit', color: 'success' },
      WITHDRAWAL: { label: 'Withdrawal', color: 'warning' }
    };

    const config = actionConfig[action] || { label: action, color: 'default' };
    return <Chip label={config.label} color={config.color} size="small" />;
  };

  const actionTypes = [
    { value: '', label: 'All Actions' },
    { value: 'CREATE', label: 'Create' },
    { value: 'UPDATE', label: 'Update' },
    { value: 'DELETE', label: 'Delete' },
    { value: 'LOGIN', label: 'Login' },
    { value: 'LOGOUT', label: 'Logout' },
    { value: 'TRANSFER', label: 'Transfer' },
    { value: 'DEPOSIT', label: 'Deposit' },
    { value: 'WITHDRAWAL', label: 'Withdrawal' }
  ];

  return (
    <Card>
      <CardContent>
        <Typography variant="h5" component="h2" gutterBottom>
          Audit Logs
        </Typography>

        {error && <Alert severity="error" sx={{ mb: 2 }}>{error}</Alert>}

        <Box display="flex" gap={2} mb={3} flexWrap="wrap">
          <TextField
            select
            label="Action Type"
            name="action"
            value={filters.action}
            onChange={handleFilterChange}
            sx={{ minWidth: 150 }}
            size="small"
          >
            {actionTypes.map((option) => (
              <MenuItem key={option.value} value={option.value}>
                {option.label}
              </MenuItem>
            ))}
          </TextField>

          <TextField
            label="User ID"
            name="userId"
            value={filters.userId}
            onChange={handleFilterChange}
            sx={{ minWidth: 150 }}
            size="small"
          />

          <TextField
            label="Start Date"
            name="startDate"
            type="date"
            value={filters.startDate}
            onChange={handleFilterChange}
            InputLabelProps={{ shrink: true }}
            size="small"
          />

          <TextField
            label="End Date"
            name="endDate"
            type="date"
            value={filters.endDate}
            onChange={handleFilterChange}
            InputLabelProps={{ shrink: true }}
            size="small"
          />
        </Box>

        {loading ? (
          <Box display="flex" justifyContent="center" alignItems="center" minHeight={200}>
            <CircularProgress />
          </Box>
        ) : (
          <>
            <TableContainer component={Paper}>
              <Table>
                <TableHead>
                  <TableRow>
                    <TableCell>Timestamp</TableCell>
                    <TableCell>User</TableCell>
                    <TableCell>Action</TableCell>
                    <TableCell>Resource</TableCell>
                    <TableCell>IP Address</TableCell>
                    <TableCell>Details</TableCell>
                  </TableRow>
                </TableHead>
                <TableBody>
                  {logs?.map((log) => (
                    <TableRow key={log.id}>
                      <TableCell>{formatDate(log.timestamp)}</TableCell>
                      <TableCell>
                        <Box>
                          <Typography variant="body2" fontWeight="bold">
                            {log.userName || 'Unknown'}
                          </Typography>
                          <Typography variant="caption" color="text.secondary">
                            ID: {log.userId}
                          </Typography>
                        </Box>
                      </TableCell>
                      <TableCell>{getActionChip(log.action)}</TableCell>
                      <TableCell>
                        <Typography variant="body2">
                          {log.resourceType}
                        </Typography>
                        {log.resourceId && (
                          <Typography variant="caption" color="text.secondary">
                            ID: {log.resourceId}
                          </Typography>
                        )}
                      </TableCell>
                      <TableCell>
                        <Typography variant="body2" fontFamily="monospace">
                          {log.ipAddress}
                        </Typography>
                      </TableCell>
                      <TableCell>
                        <Typography variant="body2" sx={{ maxWidth: 200 }}>
                          {log.details || 'No details'}
                        </Typography>
                      </TableCell>
                    </TableRow>
                  ))}
                </TableBody>
              </Table>
            </TableContainer>

            {(!logs || logs.length === 0) && (
              <Box textAlign="center" py={4}>
                <Typography variant="body2" color="text.secondary">
                  No audit logs found
                </Typography>
              </Box>
            )}

            {totalPages > 1 && (
              <Box display="flex" justifyContent="center" mt={3}>
                <Pagination
                  count={totalPages}
                  page={filters.page}
                  onChange={handlePageChange}
                  color="primary"
                />
              </Box>
            )}
          </>
        )}
      </CardContent>
    </Card>
  );
};

export default AuditLogs;
