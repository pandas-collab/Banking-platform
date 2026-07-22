import React, { useState, useEffect } from 'react';
import axios from 'axios';

const UserManagement = () => {
  const [users, setUsers] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [searchTerm, setSearchTerm] = useState('');
  const [selectedUser, setSelectedUser] = useState(null);

  const API_BASE = process.env.REACT_APP_API_URL || 'http://localhost:8000/api/v1';

  useEffect(() => {
    fetchUsers();
  }, []);

  const fetchUsers = async () => {
    try {
      setLoading(true);
      const token = localStorage.getItem('token');
      const response = await axios.get(`${API_BASE}/admin/users`, {
        headers: { Authorization: `Bearer ${token}` }
      });
      setUsers(response.data);
      setError(null);
    } catch (err) {
      setError(err.response?.data?.message || 'Failed to fetch users');
    } finally {
      setLoading(false);
    }
  };

  const updateUserStatus = async (userId, status) => {
    try {
      const token = localStorage.getItem('token');
      await axios.patch(`${API_BASE}/admin/users/${userId}/status`,
        { status },
        { headers: { Authorization: `Bearer ${token}` } }
      );

      setUsers(users.map(user =>
        user.id === userId ? { ...user, status } : user
      ));

      setSelectedUser(null);
    } catch (err) {
      setError(err.response?.data?.message || 'Failed to update user status');
    }
  };

  const filteredUsers = users.filter(user =>
    user.email?.toLowerCase().includes(searchTerm.toLowerCase()) ||
    user.first_name?.toLowerCase().includes(searchTerm.toLowerCase()) ||
    user.last_name?.toLowerCase().includes(searchTerm.toLowerCase())
  );

  const getStatusClass = (status) => {
    switch (status?.toLowerCase()) {
      case 'active': return 'active';
      case 'suspended': return 'suspended';
      case 'blocked': return 'blocked';
      default: return 'pending';
    }
  };

  if (loading) {
    return <div className="loading">Loading users...</div>;
  }

  return (
    <div className="user-management">
      <div className="page-header">
        <h2>User Management</h2>
        <p>Manage system users and their access</p>
      </div>

      {error && (
        <div className="error-message">
          {error}
        </div>
      )}

      <div className="search-section">
        <input
          type="text"
          placeholder="Search users by name or email..."
          value={searchTerm}
          onChange={(e) => setSearchTerm(e.target.value)}
          className="search-input"
        />
      </div>

      <div className="users-table">
        {filteredUsers.length === 0 ? (
          <div className="no-users">No users found</div>
        ) : (
          <div className="table">
            <div className="table-header">
              <div className="col">Name</div>
              <div className="col">Email</div>
              <div className="col">Role</div>
              <div className="col">Status</div>
              <div className="col">Last Login</div>
              <div className="col">Actions</div>
            </div>

            {filteredUsers.map((user) => (
              <div key={user.id} className="table-row">
                <div className="col">
                  {user.first_name} {user.last_name}
                </div>
                <div className="col">
                  {user.email}
                </div>
                <div className="col">
                  <span className={`role ${user.role?.toLowerCase()}`}>
                    {user.role}
                  </span>
                </div>
                <div className="col">
                  <span className={`status ${getStatusClass(user.status)}`}>
                    {user.status}
                  </span>
                </div>
                <div className="col">
                  {user.last_login
                    ? new Date(user.last_login).toLocaleDateString()
                    : 'Never'
                  }
                </div>
                <div className="col">
                  <button
                    className="action-button"
                    onClick={() => setSelectedUser(user)}
                  >
                    Manage
                  </button>
                </div>
              </div>
            ))}
          </div>
        )}
      </div>

      {selectedUser && (
        <div className="user-modal">
          <div className="modal-content">
            <div className="modal-header">
              <h3>Manage User: {selectedUser.email}</h3>
              <button onClick={() => setSelectedUser(null)}></button>
            </div>

            <div className="user-details">
              <div className="detail-item">
                <label>Name:</label>
                <span>{selectedUser.first_name} {selectedUser.last_name}</span>
              </div>
              <div className="detail-item">
                <label>Email:</label>
                <span>{selectedUser.email}</span>
              </div>
              <div className="detail-item">
                <label>Current Status:</label>
                <span className={`status ${getStatusClass(selectedUser.status)}`}>
                  {selectedUser.status}
                </span>
              </div>
            </div>

            <div className="status-actions">
              <h4>Change Status:</h4>
              <div className="action-buttons">
                <button
                  className="activate-button"
                  onClick={() => updateUserStatus(selectedUser.id, 'ACTIVE')}
                  disabled={selectedUser.status === 'ACTIVE'}
                >
                  Activate
                </button>
                <button
                  className="suspend-button"
                  onClick={() => updateUserStatus(selectedUser.id, 'SUSPENDED')}
                  disabled={selectedUser.status === 'SUSPENDED'}
                >
                  Suspend
                </button>
                <button
                  className="block-button"
                  onClick={() => updateUserStatus(selectedUser.id, 'BLOCKED')}
                  disabled={selectedUser.status === 'BLOCKED'}
                >
                  Block
                </button>
              </div>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};

export default UserManagement;
