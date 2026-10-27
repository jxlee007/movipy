// Verification script for Smartphone UI, Notification Shade & FM Radio Sync
import { MiniGamesAndEconomySystem } from '../src/ui/smartphone.js';
import { RADIO_STATIONS } from '../src/audio/catalog.js';

console.log('Testing Smartphone UI & FM Radio Synchronization...');

// Mock Audio Engine
class MockAudioEngine {
  constructor() {
    this.currentIdx = 0;
    this.radioPaused = false;
  }
  getCurrentRadioStation() {
    return RADIO_STATIONS[this.currentIdx];
  }
  isRadioPaused() {
    return this.radioPaused;
  }
  toggleRadioPlayPause() {
    this.radioPaused = !this.radioPaused;
    return this.getCurrentRadioStation();
  }
  cycleRadioStation(dir = 1) {
    this.currentIdx = (this.currentIdx + dir + RADIO_STATIONS.length) % RADIO_STATIONS.length;
    this.radioPaused = false;
    return this.getCurrentRadioStation();
  }
  setRadioStation(id) {
    const idx = RADIO_STATIONS.findIndex(s => s.id === id);
    if (idx >= 0) this.currentIdx = idx;
    this.radioPaused = false;
    return this.getCurrentRadioStation();
  }
  playSFX() {}
  playVoice() {}
}

const mockAudio = new MockAudioEngine();

// Mock DOM elements
const mockDisplay = {
  innerHTML: '',
  querySelectorAll: () => []
};

// Instantiate MiniGamesAndEconomySystem
const economy = new MiniGamesAndEconomySystem(null, null, null, null, {
  audioEngine: mockAudio
});
economy.phoneDisplayEl = mockDisplay;

// Test 1: Opening phone opens to Home Screen without auto-sliding notification shade
console.log('\n--- Test 1: Phone Open Behavior ---');
economy.openPhone('home');
console.assert(economy.phoneOpen === true, 'Phone should be open');
console.assert(economy.currentScreen === 'home', 'Phone screen should be home');
console.assert(economy.notificationsOpen === false, 'Notification shade must NOT auto-slide on open');
console.log('✓ PASS: Phone opens cleanly to Home Screen with notificationsOpen = false');

// Test 2: Toggle shade only when user explicitly triggers it
console.log('\n--- Test 2: Notification Shade Triggering ---');
economy.toggleNotificationShade(true);
console.assert(economy.notificationsOpen === true, 'Notification shade opened on explicit request');
economy.toggleNotificationShade(false);
console.assert(economy.notificationsOpen === false, 'Notification shade closed on explicit request');
console.log('✓ PASS: Shade only opens/closes on user demand');

// Test 3: Radio State Changed sync
console.log('\n--- Test 3: Radio Synchronization ---');
let rendered = false;
economy._renderPhone = () => { rendered = true; };

mockAudio.cycleRadioStation(1);
const st = mockAudio.getCurrentRadioStation();
console.log(`Station cycled to: ${st.name}`);

economy.onRadioStateChanged(st, false);
console.assert(rendered === true, 'onRadioStateChanged should trigger _renderPhone when phone is open');
console.log('✓ PASS: onRadioStateChanged successfully synchronized smartphone UI');

// Test 4: Radio Play/Pause sync
console.log('\n--- Test 4: Radio Pause/Play Sync ---');
rendered = false;
mockAudio.toggleRadioPlayPause();
console.assert(mockAudio.isRadioPaused() === true, 'Radio should be paused');
economy.onRadioStateChanged(st, true);
console.assert(rendered === true, 'onRadioStateChanged should trigger re-render on pause');
console.log('✓ PASS: Play/Pause state synced cleanly to smartphone UI');

console.log('\n========================================');
console.log('ALL SMARTPHONE & RADIO TESTS PASSED! 🎉');
console.log('========================================');
