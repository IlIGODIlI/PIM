// Demo reference data. It must match backend/seed.py. Every name is fictional.

export const UNITS = [
  { id: '11111111-1111-1111-1111-11111111111a', name: 'Alpha Unit', brigade: 'X Brigade', station: 'Northgate' },
  { id: '11111111-1111-1111-1111-11111111111b', name: 'Bravo Unit', brigade: 'Y Brigade', station: 'Easton' },
  { id: '11111111-1111-1111-1111-11111111111c', name: 'Charlie Unit', brigade: 'Z Brigade', station: 'Westfield' },
];

export const DEPOTS = [
  { id: '22222222-2222-2222-2222-22222222222a', name: 'Central Depot' },
  { id: '33333333-3333-3333-3333-33333333333a', name: 'Northern Depot' },
  { id: '44444444-4444-4444-4444-44444444444a', name: 'Eastern Depot' },
];

const NAMES: [string, string][] = [
  ['Boots', 'Prs'], ['Uniform', 'Nos'], ['Sleeping bag', 'Nos'], ['Rucksack', 'Nos'], ['Helmet', 'Nos'],
  ['Winter jacket', 'Nos'], ['Gloves', 'Prs'], ['Socks', 'Prs'], ['Belt', 'Nos'], ['Cap', 'Nos'],
];

export const MATERIALS = NAMES.map(([desc, au], i) => {
  const number = String(i + 1);
  return {
    id: `a0000000-0000-0000-0000-${number.padStart(12, '0')}`,
    part_no: `MTRL-${number.padStart(2, '0')}`,
    desc,
    au,
    condition: 'Serviceable',
    type_of_issue: 'Standard',
    auth: 'Initial Scaling',
  };
});

export const materialsById: Record<string, any> = Object.fromEntries(MATERIALS.map(m => [m.id, m]));
export const materialsByPartNo: Record<string, any> = Object.fromEntries(MATERIALS.map(m => [m.part_no, m]));

export const unitName = (id: string) => UNITS.find(u => u.id === id)?.name ?? 'Unknown unit';
export const depotName = (id: string) => DEPOTS.find(d => d.id === id)?.name ?? 'Unknown depot';
