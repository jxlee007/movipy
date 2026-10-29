const fs = require('fs');
const path = 'web_play/src/ui/gta_minimap_hud.js';
let content = fs.readFileSync(path, 'utf8');

// 1. Add WORLD_BOUNDS import
if (!content.includes('import { WORLD_BOUNDS }')) {
  content = `import { WORLD_BOUNDS } from './map_coords.js';\r\n` + content;
  console.log('Added WORLD_BOUNDS import');
}

// 2. Update DEFAULT_MINIMAP_POIS
const oldPois = `export const DEFAULT_MINIMAP_POIS = {
  safehouses: [
    { x: 42, z: -45, label: 'Antilia Sky Penthouse' },
    { x: -75, z: -75, label: 'Jaipur Palace Suite' },
    { x: -80, z: 75, label: 'Colonial Heritage Haveli' },
  ],
  checkpoints: [
    { x: 0, z: 75, label: 'India Gate Checkpoint' },
    { x: 88, z: -30, label: 'Yamuna Expressway Toll' },
    { x: 0, z: 0, label: 'Central Chowk Checkpoint' },
    { x: 0, z: -120, label: 'North Gate Checkpoint' },
  ],
  savePoints: [
    { x: 75, z: -85, label: 'Taj Mahal River Walk' },
    { x: 0, z: 50, label: 'Secretariat Plaza' },
    { x: -80, z: 30, label: 'Old Mint Save Point' },
    { x: -115, z: 75, label: 'Customs House Pier' },
  ],
};`;

const newPois = `export const DEFAULT_MINIMAP_POIS = {
  safehouses: [
    { x: 260, z: -120, label: 'Antilia Sky Penthouse' },
    { x: -480, z: -200, label: 'Jaipur Palace Suite' },
    { x: -480, z: 210, label: 'Colonial Heritage Haveli' },
  ],
  checkpoints: [
    { x: 0, z: 210, label: 'India Gate Checkpoint' },
    { x: 420, z: -80, label: 'Yamuna Expressway Toll' },
    { x: 0, z: 0, label: 'Central Chowk Checkpoint' },
    { x: 0, z: -320, label: 'North Gate Checkpoint' },
  ],
  savePoints: [
    { x: 420, z: -220, label: 'Taj Mahal River Walk' },
    { x: 0, z: 140, label: 'Secretariat Plaza' },
    { x: -420, z: -200, label: 'Amber Fort Gate' },
    { x: -650, z: 210, label: 'Customs House Pier' },
  ],
};`;

content = content.replace(oldPois, newPois);

// 3. Update constructor worldBounds default
content = content.replace(
  /this\.worldBounds = options\.worldBounds \|\| \{\r?\n\s*minX:\s*-135,\r?\n\s*maxX:\s*135,\r?\n\s*minZ:\s*-135,\r?\n\s*maxZ:\s*135,\r?\n\s*\};/g,
  "this.worldBounds = options.worldBounds || WORLD_BOUNDS;"
);

fs.writeFileSync(path, content, 'utf8');
console.log('Successfully patched gta_minimap_hud.js');
