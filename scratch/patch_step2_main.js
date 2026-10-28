const fs = require('fs');
const path = 'web_play/src/main.js';
let content = fs.readFileSync(path, 'utf8');

// 1. In _handleContextualInteract
const handleTarget = "  _handleContextualInteract() {\r\n    if (this.economySystem.nearbyContext) {";
const handleReplacement = `  _handleContextualInteract() {
    if (this._activeLegendTrigger) {
      const trigger = this._activeLegendTrigger;
      if (trigger.type === 'safehouse') {
        if (this.vehicleSystem.getWantedHUDState().stars > 0) {
          this.vehicleSystem.clearWanted('safehouse');
        }
        this.economySystem.openPDA('stash');
        this.vfxHud.addCallout(trigger.name.toUpperCase(), 'SAFEHOUSE ACCESSED • STASH READY', '#ffd600');
        return;
      } else if (trigger.type === 'save_point') {
        this.vfxHud.addCallout(trigger.name.toUpperCase(), 'SAVE POINT ACTIVATED • GAME PERSISTED', '#00e5ff');
        return;
      } else if (trigger.type === 'checkpoint') {
        this.vfxHud.addCallout(trigger.name.toUpperCase(), 'CHECKPOINT REACHED • TIME TRIAL LOGGED', '#ff0055');
        return;
      }
    }
    if (this.economySystem.nearbyContext) {`;

if (!content.includes('this._activeLegendTrigger')) {
  content = content.replace(handleTarget, handleReplacement);
  console.log('Added activeLegendTrigger handler in _handleContextualInteract');
}

// 2. In _updateContextPrompt
const promptTarget = "  _updateContextPrompt(playerState) {\r\n    if (!this.contextPromptEl) return;\r\n    if (this.economySystem.isModalOpen()) {\r\n      this.contextPromptEl.classList.remove('visible');\r\n      return;\r\n    }";
const promptReplacement = `  _updateContextPrompt(playerState) {\r\n    if (!this.contextPromptEl) return;\r\n    if (this.economySystem.isModalOpen()) {\r\n      this.contextPromptEl.classList.remove('visible');\r\n      return;\r\n    }\r\n\r\n    // S2: Check Legend triggers (Safehouses, Checkpoints, Save Points)\r\n    const triggerHit = this.world?.checkLegendProximity?.(playerState.x, playerState.z);\r\n    if (triggerHit) {\r\n      this._pendingContextAction = 'trigger';\r\n      this._activeLegendTrigger = triggerHit;\r\n      this.contextPromptEl.innerHTML = \`<span class="key-badge">E</span> \${triggerHit.prompt}\`;\r\n      this.contextPromptEl.classList.add('visible');\r\n      return;\r\n    }`;

if (!content.includes('triggerHit = this.world?.checkLegendProximity')) {
  content = content.replace(promptTarget, promptReplacement);
  console.log('Added checkLegendProximity in _updateContextPrompt');
}

// 3. Clear activeLegendTrigger when prompt hidden
const clearTarget = "    this._pendingContextAction = null;\r\n    this.contextPromptEl.classList.remove('visible');";
const clearReplacement = "    this._pendingContextAction = null;\r\n    this._activeLegendTrigger = null;\r\n    this.contextPromptEl.classList.remove('visible');";

if (!content.includes('this._activeLegendTrigger = null;')) {
  content = content.replace(clearTarget, clearReplacement);
  console.log('Added _activeLegendTrigger = null in _updateContextPrompt');
}

fs.writeFileSync(path, content, 'utf8');
console.log('Step 2 main.js patch applied.');
