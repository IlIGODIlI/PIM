import React, { useEffect, useState } from 'react';
import api from '../services/api';

const VoucherDashboard = () => {
  const [approvedDemands, setApprovedDemands] = useState<any[]>([]);
  const [vouchers, setVouchers] = useState<any[]>([]);

  useEffect(() => {
    fetchData();
  }, []);

  const fetchData = async () => {
    const resDemands = await api.get('/demands/');
    setApprovedDemands(resDemands.data.filter((d: any) => d.status === 'Approved'));
    
    const resVouchers = await api.get('/vouchers/');
    setVouchers(resVouchers.data);
  };

  const generateVoucher = async (demandId: string) => {
    try {
      await api.post(`/vouchers/from-demand/${demandId}`);
      fetchData();
    } catch (e: any) {
      alert(e.response?.data?.detail || "Failed to generate voucher");
    }
  };

  const downloadPDF = async (voucherId: string) => {
    window.open(`http://localhost:8000/vouchers/${voucherId}/pdf`, '_blank');
  };

  return (
    <div>
      <div style={{ marginBottom: '2rem' }}>
        <h1>Store Keeper Vouchers</h1>
        <p style={{ color: 'var(--text-secondary)' }}>Generate Issue Vouchers for approved demands and print PDFs.</p>
      </div>

      <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '2rem' }}>
        
        {/* Approved Demands Panel */}
        <div className="glass-panel" style={{ padding: '1.5rem' }}>
          <h2>Approved Demands</h2>
          <p style={{ color: 'var(--text-secondary)', marginBottom: '1rem', fontSize: '0.875rem' }}>Pending Voucher Generation</p>
          <div style={{ display: 'flex', flexDirection: 'column', gap: '1rem' }}>
            {approvedDemands.length === 0 && <p>No approved demands pending.</p>}
            {approvedDemands.map(d => (
              <div key={d.id} className="glass-card" style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', padding: '1rem' }}>
                <div>
                  <strong>{d.demand_number}</strong>
                  <div style={{ fontSize: '0.875rem', color: 'var(--text-secondary)' }}>{new Date(d.demand_date).toLocaleDateString()}</div>
                </div>
                <button onClick={() => generateVoucher(d.id)} className="btn btn-primary">
                  Generate Voucher
                </button>
              </div>
            ))}
          </div>
        </div>

        {/* Generated Vouchers Panel */}
        <div className="glass-panel" style={{ padding: '1.5rem' }}>
          <h2>Generated Vouchers</h2>
          <p style={{ color: 'var(--text-secondary)', marginBottom: '1rem', fontSize: '0.875rem' }}>Active Issue Vouchers</p>
          <div style={{ display: 'flex', flexDirection: 'column', gap: '1rem' }}>
            {vouchers.length === 0 && <p>No vouchers generated.</p>}
            {vouchers.map(v => (
              <div key={v.id} className="glass-card" style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', padding: '1rem' }}>
                <div>
                  <strong>{v.voucher_number}</strong>
                  <div style={{ fontSize: '0.875rem', color: 'var(--text-secondary)' }}>{new Date(v.issue_date).toLocaleDateString()}</div>
                </div>
                <button onClick={() => downloadPDF(v.id)} className="btn btn-outline" style={{ borderColor: 'var(--accent)', color: 'var(--accent)' }}>
                  Download PDF
                </button>
              </div>
            ))}
          </div>
        </div>

      </div>
    </div>
  );
};

export default VoucherDashboard;
