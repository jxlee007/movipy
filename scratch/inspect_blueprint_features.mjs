import fs from 'fs';

// Check if gta_bharat_map.jpg exists
const path = 'web_play/assets/images/gta_bharat_map.jpg';
if (!fs.existsSync(path)) {
  console.log('Image not found:', path);
  process.exit(1);
}

const stats = fs.statSync(path);
console.log('gta_bharat_map.jpg size:', stats.size, 'bytes');
