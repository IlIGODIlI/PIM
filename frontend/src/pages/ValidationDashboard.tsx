import React, { useEffect, useState, useMemo } from 'react';
import { createPortal } from 'react-dom';
import api from '../services/api';

const inventoryItems: Record<string, any> = {
  "a0000000-0000-0000-0000-000000000001": { desc: "Boots, Combat", au: "Prs", part_no: "MTRL-01" },
  "a0000000-0000-0000-0000-000000000002": { desc: "Combat Dress", au: "Nos", part_no: "MTRL-02" },
  "a0000000-0000-0000-0000-000000000003": { desc: "Sleeping Bag", au: "Nos", part_no: "MTRL-03" },
  "a0000000-0000-0000-0000-000000000004": { desc: "Rucksack", au: "Nos", part_no: "MTRL-04" },
  "a0000000-0000-0000-0000-000000000005": { desc: "Helmet, Ballistic", au: "Nos", part_no: "MTRL-05" },
  "a0000000-0000-0000-0000-000000000006": { desc: "Jacket, Extreme Cold Weather", au: "Nos", part_no: "MTRL-06" },
  "a0000000-0000-0000-0000-000000000007": { desc: "Gloves, Woolen", au: "Prs", part_no: "MTRL-07" },
  "a0000000-0000-0000-0000-000000000008": { desc: "Socks, Worsted", au: "Prs", part_no: "MTRL-08" },
  "a0000000-0000-0000-0000-000000000009": { desc: "Belt, Web", au: "Nos", part_no: "MTRL-09" },
  "a0000000-0000-0000-0000-000000000010": { desc: "Cap, FS", au: "Nos", part_no: "MTRL-10" },
};

const ValidationDashboard = () => {
  const [demands, setDemands] = useState<any[]>([]);
  const [viewDemand, setViewDemand] = useState<any>(null);
  const [notes, setNotes] = useState('');
  
  // Filters
  const [filterDepot, setFilterDepot] = useState('');
  const [filterUnitName, setFilterUnitName] = useState('');
  const [filterMaterial, setFilterMaterial] = useState('');
  const [filterBrigade, setFilterBrigade] = useState('');

  const getUnitForBrigade = (brigade: string) => {
    if (!brigade) return '15 JAK LI';
    if (brigade === 'X Brigade') return '15 JAK LI';
    if (brigade === 'Y Brigade') return '5 Rajput';
    if (brigade === 'Z Brigade') return '9 Dogra';
    return '15 JAK LI';
  };

  useEffect(() => {
    fetchDemands();
  }, []);

  const fetchDemands = async () => {
    const res = await api.get('/demands/');
    setDemands(res.data.filter((d: any) => d.status === 'Submitted'));
  };

  const handleAction = async (id: string, action: 'approve' | 'reject') => {
    try {
      await api.post(`/demands/${id}/${action}`, { notes });
      setViewDemand(null);
      setNotes('');
      fetchDemands();
    } catch (e) {
      alert("Action failed. Check console for details.");
    }
  };

  const openView = async (demand: any) => {
    setViewDemand({ ...demand, timeline: null });
    try {
      const resp = await api.get(`/audit/timeline/${demand.id}`);
      setViewDemand((prev: any) => ({ ...prev, timeline: resp.data }));
    } catch (e) {
      console.error("Failed to load timeline", e);
      setViewDemand((prev: any) => ({ ...prev, timeline: [] }));
    }
  };

  const getDepotName = (depotId: string) => {
    if (!depotId) return 'Central Depot';
    if (depotId.includes('33333333')) return 'Northern Depot';
    if (depotId.includes('44444444')) return 'Eastern Depot';
    return 'Central Depot';
  };

  const filteredDemands = useMemo(() => {
    return demands.filter(d => {
      const depotName = getDepotName(d.issuing_depot_id);
      const matchDepot = !filterDepot || depotName.toLowerCase().includes(filterDepot.toLowerCase());
      
      const matchBrigade = !filterBrigade || (d.brigade && d.brigade.toLowerCase().includes(filterBrigade.toLowerCase()));
      
      const unitName = getUnitForBrigade(d.brigade);
      const matchUnit = !filterUnitName || unitName.toLowerCase().includes(filterUnitName.toLowerCase());
      
      const matchMaterial = !filterMaterial || d.items?.some((item: any) => {
        const inv = inventoryItems[item.material_id];
        if (inv) {
          return inv.desc.toLowerCase().includes(filterMaterial.toLowerCase()) || 
                 inv.part_no.toLowerCase().includes(filterMaterial.toLowerCase());
        }
        return item.material_id?.includes(filterMaterial);
      });

      return matchDepot && matchBrigade && matchUnit && matchMaterial;
    });
  }, [demands, filterDepot, filterMaterial, filterBrigade, filterUnitName]);

  return (
    <div>
      <div style={{ marginBottom: '2rem' }}>
        <h1>Control Officer Validation</h1>
        <p style={{ color: 'var(--text-secondary)' }}>Review and approve submitted material demands.</p>
      </div>

      {/* Datalists for Autofill */}
      <datalist id="unit-list">
        <option value="15 JAK LI" />
        <option value="5 Rajput" />
        <option value="9 Dogra" />
      </datalist>
      <datalist id="depot-list">
        <option value="Central Depot" />
        <option value="Northern Depot" />
        <option value="Eastern Depot" />
      </datalist>
      <datalist id="brigade-list">
        <option value="X Brigade" />
        <option value="Y Brigade" />
        <option value="Z Brigade" />
      </datalist>
      <datalist id="material-list-co">
        {filterMaterial.length > 0 && Object.keys(inventoryItems).map(key => {
          const inv = inventoryItems[key];
          const search = filterMaterial.toLowerCase();
          if (inv.desc.toLowerCase().includes(search) || inv.part_no.toLowerCase().includes(search)) {
            return (
              <React.Fragment key={key}>
                <option value={inv.desc} />
                <option value={inv.part_no} />
              </React.Fragment>
            );
          }
          return null;
        })}
      </datalist>

      <div className="glass-card" style={{ marginBottom: '2rem', padding: '1rem' }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: '1rem', flexWrap: 'nowrap' }}>
          <h3 style={{ margin: 0, whiteSpace: 'nowrap' }}>Filters:</h3>
          <input 
            className="input-field" 
            placeholder="Filter by Unit Name..." 
            list="unit-list"
            value={filterUnitName} 
            onChange={e => setFilterUnitName(e.target.value)} 
            style={{ flex: 1 }}
          />
          <input 
            className="input-field" 
            placeholder="Filter by Issuing Depot..." 
            list="depot-list"
            value={filterDepot} 
            onChange={e => setFilterDepot(e.target.value)} 
            style={{ flex: 1 }}
          />
          <input 
            className="input-field" 
            placeholder="Filter by Brigade..." 
            list="brigade-list"
            value={filterBrigade} 
            onChange={e => setFilterBrigade(e.target.value)} 
            style={{ flex: 1 }}
          />
          <input 
            className="input-field" 
            placeholder="Filter by Material..." 
            list="material-list-co"
            value={filterMaterial} 
            onChange={e => setFilterMaterial(e.target.value)} 
            style={{ flex: 1 }}
          />
        </div>
      </div>

      <div className="glass-card">
        <table className="data-table">
          <thead>
            <tr>
              <th>Demand Number</th>
              <th>Unit Name</th>
              <th>Brigade</th>
              <th>Status</th>
              <th>Date</th>
              <th>Actions</th>
            </tr>
          </thead>
          <tbody>
            {filteredDemands.length === 0 && (
              <tr><td colSpan={6} style={{ textAlign: 'center', padding: '2rem' }}>No pending demands match the filters.</td></tr>
            )}
            {filteredDemands.map(d => (
              <tr key={d.id}>
                <td><strong>{d.demand_number}</strong></td>
                <td>{getUnitForBrigade(d.brigade)}</td>
                <td>{d.brigade || '-'}</td>
                <td><span className="badge badge-submitted">{d.status}</span></td>
                <td>{new Date(d.demand_date).toLocaleDateString()}</td>
                <td style={{ display: 'flex', gap: '0.5rem' }}>
                  <button onClick={() => openView(d)} className="btn btn-outline" style={{ borderColor: 'var(--primary)', color: 'var(--primary)' }}>
                    View
                  </button>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>

      {/* View/Action Modal */}
      {viewDemand && createPortal(
        <div className="modal-backdrop">
          <div className="glass-card" style={{ width: '95vw', maxWidth: '1600px', minHeight: '80vh', background: 'var(--bg-secondary)', padding: '2.5rem' }}>
            <div style={{ display: 'flex', flexDirection: 'column', gap: '2rem', flex: 1 }}>
              <div>
                <h2>Demand: {viewDemand.demand_number}</h2>
                <div style={{ margin: '1rem 0' }}>
                  <strong>Status:</strong> <span className={`badge badge-${viewDemand.status.toLowerCase()}`}>{viewDemand.status}</span>
                  <strong style={{ marginLeft: '2rem' }}>Brigade:</strong> {viewDemand.brigade || '-'}
                </div>
                
                <h3>Requested Items</h3>
                <div style={{ overflowX: 'auto' }}>
                  <table className="data-table" style={{ whiteSpace: 'nowrap' }}>
                    <thead>
                      <tr>
                        <th>Issuing Depot ID</th>
                        <th>Mtrl No</th>
                        <th>Description</th>
                        <th>A/U</th>
                        <th>Demanded Qty</th>
                        <th>Condition</th>
                        <th>Precedence</th>
                        <th>Type of Issue</th>
                        <th>Authority</th>
                        <th>Part No</th>
                        <th>Authorized Qty</th>
                      </tr>
                    </thead>
                    <tbody>
                      {viewDemand.items?.map((item: any) => {
                        const inv = inventoryItems[item.material_id] || {};
                        return (
                          <tr key={item.id}>
                            <td>{viewDemand.issuing_depot_id?.substring(0, 8)}...</td>
                            <td>{item.material_id || '-'}</td>
                            <td>{inv.desc || 'Unknown Item'}</td>
                            <td>{inv.au || 'Nos'}</td>
                            <td>{item.quantity_demanded}</td>
                            <td>{item.condition || 'Serviceable'}</td>
                            <td>{item.precedence || 'Routine'}</td>
                            <td>{item.type_of_issue || 'LP ESG'}</td>
                            <td>{item.authority || '-'}</td>
                            <td>{inv.part_no || '-'}</td>
                            <td>{item.quantity_authorized ?? 'Pending'}</td>
                          </tr>
                        );
                      })}
                    </tbody>
                  </table>
                </div>
              </div>
              
              {/* Timeline Panel */}
              <div style={{ borderTop: '1px solid rgba(0,0,0,0.1)', paddingTop: '1.5rem' }}>
                <h3>Workflow Timeline</h3>
                {viewDemand.timeline ? (
                  <div style={{ display: 'flex', gap: '1rem', marginTop: '1rem', overflowX: 'auto', paddingBottom: '1rem' }}>
                    {viewDemand.timeline.map((event: any, idx: number) => (
                      <div key={idx} style={{ flexShrink: 0, padding: '1rem', background: '#f2f2f2', borderRadius: '4px', borderTop: '3px solid var(--accent)' }}>
                        <div style={{ fontSize: '0.8rem', color: 'var(--text-secondary)' }}>{new Date(event.timestamp).toLocaleString()}</div>
                        <div style={{ fontWeight: 'bold' }}>{event.action}</div>
                      </div>
                    ))}
                  </div>
                ) : (
                  <p style={{ color: 'var(--text-secondary)' }}>Loading timeline...</p>
                )}
              </div>
            </div>

            {viewDemand.status === 'Submitted' && (
              <div style={{ marginTop: '2rem', borderTop: '1px solid rgba(0,0,0,0.1)', paddingTop: '1rem' }}>
                <div className="form-group">
                  <label>Control Officer Notes (Mandatory for Rejection)</label>
                  <textarea 
                    className="input-field" 
                    rows={6} 
                    value={notes}
                    onChange={e => setNotes(e.target.value)}
                    placeholder="Enter justification..."
                  ></textarea>
                </div>
                <div style={{ display: 'flex', gap: '1rem', justifyContent: 'flex-end', marginTop: '1rem' }}>
                  <button className="btn btn-outline" onClick={() => setViewDemand(null)}>Close</button>
                  <button className="btn btn-outline" onClick={() => window.open(`http://127.0.0.1:8000/demands/${viewDemand.id}/pdf`, '_blank')}>Print PDF</button>
                  <button className="btn btn-outline" style={{ borderColor: 'var(--danger)', color: 'var(--danger)' }} onClick={() => handleAction(viewDemand.id, 'reject')}>Reject</button>
                  <button className="btn btn-primary" onClick={() => handleAction(viewDemand.id, 'approve')}>Approve</button>
                </div>
              </div>
            )}
            
            {viewDemand.status !== 'Submitted' && (
              <div style={{ display: 'flex', justifyContent: 'flex-end', marginTop: '2rem', gap: '1rem' }}>
                <button className="btn btn-outline" onClick={() => window.open(`http://127.0.0.1:8000/demands/${viewDemand.id}/pdf`, '_blank')}>Print PDF</button>
                <button className="btn btn-outline" onClick={() => setViewDemand(null)}>Close</button>
              </div>
            )}
          </div>
        </div>,
        document.body
      )}
    </div>
  );
};

export default ValidationDashboard;
