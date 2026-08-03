import React, { useEffect, useState } from 'react';
import api from '../services/api';

const OperationsDashboard = () => {
  const [vouchers, setVouchers] = useState<any[]>([]);
  
  // Modals state
  const [showPackModal, setShowPackModal] = useState<string | null>(null);
  const [packData, setPackData] = useState({ weight: '10.5', volume: '2.0', package_type: 'Box', pkg_method: 'Standard', remarks: '' });
  
  const [showDispatchModal, setShowDispatchModal] = useState<string | null>(null);
  const [dispatchData, setDispatchData] = useState({ 
    desp_mode: 'Road', veh_type: 'Truck', tot_no_of_veh: '1', destination: 'Central Depot', 
    driver_name: 'John Doe', escort_by: 'Sgt. Smith', consignee: '', weight: '', qty: '', 
    no_of_pkgs_loaded: '', loaded_by_no: '', loaded_by_rank: '', loaded_by_name: '', 
    checked_by_no: '', checked_by_rank: '', checked_by_name: '', escort_by_no: '', 
    escort_by_rank: '', escort_by_name: '', collection_party_id_no: '', 
    collection_party_id_type: '', collection_party_contact_no: '', authority: '' 
  });

  useEffect(() => {
    fetchVouchers();
  }, []);

  const fetchVouchers = async () => {
    try {
      const res = await api.get('/vouchers/');
      setVouchers(res.data);
    } catch (err) {
      console.error(err);
    }
  };

  const [customDialog, setCustomDialog] = useState<{
    isOpen: boolean;
    type: 'alert' | 'confirm' | 'prompt';
    title: string;
    message: string;
    inputValue?: string;
    onConfirm?: (val?: string) => void;
    onCancel?: () => void;
  }>({ isOpen: false, type: 'alert', title: '', message: '' });

  const showAlert = (title: string, message: string) => {
    setCustomDialog({
      isOpen: true,
      type: 'alert',
      title,
      message,
      onConfirm: () => setCustomDialog(prev => ({ ...prev, isOpen: false }))
    });
  };

  const handlePackSubmit = async () => {
    if (!showPackModal) return;
    try {
      await api.post(`/packing/from-voucher/${showPackModal}?weight_kgs=${packData.weight}&volume_mtr=${packData.volume}&package_type=${packData.package_type}&pkg_method=${packData.pkg_method}&remarks=${packData.remarks}`);
      setShowPackModal(null);
      showAlert("Success", "Packing Note successfully generated!");
      fetchVouchers();
    } catch (e: any) {
      showAlert("Error", e.response?.data?.detail || "Failed to create packing note");
    }
  };

  const handleDispatchSubmit = async () => {
    if (!showDispatchModal) return;
    try {
      const qs = new URLSearchParams(dispatchData as any).toString();
      await api.post(`/traffic/gate-pass/from-voucher/${showDispatchModal}?${qs}`);
      setShowDispatchModal(null);
      showAlert("Success", "Dispatch Gate Pass successfully generated!");
      fetchVouchers();
    } catch (e: any) {
      showAlert("Error", e.response?.data?.detail || "Failed to create dispatch documents");
    }
  };

  const handleGenerateConvoy = async (voucherId: string) => {
    try {
      await api.post(`/traffic/convoy-note/${voucherId}`);
      showAlert("Success", "Convoy Note successfully generated!");
    } catch (e: any) {
      showAlert("Error", e.response?.data?.detail || "Failed to generate Convoy Note");
    }
  };

  const handleGenerateDRS = async (voucherId: string) => {
    try {
      await api.post(`/receipts/generate-drs/${voucherId}`);
      showAlert("Success", "Daily Receipt Summary (DRS) successfully generated!");
    } catch (e: any) {
      showAlert("Error", e.response?.data?.detail || "Failed to generate DRS");
    }
  };

  const handleInspect = (voucherId: string) => {
    setCustomDialog({
      isOpen: true,
      type: 'prompt',
      title: 'Inspect Stores',
      message: "Enter inspection notes or discrepancies (e.g., '2 boxes damaged'):",
      inputValue: '',
      onConfirm: async (notes) => {
        try {
          await api.post(`/receipts/${voucherId}/inspect`, { notes: notes || '' });
          showAlert("Success", "Stores successfully inspected!");
        } catch (e: any) {
          showAlert("Error", e.response?.data?.detail || "Failed to submit inspection");
        }
      },
      onCancel: () => setCustomDialog(prev => ({ ...prev, isOpen: false }))
    });
  };

  const handleReceive = (voucherId: string) => {
    setCustomDialog({
      isOpen: true,
      type: 'confirm',
      title: 'Confirm Receipt',
      message: 'Confirm final receipt of these stores? This will post the RV and deduct stock from the ledger.',
      onConfirm: async () => {
        try {
          await api.post(`/receipts/${voucherId}/post-rv`);
          showAlert("Success", "Receipt Acknowledged and Inventory Updated!");
          fetchVouchers();
        } catch (e: any) {
          showAlert("Error", e.response?.data?.detail || "Failed to process receipt (Did you inspect it first?)");
        }
      },
      onCancel: () => setCustomDialog(prev => ({ ...prev, isOpen: false }))
    });
  };

  return (
    <div>
      <h1>Operations & Logistics</h1>
      <p style={{ color: 'var(--text-secondary)', marginBottom: '2rem' }}>Manage Packing, Traffic Dispatch, and Receiving.</p>

      <div className="glass-card">
        <table className="data-table">
          <thead>
            <tr>
              <th>Voucher Number</th>
              <th>Issue Date</th>
              <th>Actions Pipeline</th>
            </tr>
          </thead>
          <tbody>
            {vouchers.length === 0 && (
              <tr><td colSpan={3} style={{ textAlign: 'center', padding: '2rem' }}>No active vouchers found in the pipeline.</td></tr>
            )}
            {vouchers.map(v => (
              <tr key={v.id}>
                <td><strong>{v.voucher_number}</strong></td>
                <td>{new Date(v.issue_date).toLocaleString()}</td>
                <td style={{ display: 'flex', flexDirection: 'column', gap: '0.5rem' }}>
                  <div style={{ display: 'flex', gap: '0.5rem' }}>
                    <button className="btn btn-outline" style={{ borderColor: 'var(--warning)', color: 'var(--warning)', fontSize: '0.8rem', padding: '0.25rem 0.5rem' }} onClick={() => setShowPackModal(v.id)}>Pack Stores</button>
                    <button className="btn btn-outline" style={{ fontSize: '0.8rem', padding: '0.25rem 0.5rem' }} onClick={() => window.open(`http://127.0.0.1:8000/packing/from-voucher/${v.id}/pdf`, '_blank')}>Print Pack Note</button>
                  </div>
                  <div style={{ display: 'flex', gap: '0.5rem' }}>
                    <button className="btn btn-outline" style={{ borderColor: 'var(--info)', color: 'var(--info)', fontSize: '0.8rem', padding: '0.25rem 0.5rem' }} onClick={() => handleGenerateConvoy(v.id)}>Gen Convoy Note</button>
                    <button className="btn btn-outline" style={{ fontSize: '0.8rem', padding: '0.25rem 0.5rem' }} onClick={() => window.open(`http://127.0.0.1:8000/traffic/convoy-note/${v.id}/pdf`, '_blank')}>Print Convoy Note</button>
                  </div>
                  <div style={{ display: 'flex', gap: '0.5rem' }}>
                    <button className="btn btn-primary" style={{ fontSize: '0.8rem', padding: '0.25rem 0.5rem' }} onClick={() => setShowDispatchModal(v.id)}>Dispatch Gate Pass</button>
                    <button className="btn btn-outline" style={{ fontSize: '0.8rem', padding: '0.25rem 0.5rem' }} onClick={() => window.open(`http://127.0.0.1:8000/traffic/gate-pass/from-voucher/${v.id}/pdf`, '_blank')}>Print Gate Pass</button>
                  </div>
                  <div style={{ display: 'flex', gap: '0.5rem' }}>
                    <button className="btn btn-outline" style={{ borderColor: 'var(--accent)', color: 'var(--accent)', fontSize: '0.8rem', padding: '0.25rem 0.5rem' }} onClick={() => handleGenerateDRS(v.id)}>1. Gen DRS</button>
                    <button className="btn btn-outline" style={{ borderColor: 'var(--warning)', color: 'var(--warning)', fontSize: '0.8rem', padding: '0.25rem 0.5rem' }} onClick={() => handleInspect(v.id)}>2. Inspect</button>
                    <button className="btn btn-success" style={{ fontSize: '0.8rem', padding: '0.25rem 0.5rem' }} onClick={() => handleReceive(v.id)}>3. Confirm Receipt</button>
                  </div>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>

      {/* Pack Modal */}
      {showPackModal && (
        <div className="modal-backdrop">
          <div className="glass-card" style={{ width: '500px', background: 'var(--bg-secondary)', overflowY: 'auto', maxHeight: '90vh' }}>
            <h2>Create Packing Note</h2>
            <div className="form-group">
              <label>Package Weight (kg)</label>
              <input className="input-field" value={packData.weight} onChange={e => setPackData({...packData, weight: e.target.value})} />
            </div>
            <div className="form-group">
              <label>Package Volume (m3)</label>
              <input className="input-field" value={packData.volume} onChange={e => setPackData({...packData, volume: e.target.value})} />
            </div>
            <div className="form-group">
              <label>Package Type</label>
              <input className="input-field" value={packData.package_type} onChange={e => setPackData({...packData, package_type: e.target.value})} />
            </div>
            <div className="form-group">
              <label>Packing Method</label>
              <input className="input-field" value={packData.pkg_method} onChange={e => setPackData({...packData, pkg_method: e.target.value})} />
            </div>
            <div className="form-group">
              <label>Remarks</label>
              <input className="input-field" value={packData.remarks} onChange={e => setPackData({...packData, remarks: e.target.value})} />
            </div>
            <div style={{ display: 'flex', gap: '1rem', marginTop: '1.5rem', justifyContent: 'flex-end' }}>
              <button className="btn btn-outline" onClick={() => setShowPackModal(null)}>Cancel</button>
              <button className="btn btn-primary" onClick={handlePackSubmit}>Confirm Pack</button>
            </div>
          </div>
        </div>
      )}

      {/* Dispatch Modal */}
      {showDispatchModal && (
        <div className="modal-backdrop">
          <div className="glass-card" style={{ width: '500px', background: 'var(--bg-secondary)', overflowY: 'auto', maxHeight: '90vh' }}>
            <h2>Dispatch Convoy Gate Pass</h2>
            <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '1rem' }}>
              <div className="form-group">
                <label>Dispatch Mode</label>
                <input className="input-field" value={dispatchData.desp_mode} onChange={e => setDispatchData({...dispatchData, desp_mode: e.target.value})} />
              </div>
              <div className="form-group">
                <label>Vehicle Type</label>
                <input className="input-field" value={dispatchData.veh_type} onChange={e => setDispatchData({...dispatchData, veh_type: e.target.value})} />
              </div>
              <div className="form-group">
                <label>Total No. of Vehicles</label>
                <input className="input-field" type="number" value={dispatchData.tot_no_of_veh} onChange={e => setDispatchData({...dispatchData, tot_no_of_veh: e.target.value})} />
              </div>
              <div className="form-group">
                <label>Destination</label>
                <input className="input-field" value={dispatchData.destination} onChange={e => setDispatchData({...dispatchData, destination: e.target.value})} />
              </div>
              <div className="form-group">
                <label>Driver Name</label>
                <input className="input-field" value={dispatchData.driver_name} onChange={e => setDispatchData({...dispatchData, driver_name: e.target.value})} />
              </div>
              <div className="form-group">
                <label>Consignee</label>
                <input className="input-field" value={dispatchData.consignee} onChange={e => setDispatchData({...dispatchData, consignee: e.target.value})} />
              </div>
              <div className="form-group">
                <label>Weight (Kgs)</label>
                <input className="input-field" value={dispatchData.weight} onChange={e => setDispatchData({...dispatchData, weight: e.target.value})} />
              </div>
              <div className="form-group">
                <label>Qty</label>
                <input className="input-field" value={dispatchData.qty} onChange={e => setDispatchData({...dispatchData, qty: e.target.value})} />
              </div>
              <div className="form-group">
                <label>No of Pkgs Loaded</label>
                <input className="input-field" value={dispatchData.no_of_pkgs_loaded} onChange={e => setDispatchData({...dispatchData, no_of_pkgs_loaded: e.target.value})} />
              </div>
              <div className="form-group">
                <label>Authority</label>
                <input className="input-field" value={dispatchData.authority} onChange={e => setDispatchData({...dispatchData, authority: e.target.value})} />
              </div>
            </div>
            
            <h3 style={{ marginTop: '1.5rem', marginBottom: '0.5rem', fontSize: '1rem' }}>Personnel Details</h3>
            <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr 1fr', gap: '0.5rem' }}>
              <div className="form-group"><label>Loaded By (No)</label><input className="input-field" value={dispatchData.loaded_by_no} onChange={e => setDispatchData({...dispatchData, loaded_by_no: e.target.value})} /></div>
              <div className="form-group"><label>Loaded By (Rank)</label><input className="input-field" value={dispatchData.loaded_by_rank} onChange={e => setDispatchData({...dispatchData, loaded_by_rank: e.target.value})} /></div>
              <div className="form-group"><label>Loaded By (Name)</label><input className="input-field" value={dispatchData.loaded_by_name} onChange={e => setDispatchData({...dispatchData, loaded_by_name: e.target.value})} /></div>
              
              <div className="form-group"><label>Checked By (No)</label><input className="input-field" value={dispatchData.checked_by_no} onChange={e => setDispatchData({...dispatchData, checked_by_no: e.target.value})} /></div>
              <div className="form-group"><label>Checked By (Rank)</label><input className="input-field" value={dispatchData.checked_by_rank} onChange={e => setDispatchData({...dispatchData, checked_by_rank: e.target.value})} /></div>
              <div className="form-group"><label>Checked By (Name)</label><input className="input-field" value={dispatchData.checked_by_name} onChange={e => setDispatchData({...dispatchData, checked_by_name: e.target.value})} /></div>
              
              <div className="form-group"><label>Escort By (No)</label><input className="input-field" value={dispatchData.escort_by_no} onChange={e => setDispatchData({...dispatchData, escort_by_no: e.target.value})} /></div>
              <div className="form-group"><label>Escort By (Rank)</label><input className="input-field" value={dispatchData.escort_by_rank} onChange={e => setDispatchData({...dispatchData, escort_by_rank: e.target.value})} /></div>
              <div className="form-group"><label>Escort By (Name)</label><input className="input-field" value={dispatchData.escort_by_name} onChange={e => setDispatchData({...dispatchData, escort_by_name: e.target.value})} /></div>
            </div>

            <h3 style={{ marginTop: '1.5rem', marginBottom: '0.5rem', fontSize: '1rem' }}>Collection Party (For Print)</h3>
            <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr 1fr', gap: '0.5rem' }}>
              <div className="form-group"><label>ID Type</label><input className="input-field" value={dispatchData.collection_party_id_type} onChange={e => setDispatchData({...dispatchData, collection_party_id_type: e.target.value})} /></div>
              <div className="form-group"><label>ID No</label><input className="input-field" value={dispatchData.collection_party_id_no} onChange={e => setDispatchData({...dispatchData, collection_party_id_no: e.target.value})} /></div>
              <div className="form-group"><label>Contact No</label><input className="input-field" value={dispatchData.collection_party_contact_no} onChange={e => setDispatchData({...dispatchData, collection_party_contact_no: e.target.value})} /></div>
            </div>
            <div style={{ display: 'flex', gap: '1rem', marginTop: '1.5rem', justifyContent: 'flex-end' }}>
              <button className="btn btn-outline" onClick={() => setShowDispatchModal(null)}>Cancel</button>
              <button className="btn btn-primary" onClick={handleDispatchSubmit}>Generate Gate Pass</button>
            </div>
          </div>
        </div>
      )}

    {/* Custom Global Dialog */}
      {customDialog.isOpen && (
        <div className="modal-backdrop">
          <div className="glass-card" style={{ width: '400px', background: 'var(--bg-secondary)', zIndex: 1000 }}>
            <h2 style={{ color: customDialog.title === 'Error' ? 'var(--danger)' : 'var(--info)', marginBottom: '1rem' }}>{customDialog.title}</h2>
            <p>{customDialog.message}</p>
            {customDialog.type === 'prompt' && (
              <div className="form-group" style={{ marginTop: '1rem' }}>
                <input 
                  className="input-field" 
                  autoFocus
                  value={customDialog.inputValue || ''} 
                  onChange={(e) => setCustomDialog(prev => ({ ...prev, inputValue: e.target.value }))} 
                />
              </div>
            )}
            <div style={{ display: 'flex', gap: '1rem', marginTop: '1.5rem', justifyContent: 'flex-end' }}>
              {(customDialog.type === 'confirm' || customDialog.type === 'prompt') && (
                <button className="btn btn-outline" onClick={customDialog.onCancel}>Cancel</button>
              )}
              <button 
                className="btn btn-primary" 
                onClick={() => customDialog.onConfirm && customDialog.onConfirm(customDialog.inputValue)}
              >
                OK
              </button>
            </div>
          </div>
        </div>
      )}

    </div>
  );
};

export default OperationsDashboard;
