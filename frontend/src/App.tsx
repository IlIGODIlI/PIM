import { BrowserRouter as Router, Routes, Route, Link } from 'react-router-dom';
import DemandList from './pages/DemandList';
import DemandForm from './pages/DemandForm';
import ValidationDashboard from './pages/ValidationDashboard';
import VoucherDashboard from './pages/VoucherDashboard';
import OperationsDashboard from './pages/OperationsDashboard';
import AnalyticsDashboard from './pages/AnalyticsDashboard';
import { useEffect, useState } from 'react';
import Login from './pages/Login';
import api from './services/api';
import NotificationBell from './components/NotificationBell';

// Hiding a link is only a convenience. The server checks the role on every request.
const links = [
  { to: '/', label: 'Demands Dashboard', roles: ['Unit', 'Control Officer', 'Store Keeper', 'Operations', 'Admin'] },
  { to: '/validation', label: 'Control Officer (Validation)', roles: ['Control Officer', 'Admin'] },
  { to: '/vouchers', label: 'Store Keeper (Vouchers)', roles: ['Store Keeper', 'Admin'] },
  { to: '/operations', label: 'Operations (Pack/Dispatch)', roles: ['Unit', 'Store Keeper', 'Operations', 'Admin'] },
  { to: '/analytics', label: 'Analytics & Search', roles: ['Control Officer', 'Store Keeper', 'Operations', 'Admin'] },
];

function App() {
  const [user, setUser] = useState<{ username: string; role: string } | null>(null);
  const [loading, setLoading] = useState(Boolean(localStorage.getItem('token')));

  const loadUser = () => {
    setLoading(true);
    api.get('/auth/me').then(res => setUser(res.data)).catch(() => setUser(null)).finally(() => setLoading(false));
  };

  useEffect(() => {
    if (localStorage.getItem('token')) loadUser();
  }, []);

  const signOut = () => {
    localStorage.removeItem('token');
    setUser(null);
  };

  if (loading) return <p style={{ padding: '2rem' }}>Loading...</p>;
  if (!user) return <Login onLogin={loadUser} />;

  return (
    <Router>
      <div style={{ display: 'flex', minHeight: '100vh', width: '100vw' }}>

        {/* Sleek Sidebar */}
        <div className="glass-panel" style={{ 
          width: '260px', 
          padding: '2rem 1rem', 
          display: 'flex', 
          flexDirection: 'column', 
          gap: '1rem',
          borderRadius: 0,
          borderLeft: 'none',
          borderTop: 'none',
          borderBottom: 'none'
        }}>
          <h2 style={{ paddingLeft: '1rem', color: 'var(--accent)', marginBottom: '2rem' }}>ADN Logistics</h2>
          
          {links.filter(link => link.roles.includes(user.role)).map(link => (
            <Link key={link.to} to={link.to} className="btn btn-outline" style={{ justifyContent: 'flex-start' }}>
              {link.label}
            </Link>
          ))}
        </div>

        {/* Main Content Area */}
        <div style={{ flex: 1, display: 'flex', flexDirection: 'column' }}>
          {/* Top Bar */}
          <div style={{ display: 'flex', justifyContent: 'flex-end', padding: '1rem 3rem', borderBottom: '1px solid rgba(255,255,255,0.05)' }}>
            <span style={{ marginRight: '1rem', alignSelf: 'center' }}>{user.username} ({user.role})</span>
            <button className="btn btn-outline" style={{ marginRight: '1rem' }} onClick={signOut}>Sign out</button>
            <NotificationBell />
          </div>

          <div style={{ flex: 1, padding: '2rem 3rem', overflowY: 'auto' }}>
            <div className="animate-fade-in" style={{ maxWidth: '1200px', margin: '0 auto' }}>
            <Routes>
              <Route path="/" element={<DemandList />} />
              <Route path="/create" element={<DemandForm />} />
              <Route path="/edit/:id" element={<DemandForm />} />
              <Route path="/validation" element={<ValidationDashboard />} />
              <Route path="/vouchers" element={<VoucherDashboard />} />
              <Route path="/operations" element={<OperationsDashboard />} />
              <Route path="/analytics" element={<AnalyticsDashboard />} />
            </Routes>
          </div>
          </div>
        </div>

      </div>
    </Router>
  );
}

export default App;
