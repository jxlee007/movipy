const fs = require('fs');
const path = 'web_play/src/vehicles/vehicle_system.js';
let content = fs.readFileSync(path, 'utf8');

const target = "      // Blend velocity vector with heading for controllable arcade drift slide\r\n      const gripRate = v.isAirborne ? 3.5 : isDrifting ? 5.2 : onBeachSand ? 10.5 : 16.0;";
const replacement = "      // Blend velocity vector with heading for controllable arcade drift slide (modulated by terrain friction)\r\n      const groundFric = this.world?.getGroundFriction?.(v.x, v.z) ?? 1.0;\r\n      const baseGrip = isDrifting ? 5.2 : onBeachSand ? 10.5 : 16.0;\r\n      const gripRate = v.isAirborne ? 3.5 : baseGrip * groundFric;";

if (content.includes(target)) {
  content = content.replace(target, replacement);
  fs.writeFileSync(path, content, 'utf8');
  console.log('Vehicle system patch applied successfully.');
} else {
  console.log('Target not found or already patched.');
}
