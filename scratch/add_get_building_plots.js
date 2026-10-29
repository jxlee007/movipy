const fs = require('fs');
const path = 'web_play/src/world/procedural_world_tracer.js';
let content = fs.readFileSync(path, 'utf8');

const addition = `  getBuildingPlots() {
    return this.zoningBlocks.map((b, i) => {
      const width = Math.max(2.0, b.maxX - b.minX);
      const depth = Math.max(2.0, b.maxZ - b.minZ);
      const x = (b.minX + b.maxX) * 0.5;
      const z = (b.minZ + b.maxZ) * 0.5;
      const styles = ['colonial_haveli', 'heritage_court', 'waterfront_modern', 'modern_highrise'];
      const style = styles[i % styles.length];
      return {
        x,
        z,
        width,
        depth,
        height: b.height || 18,
        style,
        minX: b.minX,
        maxX: b.maxX,
        minZ: b.minZ,
        maxZ: b.maxZ
      };
    });
  }
}
`;

content = content.replace(/\}\r?\n$/, addition);
fs.writeFileSync(path, content, 'utf8');
console.log('Added getBuildingPlots to procedural_world_tracer.js');
