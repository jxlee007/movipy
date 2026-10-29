const fs = require('fs');
const path = 'web_play/src/vehicles/vehicle_system.js';
let content = fs.readFileSync(path, 'utf8');

// 1. Update lane minCoord / maxCoord default
content = content.replace(
  /const minC = lane\.minCoord \?\? -135;\r?\n\s*const maxC = lane\.maxCoord \?\? 135;/g,
  "const minC = lane.minCoord ?? -800;\r\n      const maxC = lane.maxCoord ?? 800;"
);

// 2. Update distant vehicle cleanup threshold
content = content.replace(
  /\(distToPlayer > 210 \|\| \(\(v\.isExploded \|\| v\.isWrecked\) && distToPlayer > 135\)\)/g,
  "(distToPlayer > 450 || ((v.isExploded || v.isWrecked) && distToPlayer > 250))"
);

fs.writeFileSync(path, content, 'utf8');
console.log('Successfully patched vehicle_system.js bounds');
