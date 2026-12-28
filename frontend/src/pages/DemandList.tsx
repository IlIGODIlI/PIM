import { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import api from '../services/api';

const DemandList = () => {
  const [demands, setDemands] = useState<any[]>([]);

  useEffect(() => {
    api.get('/demands/', { params: { limit: 200 } }).then(res => setDemands(res.data));
  }, []);

  const getStatusBadge = (status: string) => {
    switch (status) {
      case 'Draft': return <span className="badge badge-draft">Draft</span>;
      case 'Submitted': return <span className="badge badge-submitted">Submitted</span>;
      case 'Approved': return <span className="badge badge-approved">Approved</span>;
      case 'Vouchered': return <span className="badge badge-vouchered">Vouchered</span>;
      case 'Rejected': return <span className="badge badge-draft">Rejected</span>;
      case 'Dispatched': return <span className="badge badge-vouchered">Dispatched</span>;
      case 'Completed': return <span className="badge badge-completed">Completed</span>;
      default: return <span className="badge badge-draft">{status}</span>;
    }
  };

  return (
    <div>
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '2rem' }}>
        <div>
          <h1>Demands Dashboard</h1>
          <p style={{ color: 'var(--text-secondary)' }}>Manage your unit's material demands.</p>
        </div>
        <Link to="/create" className="btn btn-primary" style={{ padding: '0.75rem 1.5rem' }}>
          + Create New Demand
        </Link>
      </div>

      <div className="glass-card">
        <table className="data-table">
          <thead>
            <tr>
              <th>Demand Number</th>
              <th>Status</th>
              <th>Date</th>
              <th>Actions</th>
            </tr>
          </thead>
          <tbody>
            {demands.length === 0 && (
              <tr><td colSpan={4} style={{ textAlign: 'center', padding: '2rem' }}>No demands found.</td></tr>
            )}
            {demands.map(d => (
              <tr key={d.id}>
                <td><strong>{d.demand_number || 'Draft'}</strong></td>
                <td>{getStatusBadge(d.status)}</td>
                <td>{new Date(d.demand_date).toLocaleDateString()}</td>
                <td>
                  <Link to={`/edit/${d.id}`} className="btn btn-outline" style={{ padding: '0.25rem 0.75rem' }}>
                    View / Edit
                  </Link>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
};

export default DemandList;
