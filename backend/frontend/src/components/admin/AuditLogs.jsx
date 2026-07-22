import React, { useState, useEffect } from 'react';
import axios from 'axios';

const AuditLogs = () => {
  const [logs, setLogs] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [filters, setFilters] = useState({
    action: '',
    user_id: '',
    start_date: '',
    end_date: ''
  });

  const API_BASE = process.env.REACT_APP_API_URL || 'http://localhost:8000/api/v1';

  useEffect(() => {
    fetchAuditLogs();
  }, []);

  const fetchAuditLogs = async () => {
    try {
      setLoading(true);
      const token = localStorage.getItem('token');
      const response = await axios.get(`${API_BASE}/admin/audit-logs`, {
        headers: { Authorization: `Bearer ${token}` },
        params: filters
      });
      setLogs(response.data);
      setError(null);
    } catch (err) {
      setError(err.response?.data?.message || 'Failed to fetch audit logs');
    } finally {
      setLoading(false);
    }
  };

  const handleFilterChange = (e) => {
    const { name, value } = e.target;
    setFilters(prev => ({
      ...prev,
      [name]: value
    }));
  };

  const handleFilterSubmit = (e) => {
    e.preventDefault();
    fetchAuditLogs();
  };

  const getSeverityClass = (action) => {
    const highRisk = ['DELETE', 'BLOCK', 'SUSPEND'];
    const mediumRisk = ['UPDATE', 'APPROVE', 'REJECT'];

    if (highRisk.some(risk => action?.includes(risk))) return 'high';
    if (mediumRisk.some(risk => action?.includes(risk))) return 'medium';
    return 'low';
  };

  if (loading) {
    return <div className="loading">Loading audit logs...</div>;
  }

  return (
    <div className="audit-logs">
      <div className="page-header">
        <h2>Audit Logs</h2>
        <p>System activity and security audit trail</p>
      </div>

      {error && (
        <div className="error-message">
          {error}
        </div>
      )}

      <div className="filters-section">
        <form onSubmit={handleFilterSubmit} className="filters-form">
          <div className="filter-group">
            <label>Action:</label>
            <input
              type="text"
              name="action"
              value={filters.action}
              onChange={handleFilterChange}
              placeholder="Filter by action"
            />
          </div>

          <div className="filter-group">
            <label>User ID:</label>
            <input
              type="text"
              name="user_id"
              value={filters.user_id}
              onChange={handleFilterChange}
              placeholder="Filter by user ID"
            />
          </div>

          <div className="filter-group">
            <label>Start Date:</label>
            <input
              type="date"
              name="start_date"
              value={filters.start_date}
              onChange={handleFilterChange}
            />
          </div>

          <div className="filter-group">
            <label>End Date:</label>
            <input
              type="date"
              name="end_date"
              value={filters.end_date}
              onChange={handleFilterChange}
            />
          </div>

          <button type="submit">Apply Filters</button>
        </form>
      </div>

      <div className="logs-table">
        {logs.length === 0 ? (
          <div className="no-logs">No audit logs found</div>
        ) : (
          <div className="table">
            <div className="table-header">
              <div className="col">Timestamp</div>
              <div className="col">User</div>
              <div className="col">Action</div>
              <div className="col">Resource</div>
              <div className="col">IP Address</div>
              <div className="col">Details</div>
            </div>

            {logs.map((log) => (
              <div key={log.id} className="table-row">
                <div className="col">
                  {new Date(log.timestamp).toLocaleString()}
                </div>
                <div className="col">
                  {log.user_email || log.user_id || 'System'}
                </div>
                <div className="col">
                  <span className={`action ${getSeverityClass(log.action)}`}>
                    {log.action}
                  </span>
                </div>
                <div className="col">
                  {log.resource_type} {log.resource_id && `(${log.resource_id})`}
                </div>
                <div className="col">
                  {log.ip_address || '-'}
                </div>
                <div className="col">
                  <details>
                    <summary>View Details</summary>
                    <pre>{JSON.stringify(log.details, null, 2)}</pre>
                  </details>
                </div>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
};

export default AuditLogs;
