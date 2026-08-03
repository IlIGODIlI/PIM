import { useState, useEffect, useMemo } from 'react';
import api from '../services/api';
import { BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer, CartesianGrid, Cell, PieChart, Pie } from 'recharts';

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

const COLORS = ['#0088FE', '#00C49F', '#FFBB28', '#FF8042', '#8b5cf6', '#ec4899', '#14b8a6', '#f59e0b', '#64748b', '#ef4444'];

export default function AnalyticsDashboard() {
  const [demands, setDemands] = useState<any[]>([]);
  const [searchTerm, setSearchTerm] = useState('');
  const [hoveredDemand, setHoveredDemand] = useState<any>(null);

  useEffect(() => {
    api.get('/demands').then(res => setDemands(res.data)).catch(console.error);
  }, []);

  const drafts = demands.filter(d => d.status === 'Draft');
  const pendingValidation = demands.filter(d => d.status === 'Submitted');
  const readyToPack = demands.filter(d => d.status === 'Vouchered');
  const dispatched = demands.filter(d => d.status === 'Dispatched');
  const completed = demands.filter(d => d.status === 'Completed');

  const chartData = [
    { name: 'Drafts', count: drafts.length, color: '#94a3b8' },
    { name: 'Pending Val', count: pendingValidation.length, color: '#f59e0b' },
    { name: 'Ready Pack', count: readyToPack.length, color: '#3b82f6' },
    { name: 'Dispatched', count: dispatched.length, color: '#10b981' },
    { name: 'Completed', count: completed.length, color: '#8b5cf6' },
  ];

  const filteredDemands = useMemo(() => {
    if (!searchTerm) return demands;
    const lower = searchTerm.toLowerCase();
    return demands.filter(d => 
      (d.demand_number && d.demand_number.toLowerCase().includes(lower)) ||
      (d.status && d.status.toLowerCase().includes(lower))
    );
  }, [demands, searchTerm]);

  const getPieData = (demand: any) => {
    if (!demand || !demand.items) return [];
    return demand.items.map((item: any) => {
      let inv = inventoryItems[item.material_id];
      if (!inv && item.material_id) {
        const normalized = item.material_id.replace(/-/g, '');
        const foundKey = Object.keys(inventoryItems).find(k => k.replace(/-/g, '') === normalized);
        if (foundKey) inv = inventoryItems[foundKey];
      }
      return {
        name: inv ? inv.desc : 'Custom Item',
        value: item.quantity_demanded
      };
    });
  };

  return (
    <div style={{ animation: 'fadeIn 0.5s ease-out' }}>
      <div style={{ marginBottom: '2rem', display: 'flex', justifyContent: 'space-between', alignItems: 'flex-end' }}>
        <div>
          <h1 style={{ margin: 0, fontSize: '2.5rem', color: '#2563eb', fontWeight: '800' }}>Analytics & Search</h1>
          <p style={{ color: 'var(--text-secondary)', marginTop: '0.5rem', fontSize: '1.1rem' }}>Real-time operational queues and system metrics</p>
        </div>
        <div style={{ width: '300px' }}>
          <input 
            type="text" 
            className="input-field" 
            placeholder="Search demands by number or status..." 
            value={searchTerm}
            onChange={e => setSearchTerm(e.target.value)}
            style={{ borderRadius: '24px', padding: '0.75rem 1.25rem' }}
          />
        </div>
      </div>

      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(200px, 1fr))', gap: '1.5rem', marginBottom: '2rem' }}>
        <div className="glass-card" style={{ background: 'linear-gradient(135deg, rgba(148, 163, 184, 0.1) 0%, rgba(148, 163, 184, 0.05) 100%)', borderLeft: '4px solid #64748b' }}>
          <h3 style={{ margin: '0 0 0.5rem 0', color: 'var(--text-secondary)', fontSize: '0.9rem', textTransform: 'uppercase', letterSpacing: '1px' }}>Drafts</h3>
          <div style={{ fontSize: '2.5rem', fontWeight: '800', color: '#475569' }}>{drafts.length}</div>
        </div>
        <div className="glass-card" style={{ background: 'linear-gradient(135deg, rgba(245, 158, 11, 0.1) 0%, rgba(245, 158, 11, 0.05) 100%)', borderLeft: '4px solid #f59e0b' }}>
          <h3 style={{ margin: '0 0 0.5rem 0', color: 'var(--text-secondary)', fontSize: '0.9rem', textTransform: 'uppercase', letterSpacing: '1px' }}>Pending Val</h3>
          <div style={{ fontSize: '2.5rem', fontWeight: '800', color: '#d97706' }}>{pendingValidation.length}</div>
        </div>
        <div className="glass-card" style={{ background: 'linear-gradient(135deg, rgba(59, 130, 246, 0.1) 0%, rgba(59, 130, 246, 0.05) 100%)', borderLeft: '4px solid #3b82f6' }}>
          <h3 style={{ margin: '0 0 0.5rem 0', color: 'var(--text-secondary)', fontSize: '0.9rem', textTransform: 'uppercase', letterSpacing: '1px' }}>Ready to Pack</h3>
          <div style={{ fontSize: '2.5rem', fontWeight: '800', color: '#2563eb' }}>{readyToPack.length}</div>
        </div>
        <div className="glass-card" style={{ background: 'linear-gradient(135deg, rgba(16, 185, 129, 0.1) 0%, rgba(16, 185, 129, 0.05) 100%)', borderLeft: '4px solid #10b981' }}>
          <h3 style={{ margin: '0 0 0.5rem 0', color: 'var(--text-secondary)', fontSize: '0.9rem', textTransform: 'uppercase', letterSpacing: '1px' }}>Dispatched</h3>
          <div style={{ fontSize: '2.5rem', fontWeight: '800', color: '#059669' }}>{dispatched.length}</div>
        </div>
        <div className="glass-card" style={{ background: 'linear-gradient(135deg, rgba(139, 92, 246, 0.1) 0%, rgba(139, 92, 246, 0.05) 100%)', borderLeft: '4px solid #8b5cf6' }}>
          <h3 style={{ margin: '0 0 0.5rem 0', color: 'var(--text-secondary)', fontSize: '0.9rem', textTransform: 'uppercase', letterSpacing: '1px' }}>Completed</h3>
          <div style={{ fontSize: '2.5rem', fontWeight: '800', color: '#7c3aed' }}>{completed.length}</div>
        </div>
      </div>

      <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '2rem' }}>
        <div className="glass-card" style={{ height: '400px', display: 'flex', flexDirection: 'column' }}>
          {hoveredDemand ? (
            <>
              <h3 style={{ marginBottom: '1.5rem', color: 'var(--text-primary)' }}>
                Materials Requested: {hoveredDemand.demand_number || 'Draft'}
              </h3>
              <div style={{ flex: 1 }}>
                {getPieData(hoveredDemand).length > 0 ? (
                  <ResponsiveContainer width="100%" height="100%">
                    <PieChart>
                      <Pie
                        data={getPieData(hoveredDemand)}
                        cx="50%"
                        cy="50%"
                        innerRadius={60}
                        outerRadius={100}
                        paddingAngle={5}
                        dataKey="value"
                        label={({ name, percent }) => `${name} (${((percent ?? 0) * 100).toFixed(0)}%)`}
                      >
                        {getPieData(hoveredDemand).map((_: any, index: number) => (
                          <Cell key={`cell-${index}`} fill={COLORS[index % COLORS.length]} />
                        ))}
                      </Pie>
                      <Tooltip 
                        contentStyle={{ backgroundColor: 'var(--bg-secondary)', border: '1px solid rgba(0,0,0,0.1)', borderRadius: '12px', boxShadow: '0 10px 25px rgba(0,0,0,0.1)' }} 
                      />
                    </PieChart>
                  </ResponsiveContainer>
                ) : (
                  <div style={{ display: 'flex', height: '100%', alignItems: 'center', justifyContent: 'center', color: 'var(--text-secondary)' }}>
                    No items in this demand.
                  </div>
                )}
              </div>
            </>
          ) : (
            <>
              <h3 style={{ marginBottom: '1.5rem', color: 'var(--text-primary)' }}>Pipeline Throughput</h3>
              <div style={{ flex: 1 }}>
                <ResponsiveContainer width="100%" height="100%">
                  <BarChart data={chartData} margin={{ top: 20, right: 30, left: -20, bottom: 5 }}>
                    <CartesianGrid strokeDasharray="3 3" stroke="rgba(0,0,0,0.1)" vertical={false} />
                    <XAxis dataKey="name" stroke="var(--text-secondary)" axisLine={false} tickLine={false} />
                    <YAxis stroke="var(--text-secondary)" axisLine={false} tickLine={false} />
                    <Tooltip 
                      cursor={{ fill: 'rgba(0,0,0,0.05)' }}
                      contentStyle={{ backgroundColor: 'var(--bg-secondary)', border: '1px solid rgba(0,0,0,0.1)', borderRadius: '12px', boxShadow: '0 10px 25px rgba(0,0,0,0.1)', color: 'var(--text-primary)' }} 
                    />
                    <Bar dataKey="count" radius={[6, 6, 0, 0]} barSize={40}>
                      {chartData.map((entry, index) => (
                        <Cell key={`cell-${index}`} fill={entry.color} />
                      ))}
                    </Bar>
                  </BarChart>
                </ResponsiveContainer>
              </div>
            </>
          )}
        </div>

        <div className="glass-card" style={{ height: '400px', display: 'flex', flexDirection: 'column' }}>
          <h3 style={{ marginBottom: '1.5rem', color: 'var(--text-primary)' }}>Demand Ledger</h3>
          <div style={{ overflowY: 'auto', flex: 1, paddingRight: '0.5rem' }}>
            <table className="data-table" style={{ width: '100%', borderCollapse: 'collapse' }}>
              <thead>
                <tr style={{ borderBottom: '1px solid rgba(0,0,0,0.1)', textAlign: 'left' }}>
                  <th style={{ padding: '0.75rem 0.5rem', color: 'var(--text-secondary)', fontWeight: '600' }}>Demand #</th>
                  <th style={{ padding: '0.75rem 0.5rem', color: 'var(--text-secondary)', fontWeight: '600' }}>Status</th>
                  <th style={{ padding: '0.75rem 0.5rem', color: 'var(--text-secondary)', fontWeight: '600' }}>Date</th>
                </tr>
              </thead>
              <tbody>
                {filteredDemands.length === 0 ? (
                  <tr><td colSpan={3} style={{ textAlign: 'center', padding: '2rem', color: 'var(--text-secondary)' }}>No demands found.</td></tr>
                ) : (
                  filteredDemands.map(d => (
                    <tr 
                      key={d.id} 
                      style={{ borderBottom: '1px solid rgba(0,0,0,0.05)', transition: 'background 0.2s', cursor: 'pointer' }} 
                      onMouseEnter={() => setHoveredDemand(d)}
                      onMouseLeave={() => setHoveredDemand(null)}
                    >
                      <td style={{ padding: '0.75rem 0.5rem', fontWeight: '600', color: 'var(--text-primary)' }}>{d.demand_number || 'Draft'}</td>
                      <td style={{ padding: '0.75rem 0.5rem' }}>
                        <span style={{ 
                          padding: '0.25rem 0.75rem', 
                          borderRadius: '999px', 
                          fontSize: '0.75rem', 
                          fontWeight: '600',
                          background: d.status === 'Dispatched' ? 'rgba(16, 185, 129, 0.1)' : d.status === 'Vouchered' ? 'rgba(59, 130, 246, 0.1)' : d.status === 'Submitted' ? 'rgba(245, 158, 11, 0.1)' : 'rgba(148, 163, 184, 0.1)',
                          color: d.status === 'Dispatched' ? '#059669' : d.status === 'Vouchered' ? '#2563eb' : d.status === 'Submitted' ? '#d97706' : '#475569'
                        }}>
                          {d.status}
                        </span>
                      </td>
                      <td style={{ padding: '0.75rem 0.5rem', color: 'var(--text-secondary)', fontSize: '0.9rem' }}>{d.demand_date ? new Date(d.demand_date).toLocaleDateString() : '-'}</td>
                    </tr>
                  ))
                )}
              </tbody>
            </table>
          </div>
        </div>
      </div>
    </div>
  );
}
