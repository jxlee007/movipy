const fs = require('fs');
const path = 'web_play/src/main.js';
let content = fs.readFileSync(path, 'utf8');

// 1. Add toggle-tracer button listener
const targetBtn = "        } else if (act === 'reseed') {\r\n          this.regenerateProceduralCity();\r\n        }";
const replacementBtn = "        } else if (act === 'reseed') {\r\n          this.regenerateProceduralCity();\r\n        } else if (act === 'toggle-tracer') {\r\n          this.toggleTracerDebug();\r\n        }";

if (!content.includes("act === 'toggle-tracer'")) {
  content = content.replace(targetBtn, replacementBtn);
  console.log('Added toggle-tracer button handler');
}

// 2. Add toggleTracerDebug method
const targetMethod = "  regenerateProceduralCity(customSeed) {";
const replacementMethod = `  toggleTracerDebug() {
    const canvas = document.getElementById('vc-tracer-debug-canvas');
    if (!canvas) return;
    if (canvas.style.display === 'none') {
      canvas.style.display = 'block';
      this.world?.worldTracer?.renderDebugCanvas(canvas, 3);
    } else {
      canvas.style.display = 'none';
    }
  }\r\n\r\n  regenerateProceduralCity(customSeed) {`;

if (!content.includes('toggleTracerDebug() {')) {
  content = content.replace(targetMethod, replacementMethod);
  console.log('Added toggleTracerDebug method');
}

// 3. Add surface to updatePlayerTelemetry
const targetTelemetry = "      district: curDistrict\r\n    });";
const replacementTelemetry = "      district: curDistrict,\r\n      surface: this.world?.worldTracer?.getSurfacePropertiesAt?.(playerState.x, playerState.z)?.typeName || 'ROAD'\r\n    });";

if (!content.includes('surface: this.world?.worldTracer')) {
  content = content.replace(targetTelemetry, replacementTelemetry);
  console.log('Added surface to updatePlayerTelemetry');
}

fs.writeFileSync(path, content, 'utf8');
console.log('main.js patch completed.');
