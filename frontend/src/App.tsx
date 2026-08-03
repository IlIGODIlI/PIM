import { BrowserRouter as Router, Routes, Route, Link } from 'react-router-dom';
import DemandList from './pages/DemandList';
import DemandForm from './pages/DemandForm';
import ValidationDashboard from './pages/ValidationDashboard';
import VoucherDashboard from './pages/VoucherDashboard';
import OperationsDashboard from './pages/OperationsDashboard';
import AnalyticsDashboard from './pages/AnalyticsDashboard';
import NotificationBell from './components/NotificationBell';

function App() {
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
          
          <Link to="/" className="btn btn-outline" style={{ justifyContent: 'flex-start' }}>
            Demands Dashboard
          </Link>
          <Link to="/validation" className="btn btn-outline" style={{ justifyContent: 'flex-start' }}>
            Control Officer (Validation)
          </Link>
          <Link to="/vouchers" className="btn btn-outline" style={{ justifyContent: 'flex-start' }}>
            Store Keeper (Vouchers)
          </Link>
          <Link to="/operations" className="btn btn-outline" style={{ justifyContent: 'flex-start' }}>
            Operations (Pack/Dispatch)
          </Link>
          <Link to="/analytics" className="btn btn-outline" style={{ justifyContent: 'flex-start' }}>
            Analytics & Search
          </Link>
        </div>

        {/* Main Content Area */}
        <div style={{ flex: 1, display: 'flex', flexDirection: 'column' }}>
          {/* Top Bar */}
          <div style={{ display: 'flex', justifyContent: 'flex-end', padding: '1rem 3rem', borderBottom: '1px solid rgba(255,255,255,0.05)' }}>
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
