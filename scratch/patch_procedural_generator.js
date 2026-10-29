const fs = require('fs');
const path = 'web_play/src/world/procedural_world_generator.js';
let content = fs.readFileSync(path, 'utf8');

// 1. Add import of WORLD_BOUNDS if missing
if (!content.includes('import { WORLD_BOUNDS }')) {
  content = `import { WORLD_BOUNDS } from '../ui/map_coords.js';\r\n` + content;
  console.log('Added WORLD_BOUNDS import');
}

// 2. Update PROCEDURAL_GRID_REGISTRY.worldBounds
content = content.replace(
  /worldBounds:\s*\{\s*minX:\s*-135\.0,\s*maxX:\s*135\.0,\s*minZ:\s*-135\.0,\s*maxZ:\s*135\.0\s*\}/g,
  "worldBounds: { minX: -800.0, maxX: 800.0, minZ: -450.0, maxZ: 450.0 }"
);

// 3. Update POI Coordinates
// Antilia
content = content.replace(/wx:\s*42\.00,\s*wz:\s*-45\.00,\s*ui_label:\s*'Antilia Sky Penthouse',\s*spawn_trigger_radius:\s*4\.5/g,
  "wx: 260.00, wz: -120.00, ui_label: 'Antilia Sky Penthouse', spawn_trigger_radius: 10.0");

// Jaipur Palace
content = content.replace(/wx:\s*-75\.00,\s*wz:\s*-75\.00,\s*ui_label:\s*'Jaipur Palace Suite',\s*spawn_trigger_radius:\s*5\.0/g,
  "wx: -480.00, wz: -200.00, ui_label: 'Jaipur Palace Suite', spawn_trigger_radius: 12.0");

// Colonial Haveli
content = content.replace(/wx:\s*-80\.00,\s*wz:\s*75\.00,\s*ui_label:\s*'Colonial Heritage Haveli',\s*spawn_trigger_radius:\s*4\.5/g,
  "wx: -480.00, wz: 210.00, ui_label: 'Colonial Heritage Haveli', spawn_trigger_radius: 10.0");

// River Villa
content = content.replace(/wx:\s*34\.00,\s*wz:\s*-65\.00,\s*ui_label:\s*'Yamuna Riverfront Villa',\s*spawn_trigger_radius:\s*4\.5/g,
  "wx: 220.00, wz: -240.00, ui_label: 'Yamuna Riverfront Villa', spawn_trigger_radius: 10.0");

// Checkpoints
content = content.replace(/wx:\s*0\.00,\s*wz:\s*0\.00,\s*ui_label:\s*'Central Chowk Grand Roundabout',\s*spawn_trigger_radius:\s*5\.5/g,
  "wx: 0.00, wz: 0.00, ui_label: 'Central Chowk Grand Roundabout', spawn_trigger_radius: 14.0");

content = content.replace(/wx:\s*0\.00,\s*wz:\s*75\.00,\s*ui_label:\s*'India Gate Memorial Plaza',\s*spawn_trigger_radius:\s*6\.0/g,
  "wx: 0.00, wz: 210.00, ui_label: 'India Gate Memorial Plaza', spawn_trigger_radius: 14.0");

content = content.replace(/wx:\s*88\.00,\s*wz:\s*-30\.00,\s*ui_label:\s*'Yamuna Expressway Toll Gate',\s*spawn_trigger_radius:\s*5\.5/g,
  "wx: 420.00, wz: -80.00, ui_label: 'Yamuna Expressway Toll Gate', spawn_trigger_radius: 14.0");

content = content.replace(/wx:\s*-12\.00,\s*wz:\s*-80\.00,\s*ui_label:\s*'North Bazaar Checkpoint',\s*spawn_trigger_radius:\s*5\.0/g,
  "wx: -120.00, wz: -210.00, ui_label: 'North Bazaar Checkpoint', spawn_trigger_radius: 12.0");

// Save points
content = content.replace(/wx:\s*75\.00,\s*wz:\s*-85\.00,\s*ui_label:\s*'Taj Mahal River Terminal',\s*spawn_trigger_radius:\s*4\.0/g,
  "wx: 420.00, wz: -220.00, ui_label: 'Taj Mahal River Terminal', spawn_trigger_radius: 10.0");

content = content.replace(/wx:\s*0\.00,\s*wz:\s*50\.00,\s*ui_label:\s*'Secretariat Plaza Save Terminal',\s*spawn_trigger_radius:\s*4\.0/g,
  "wx: 0.00, wz: 140.00, ui_label: 'Secretariat Plaza Save Terminal', spawn_trigger_radius: 10.0");

content = content.replace(/wx:\s*-65\.00,\s*wz:\s*-75\.00,\s*ui_label:\s*'Amber Suraj Pol Terminal',\s*spawn_trigger_radius:\s*4\.0/g,
  "wx: -420.00, wz: -200.00, ui_label: 'Amber Suraj Pol Terminal', spawn_trigger_radius: 10.0");

// 4. Update RoadNetworkGraphExtractor constructor defaults
content = content.replace(
  /constructor\(gridResolution = 128, worldBounds = \{ minX: -135, maxX: 135, minZ: -135, maxZ: 135 \}\)/g,
  "constructor(gridResolution = 160, worldBounds = WORLD_BOUNDS)"
);

// 5. Update World3DProceduralGenerator defaults
content = content.replace(
  /this\.worldTracer\?\.worldBounds \|\| \{ minX: -135, maxX: 135, minZ: -135, maxZ: 135 \}/g,
  "this.worldTracer?.worldBounds || WORLD_BOUNDS"
);

// 6. Update Landmark coordinates
content = content.replace(/this\._buildNWStadium\(-85, -95\)/g, "this._buildNWStadium(-560, -320)");
content = content.replace(/this\._buildEastFactories\(95, -15\)/g, "this._buildEastFactories(580, -80)");

fs.writeFileSync(path, content, 'utf8');
console.log('Successfully patched procedural_world_generator.js');
