import React, { useEffect, useState } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import api from '../services/api';

const DemandForm = () => {
  const { id } = useParams();
  const navigate = useNavigate();
  const [demand, setDemand] = useState({
    requesting_unit_id: '11111111-1111-1111-1111-11111111111a', 
    issuing_depot_id: '22222222-2222-2222-2222-22222222222a', 
    precedence: 'Routine',
    type_of_issue: 'LP ESG',
    authority: 'Initial Scaling',
    unit_name: '15 JAK LI',
    brigade: 'X Brigade',
    items: [] as any[]
  });
  const [status, setStatus] = useState('Draft');

  const inventoryItems: Record<string, any> = {
    "MTRL-01": { id: "a0000000-0000-0000-0000-000000000001", desc: "Boots, Combat", au: "Prs", condition: "Serviceable", type_of_issue: "Life Cycle Clothing", auth: "AHQ Order", part_no: "MTRL-01" },
    "MTRL-02": { id: "a0000000-0000-0000-0000-000000000002", desc: "Combat Dress", au: "Nos", condition: "Serviceable", type_of_issue: "Life Cycle Clothing", auth: "AHQ Order", part_no: "MTRL-02" },
    "MTRL-03": { id: "a0000000-0000-0000-0000-000000000003", desc: "Sleeping Bag", au: "Nos", condition: "Serviceable", type_of_issue: "Life Cycle Clothing", auth: "Initial Scaling", part_no: "MTRL-03" },
    "MTRL-04": { id: "a0000000-0000-0000-0000-000000000004", desc: "Rucksack", au: "Nos", condition: "Serviceable", type_of_issue: "Life Cycle Clothing", auth: "Initial Scaling", part_no: "MTRL-04" },
    "MTRL-05": { id: "a0000000-0000-0000-0000-000000000005", desc: "Helmet, Ballistic", au: "Nos", condition: "Serviceable", type_of_issue: "Unit Local Purchase", auth: "Command Release Order", part_no: "MTRL-05" },
    "MTRL-06": { id: "a0000000-0000-0000-0000-000000000006", desc: "Jacket, Extreme Cold Weather", au: "Nos", condition: "Serviceable", type_of_issue: "Life Cycle Clothing", auth: "AHQ Order", part_no: "MTRL-06" },
    "MTRL-07": { id: "a0000000-0000-0000-0000-000000000007", desc: "Gloves, Woolen", au: "Prs", condition: "Serviceable", type_of_issue: "Life Cycle Clothing", auth: "AHQ Order", part_no: "MTRL-07" },
    "MTRL-08": { id: "a0000000-0000-0000-0000-000000000008", desc: "Socks, Worsted", au: "Prs", condition: "Serviceable", type_of_issue: "Life Cycle Clothing", auth: "AHQ Order", part_no: "MTRL-08" },
    "MTRL-09": { id: "a0000000-0000-0000-0000-000000000009", desc: "Belt, Web", au: "Nos", condition: "Serviceable", type_of_issue: "Life Cycle Clothing", auth: "Initial Scaling", part_no: "MTRL-09" },
    "MTRL-10": { id: "a0000000-0000-0000-0000-00000000010", desc: "Cap, FS", au: "Nos", condition: "Serviceable", type_of_issue: "Life Cycle Clothing", auth: "Initial Scaling", part_no: "MTRL-10" },
  };

  const getBrigadeForUnit = (unit: string) => {
    const u = unit.toLowerCase();
    if (u.includes('jak li')) return 'X Brigade';
    if (u.includes('rajput')) return 'Y Brigade';
    if (u.includes('dogra')) return 'Z Brigade';
    return '';
  };

  useEffect(() => {
    if (id) {
      api.get(`/demands/${id}`).then(res => {
        // When fetching, mapping material_id to mtrl_input
        const fetchedDemand = res.data;
        if (!fetchedDemand.unit_name) fetchedDemand.unit_name = '15 JAK LI';
        if (!fetchedDemand.brigade) fetchedDemand.brigade = getBrigadeForUnit(fetchedDemand.unit_name);
        
        fetchedDemand.items = fetchedDemand.items.map((item: any) => {
           const foundKey = Object.keys(inventoryItems).find(k => inventoryItems[k].id === item.material_id);
           item.mtrl_input = foundKey || item.material_id;
           if (foundKey) {
             item.description = inventoryItems[foundKey].desc;
             item.au = inventoryItems[foundKey].au;
           }
           return item;
        });

        setDemand(fetchedDemand);
        setStatus(res.data.status);
      });
    } else {
      addItem();
    }
  }, [id]);

  const addItem = () => {
    const generatedUuid = typeof crypto !== 'undefined' && crypto.randomUUID ? crypto.randomUUID() : '33333333-3333-3333-3333-333333333333';
    setDemand({ 
      ...demand, 
      items: [
        ...demand.items, 
        { 
          material_id: generatedUuid, 
          mtrl_input: '',
          description: '',
          au: 'Nos',
          quantity_demanded: 1, 
          part_no: '', 
          condition: 'Serviceable',
          precedence: 'Routine',
          type_of_issue: 'LP ESG',
          authority: ''
        }
      ] 
    });
  };

  const updateItem = (index: number, field: string, value: any) => {
    const newItems = [...demand.items];
    newItems[index][field] = value;
    setDemand({ ...demand, items: newItems });
  };

  const updateMaterial = (index: number, mtrl_input: string) => {
    const newItems = [...demand.items];
    newItems[index].mtrl_input = mtrl_input;
    
    if (inventoryItems[mtrl_input]) {
      const inv = inventoryItems[mtrl_input];
      newItems[index].material_id = inv.id;
      newItems[index].description = inv.desc;
      newItems[index].au = inv.au;
      newItems[index].condition = inv.condition;
      newItems[index].type_of_issue = inv.type_of_issue;
      newItems[index].authority = inv.auth;
      newItems[index].part_no = inv.part_no;
    } else {
      newItems[index].material_id = typeof crypto !== 'undefined' && crypto.randomUUID ? crypto.randomUUID() : '33333333-3333-3333-3333-33333333333a';
    }
    setDemand({ ...demand, items: newItems });
  };

  const handleUnitChange = (unit_name: string) => {
    const brigade = getBrigadeForUnit(unit_name);
    setDemand({ ...demand, unit_name, brigade });
  };

  const removeItem = (index: number) => {
    const newItems = [...demand.items];
    newItems.splice(index, 1);
    setDemand({ ...demand, items: newItems });
  };

  const handleSave = async () => {
    const cleanedDemand = { ...demand };
    cleanedDemand.items = cleanedDemand.items.map(item => {
      if (!item.material_id || item.material_id.trim() === '') {
        item.material_id = typeof crypto !== 'undefined' && crypto.randomUUID ? crypto.randomUUID() : '33333333-3333-3333-3333-33333333333a';
      }
      return item;
    });

    try {
      if (id) {
        await api.put(`/demands/${id}`, cleanedDemand);
        alert("Draft saved!");
      } else {
        const res = await api.post('/demands/', cleanedDemand);
        navigate(`/edit/${res.data.id}`);
      }
    } catch (e: any) {
      alert("Failed to save draft.");
    }
  };

  const handleSubmit = async () => {
    if (!id) return;
    try {
      await handleSave();
      await api.post(`/demands/${id}/submit`);
      navigate('/');
    } catch (e: any) {
      alert("Submission failed.");
    }
  };

  const readOnly = status !== 'Draft';

  return (
    <div style={{ maxWidth: '100%', overflowX: 'auto' }}>
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '1rem' }}>
        <div>
          <h1 style={{ marginBottom: '0.25rem' }}>{id ? `Demand: ${status}` : 'Create New Demand'}</h1>
          {readOnly && <span className="badge badge-submitted">Read-Only (Submitted)</span>}
        </div>
        <div style={{ display: 'flex', gap: '0.5rem' }}>
          <button onClick={addItem} disabled={readOnly} className="btn btn-outline">+ Add Row</button>
          <button onClick={handleSave} disabled={readOnly} className="btn btn-outline">Save Draft</button>
          {id && <button onClick={handleSubmit} disabled={readOnly} className="btn btn-primary">Submit Demand</button>}
        </div>
      </div>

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
      <datalist id="station-list">
        <option value="Jammu Tawi" />
        <option value="Pathankot" />
        <option value="Udhampur" />
      </datalist>
      <datalist id="au-list">
        <option value="Nos" />
        <option value="Prs" />
        <option value="Kgs" />
        <option value="Ltrs" />
        <option value="Mtrs" />
      </datalist>
      <datalist id="auth-list">
        <option value="Initial Scaling" />
        <option value="AHQ Order" />
        <option value="Command Release Order" />
      </datalist>
      
      {/* Material Autofill Datalist */}
      <datalist id="material-list">
        {Object.keys(inventoryItems).map(key => (
          <option key={key} value={key}>{inventoryItems[key].desc}</option>
        ))}
      </datalist>

      <div className="glass-card" style={{ padding: '0', overflowX: 'auto' }}>
        <table className="data-table" style={{ whiteSpace: 'nowrap', minWidth: '1500px' }}>
          <thead>
            <tr>
              <th>Unit Name</th>
              <th>Brigade</th>
              <th>Issuing Depot</th>
              <th>Nearest Railway Station</th>
              <th>Mtrl No</th>
              <th>Description</th>
              <th>A/U</th>
              <th>Demanded Qty</th>
              <th>Condition</th>
              <th>Precedence</th>
              <th>Type of Issue</th>
              <th>Scale Reference</th>
              <th>Special Instrs</th>
              <th>Validity</th>
              <th>Section</th>
              <th>Part No</th>
              <th>Applicability</th>
              <th>Actions</th>
            </tr>
          </thead>
          <tbody>
            {demand.items.length === 0 && (
              <tr><td colSpan={19} style={{ textAlign: 'center' }}>No items in demand.</td></tr>
            )}
            {demand.items.map((item, idx) => (
              <tr key={idx}>
                {/* Demand Level Fields mapped per row visually but modifying global demand state */}
                <td>
                  <input className="input-field" disabled={readOnly} value={demand.unit_name} onChange={e => handleUnitChange(e.target.value)} list="unit-list" style={{ width: '120px' }} />
                </td>
                <td>
                  <input className="input-field" disabled value={demand.brigade} style={{ width: '100px' }} />
                </td>
                <td>
                  <input className="input-field" disabled={readOnly} defaultValue="Central Depot" list="depot-list" style={{ width: '120px' }} />
                </td>
                <td>
                  <input className="input-field" disabled={readOnly} defaultValue="Jammu Tawi" list="station-list" style={{ width: '150px' }} />
                </td>
                
                {/* Item Level Fields */}
                <td>
                  <input className="input-field" disabled={readOnly} list="material-list" value={item.mtrl_input || ''} onChange={e => updateMaterial(idx, e.target.value)} style={{ width: '150px' }} placeholder="Type MTRL-01..." />
                </td>
                <td>
                  <input className="input-field" disabled value={item.description || ''} placeholder="Description" style={{ width: '150px' }} />
                </td>
                <td>
                  <input className="input-field" disabled={readOnly} value={item.au || 'Nos'} onChange={e => updateItem(idx, 'au', e.target.value)} list="au-list" style={{ width: '80px' }} />
                </td>
                <td>
                  <input type="number" min="1" className="input-field" disabled={readOnly} value={item.quantity_demanded} onChange={e => updateItem(idx, 'quantity_demanded', parseInt(e.target.value))} style={{ width: '80px' }} />
                </td>
                <td>
                  <select className="input-field" disabled={readOnly} value={item.condition || 'Serviceable'} onChange={e => updateItem(idx, 'condition', e.target.value)} style={{ width: '150px' }}>
                    <option>Serviceable</option>
                    <option>Part Worn Serviceable</option>
                    <option>Repairable</option>
                    <option>Unserviceable</option>
                  </select>
                </td>

                <td>
                  <select className="input-field" disabled={readOnly} value={item.precedence || 'Routine'} onChange={e => updateItem(idx, 'precedence', e.target.value)} style={{ width: '130px' }}>
                    <option>Routine</option>
                    <option>Priority</option>
                    <option>Op-Immediate</option>
                  </select>
                </td>
                <td>
                  <select className="input-field" disabled={readOnly} value={item.type_of_issue || 'LP ESG'} onChange={e => updateItem(idx, 'type_of_issue', e.target.value)} style={{ width: '180px' }}>
                    <option>LP ESG</option>
                    <option>Life Cycle Clothing</option>
                    <option>Medium Repair</option>
                    <option>Unit Local Purchase</option>
                    <option>UN Mission</option>
                  </select>
                </td>
                <td>
                  <input className="input-field" disabled={readOnly} value={item.authority || ''} onChange={e => updateItem(idx, 'authority', e.target.value)} style={{ width: '140px' }} list="auth-list" />
                </td>
                <td>
                  <input className="input-field" disabled={readOnly} defaultValue="None" style={{ width: '120px' }} />
                </td>
                <td>
                  <input className="input-field" disabled={readOnly} defaultValue="" placeholder="Validity" style={{ width: '120px' }} />
                </td>
                <td>
                  <input className="input-field" disabled={readOnly} defaultValue="" placeholder="Section" style={{ width: '120px' }} />
                </td>
                <td>
                  <input className="input-field" disabled={readOnly} value={item.part_no || ''} onChange={e => updateItem(idx, 'part_no', e.target.value)} style={{ width: '100px' }} />
                </td>
                <td>
                  <input className="input-field" disabled={readOnly} defaultValue="" placeholder="Applicability" style={{ width: '120px' }} />
                </td>
                <td>
                  <button className="btn btn-danger" onClick={() => removeItem(idx)} disabled={readOnly} style={{ padding: '0.25rem 0.5rem', fontSize: '0.75rem' }}>X</button>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
};

export default DemandForm;
