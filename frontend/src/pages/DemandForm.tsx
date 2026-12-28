import { useEffect, useState } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import api, { errorMessage } from '../services/api';
import { DEPOTS, MATERIALS, UNITS, materialsById, materialsByPartNo, unitName } from '../data';

const DemandForm = () => {
  const { id } = useParams();
  const navigate = useNavigate();
  const [demand, setDemand] = useState({
    requesting_unit_id: UNITS[0].id, 
    issuing_depot_id: DEPOTS[0].id, 
    precedence: 'Routine',
    type_of_issue: 'LP ESG',
    authority: 'Initial Scaling',
    unit_name: UNITS[0].name,
    brigade: 'X Brigade',
    items: [] as any[]
  });
  const [status, setStatus] = useState('Draft');

  
  useEffect(() => {
    if (id) {
      api.get(`/demands/${id}`).then(res => {
        // When fetching, mapping material_id to mtrl_input
        const fetchedDemand = res.data;
        fetchedDemand.unit_name = unitName(fetchedDemand.requesting_unit_id);
        
        fetchedDemand.items = fetchedDemand.items.map((item: any) => {
           const known = materialsById[item.material_id];
           item.mtrl_input = known?.part_no ?? '';
           item.description = known?.desc ?? 'Unknown item';
           item.au = known?.au ?? 'Nos';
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
    setDemand({ 
      ...demand, 
      items: [
        ...demand.items, 
        { 
          material_id: '', 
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
    
    const inv = materialsByPartNo[mtrl_input];
    if (inv) {
      newItems[index].material_id = inv.id;
      newItems[index].description = inv.desc;
      newItems[index].au = inv.au;
      newItems[index].condition = inv.condition;
      newItems[index].type_of_issue = inv.type_of_issue;
      newItems[index].authority = inv.auth;
      newItems[index].part_no = inv.part_no;
    } else {
      newItems[index].material_id = '';
      newItems[index].description = '';
    }
    setDemand({ ...demand, items: newItems });
  };

  const handleUnitChange = (unitId: string) => {
    const unit = UNITS.find(u => u.id === unitId)!;
    setDemand({ ...demand, requesting_unit_id: unit.id, unit_name: unit.name, brigade: unit.brigade });
  };

  const removeItem = (index: number) => {
    const newItems = [...demand.items];
    newItems.splice(index, 1);
    setDemand({ ...demand, items: newItems });
  };

  /** Returns whether it worked, so a failed save is never followed by a submit. */
  const save = async (): Promise<boolean> => {
    if (demand.items.some(item => !item.material_id || !(item.quantity_demanded > 0))) {
      alert('Pick a listed material and a quantity above zero for every row.');
      return false;
    }
    const body = {
      requesting_unit_id: demand.requesting_unit_id,
      issuing_depot_id: demand.issuing_depot_id,
      brigade: demand.brigade,
      items: demand.items.map(item => ({
        material_id: item.material_id,
        quantity_demanded: item.quantity_demanded,
        part_no: item.part_no,
        condition: item.condition,
        precedence: item.precedence,
        type_of_issue: item.type_of_issue,
        authority: item.authority,
      })),
    };
    try {
      if (id) {
        await api.put(`/demands/${id}`, body);
      } else {
        const res = await api.post('/demands/', body);
        navigate(`/edit/${res.data.id}`);
      }
      return true;
    } catch (e) {
      alert(errorMessage(e, 'Failed to save draft.'));
      return false;
    }
  };

  const handleSave = async () => {
    if (await save() && id) alert('Draft saved!');
  };

  const handleSubmit = async () => {
    if (!id || !(await save())) return;
    try {
      await api.post(`/demands/${id}/submit`);
      navigate('/');
    } catch (e) {
      alert(errorMessage(e, 'Submission failed.'));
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

      <datalist id="au-list">
        <option value="Nos" />
        <option value="Prs" />
        <option value="Kgs" />
        <option value="Ltrs" />
        <option value="Mtrs" />
      </datalist>
      <datalist id="auth-list">
        <option value="Initial Scaling" />
        <option value="Head Office Order" />
        <option value="Command Release Order" />
      </datalist>
      
      {/* Material Autofill Datalist */}
      <datalist id="material-list">
        {MATERIALS.map(m => <option key={m.id} value={m.part_no}>{m.desc}</option>)}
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
                  <select className="input-field" disabled={readOnly} value={demand.requesting_unit_id} onChange={e => handleUnitChange(e.target.value)} style={{ width: '140px' }}>
                    {UNITS.map(u => <option key={u.id} value={u.id}>{u.name}</option>)}
                  </select>
                </td>
                <td>
                  <input className="input-field" disabled value={demand.brigade} style={{ width: '100px' }} />
                </td>
                <td>
                  <select className="input-field" disabled={readOnly} value={demand.issuing_depot_id} onChange={e => setDemand({ ...demand, issuing_depot_id: e.target.value })} style={{ width: '150px' }}>
                    {DEPOTS.map(d => <option key={d.id} value={d.id}>{d.name}</option>)}
                  </select>
                </td>
                <td>
                  <input className="input-field" disabled value={UNITS.find(u => u.id === demand.requesting_unit_id)?.station ?? ''} style={{ width: '150px' }} />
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
