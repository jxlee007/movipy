const fs = require('fs');
const path = 'web_play/src/world/procedural_world_tracer.js';
let content = fs.readFileSync(path, 'utf8');

const exportToAdd = `
export const LANDMARK_RESERVATIONS = [
  { id: 'chowk',        x: 0,    z: 0,    radius: 40, label: 'Central Chowk' },
  { id: 'india_gate',   x: 0,    z: 210,  radius: 60, label: 'India Gate Plaza' },
  { id: 'taj_mahal',    x: 420,  z: -220, radius: 60, label: 'Taj Mahal Charbagh' },
  { id: 'amber_fort',   x: -480, z: -200, radius: 60, label: 'Amber Fort' },
  { id: 'antilia',      x: 260,  z: -120, radius: 40, label: 'Antilia Tower' },
  { id: 'river_bridge', x: 420,  z: -80,  radius: 50, label: 'Expressway Suspension Bridge' },
];
`;

if (!content.includes('LANDMARK_RESERVATIONS')) {
  content = exportToAdd + content;
  fs.writeFileSync(path, content, 'utf8');
  console.log('Added LANDMARK_RESERVATIONS to procedural_world_tracer.js');
}
