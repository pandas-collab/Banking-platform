import React, { useState, useEffect } from 'react';

const AuditLogs = () => {
  const [logs, setLogs] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [filters, setFilters] = useState({
    action: '',
    user_id: '',
    start_date: '',
    end_date: '',
    page: 1,
    limit: 50
  });

  useEffect(() => {
    fetchAuditLogs();
  }, [filters]);

  const fetchAuditLogs = async () => {
    try {
      setLoading(true);
      const queryParams = new URLSearchParams();

      Object.entries(filters).forEach(([key, value]) => {
        if (value) queryParams.append(key, value);
      });

      const response = await fetch(`/api/v1/admin/audit-logs?${queryParams}`, {
        headers: {
          'Authorization': `Bearer ${localStorage.getItem('token')}`
        }
      });

      if (!response.ok) {
        throw new Error('Failed to fetch audit logs');
      }

      const data = await response.json();
      setLogs(data);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  const handleFilterChange = (key, value) => {
    setFilters(prev => ({
      ...prev,
      [key]: value,
      page: 1 // Reset to first page when filters change
    }));
  };

  const formatDate = (dateString) => {
    return new Date(dateString).toLocaleString('en-US', {
      year: 'numeric',
      month: 'short',
      day: 'numeric',
      hour: '2-digit',
      minute: '2-digit'
    });
  };

  const getActionColor = (action) => {
    switch (action?.toLowerCase()) {
      case 'create': return 'green';
      case 'update': return 'blue';
      case 'delete': return 'red';
      case 'login': return 'purple';
      case 'logout': return 'gray';
      default: return 'orange';
    }
  };

  const getSeverityColor = (severity) => {
    switch (severity?.toLowerCase()) {
      case 'high': return 'red';
      case 'medium': return 'orange';
      case 'low': return 'green';
      default: return 'blue';
    }
  };

  if (loading && logs.length === 0) {
    return (
      <div className="audit-logs loading">
        <div className="spinner"></div>
        <p>Loading audit logs...</p>
      </div>
    );
  }

  return (
    <div className="audit-logs">
      <div className="header">
        <h2>Audit Logs</h2>
        <div className="filters">
          <div className="filter-group">
            <label>Action:</label>
            <select
              value={filters.action}
              onChange={(e) => handleFilterChange('action', e.target.value)}
            >
              <option value="">All Actions</option>
              <option value="CREATE">Create</option>
              <option value="UPDATE">Update</option>
              <option value="DELETE">Delete</option>
              <option value="LOGIN">Login</option>
              <option value="LOGOUT">Logout</option>
              <option value="TRANSFER">Transfer</option>
              <option value="WITHDRAW">Withdraw</option>
              <option value="DEPOSIT">Deposit</option>
            </select>
          </div>

          <div className="filter-group">
            <label>Start Date:</label>
            <input
              type="date"
              value={filters.start_date}
              onChange={(e) => handleFilterChange('start_date', e.target.value)}
            />
          </div>

          <div className="filter-group">
            <label>End Date:</label>
            <input
              type="date"
              value={filters.end_date}
              onChange={(e) => handleFilterChange('end_date', e.target.value)}
            />
          </div>

          <div className="filter-group">
            <label>User ID:</label>
            <input
              type="text"
              value={filters.user_id}
              onChange={(e) => handleFilterChange('user_id', e.target.value)}
              placeholder="Enter user ID"
            />
          </div>
        </div>
      </div>

      {error && (
        <div className="alert alert-error">
          <p>Error: {error}</p>
          <button onClick={fetchAuditLogs} className="btn btn-primary">Retry</button>
        </div>
      )}

      <div className="logs-container">
        {logs.map(log => (
          <div key={log.id} className="log-entry">
            <div className="log-header">
              <div className="log-info">
                <span className={`action-badge ${getActionColor(log.action)}`}>
                  {log.action}
                </span>
                <span className="timestamp">
                  {formatDate(log.created_at)}
                </span>
                {log.severity && (
                  <span className={`severity-badge ${getSeverityColor(log.severity)}`}>
                    {log.severity}
                  </span>
                )}
              </div>
              <div className="user-info">
                <span className="user-id">User: {log.user_id}</span>
                {log.ip_address && (
                  <span className="ip-address">IP: {log.ip_address}</span>
                )}
              </div>
            </div>

            <div className="log-content">
              <div className="description">
                {log.description}
              </div>

              {log.details && (
                <div className="details">
                  <details>
                    <summary>View Details</summary>
                    <pre>{JSON.stringify(log.details, null, 2)}</pre>
                  </details>
                </div>
              )}

              <div className="log-metadata">
                {log.resource_type && (
                  <span className="metadata-item">
                    Resource: {log.resource_type}
                  </span>
                )}
                {log.resource_id && (
                  <span className="metadata-item">
                    ID: {log.resource_id}
                  </span>
                )}
                {log.session_id && (
                  <span className="metadata-item">
                    Session: {log.session_id.slice(0, 8)}...
                  </span>
                )}
              </div>
            </div>
          </div>
        ))}
      </div>

      {logs.length === 0 && !loading && (
        <div className="no-logs">
          <p>No
echo 'Fix completed successfully'
