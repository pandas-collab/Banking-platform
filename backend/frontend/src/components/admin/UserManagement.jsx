import React, { useState, useEffect } from 'react';
import {
  Box,
  Paper,
  Table,
  TableBody,
  TableCell,
  TableContainer,
  TableHead,
  TableRow,
  Button,
  IconButton,
  Dialog,
  DialogTitle,
  DialogContent,
  DialogActions,
  TextField,
  Chip,
  Typography,
  Alert
} from '@mui/material';
import { Edit, Block, CheckCircle } from '@mui/icons-material';

const UserManagement = () => {
  const [users, setUsers] = useState([]);
  const [selectedUser, setSelectedUser] = useState(null);
  const [openDialog, setOpenDialog] = useState(false);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');

  useEffect(() => {
    fetchUsers();
  }, []);

  const fetchUsers = async () => {
    setLoading(true);
    try {
      // Simulate API call
      const mockUsers = [
        {
          id: 1,
          email: 'user1@example.com',
          full_name: 'John Doe',
          is_active: true,
          is_verified: true,
          created_at: '2023-01-15'
        },
        {
          id: 2,
          email: 'user2@example.com',
          full_name: 'Jane Smith',
          is_active: false,
          is_verified: true,
          created_at: '2023-02-20'
        }
      ];
      setUsers(mockUsers);
    } catch (err) {
      setError('Failed to fetch users');
    } finally {
      setLoading(false);
    }
  };

  const handleEditUser = (user) => {
    setSelectedUser(user);
    setOpenDialog(true);
  };

  const handleToggleUserStatus = async (userId, currentStatus) => {
    try {
      setUsers(prev => prev.map(user =>
        user.id === userId
          ? { ...user, is_active: !currentStatus }
          : user
      ));
    } catch (err) {
      setError('Failed to update user status');
    }
  };

  const handleSaveUser = async () => {
    try {
      setUsers(prev => prev.map(user =>
        user.id === selectedUser.id ? selectedUser : user
      ));
      setOpenDialog(false);
      setSelectedUser(null);
    } catch (err) {
      setError('Failed to update user');
    }
  };

  const getStatusChip = (user) => {
    if (!user.is_verified) {
      return <Chip label="Unverified" color="warning" size="small" />;
    }
    if (!user.is_active) {
      return <Chip label="Inactive" color="error" size="small" />;
    }
    return <Chip label="Active" color="success" size="small" />;
  };

  return (
    <Box sx={{ p: 3 }}>
      <Typography variant="h4" gutterBottom>
        User Management
      </Typography>

      {error && (
        <Alert severity="error" sx={{ mb: 2 }}>
          {error}
        </Alert>
      )}

      <Paper sx={{ mt: 2 }}>
        <TableContainer>
          <Table>
            <TableHead>
              <TableRow>
                <TableCell>ID</TableCell>
                <TableCell>Email</TableCell>
                <TableCell>Full Name</TableCell>
                <TableCell>Status</TableCell>
                <TableCell>Created</TableCell>
                <TableCell>Actions</TableCell>
              </TableRow>
            </TableHead>
            <TableBody>
              {users.map((user) => (
                <TableRow key={user.id}>
                  <TableCell>{user.id}</TableCell>
                  <TableCell>{user.email}</TableCell>
                  <TableCell>{user.full_name}</TableCell>
                  <TableCell>{getStatusChip(user)}</TableCell>
                  <TableCell>{user.created_at}</TableCell>
                  <TableCell>
                    <IconButton
                      onClick={() => handleEditUser(user)}
                      size="small"
                    >
                      <Edit />
                    </IconButton>
                    <IconButton
                      onClick={() => handleToggleUserStatus(user.id, user.is_active)}
                      size="small"
                      color={user.is_active ? "error" : "success"}
                    >
                      {user.is_active ? <Block /> : <CheckCircle />}
                    </IconButton>
                  </TableCell>
                </TableRow>
              ))}
            </TableBody>
          </Table>
        </TableContainer>
      </Paper>

      <Dialog open={openDialog} onClose={() => setOpenDialog(false)} maxWidth="sm" fullWidth>
        <DialogTitle>Edit User</DialogTitle>
        <DialogContent>
          {selectedUser && (
            <Box sx={{ display: 'flex', flexDirection: 'column', gap: 2, mt: 1 }}>
              <TextField
                label="Email"
                value={selectedUser.email}
                onChange={(e) => setSelectedUser(prev => ({
                  ...prev,
                  email: e.target.value
                }))}
                fullWidth
              />
              <TextField
                label="Full Name"
                value={selectedUser.full_name}
                onChange={(e) => setSelectedUser(prev => ({
                  ...prev,
                  full_name: e.target.value
                }))}
                fullWidth
              />
            </Box>
          )}
        </DialogContent>
        <DialogActions>
          <Button onClick={() => setOpenDialog(false)}>Cancel</Button>
          <Button onClick={handleSaveUser} variant="contained">Save</Button>
        </DialogActions>
      </Dialog>
    </Box>
  );
};

export default UserManagement;
