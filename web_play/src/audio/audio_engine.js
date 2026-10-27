// ============================================================================
// Grand Theft Argon - Spatial Web Audio & Radio Engine
// ============================================================================

import { RADIO_STATIONS, VOICE_CLIPS, VOICE_CATEGORY_POOLS } from './catalog.js';

export class ViceAudioEngine {
  constructor(onSubtitleCallback = null) {
    this.ctx = null;
    this.masterGain = null;
    this.musicGain = null;
    this.sfxGain = null;
    this.voiceGain = null;
    this.dispatchFilter = null;
    this.dispatchShaper = null;

    this.unlocked = false;
    this.muted = false;
    this.onSubtitle = onSubtitleCallback;

    // Radio state
    this.stationIndex = 0; // Default: WAVE 103
    this.radioPaused = false;
    this.lastActiveStationIndex = 0;
    this.radioElements = new Map();
    this.currentRadioAudio = null;
    this.synthRadioTimer = 0;
    this.synthStepIndex = 0;

    // Voice buffers / elements cache & strict anti-repetition cooldowns
    this.voiceBuffers = new Map();
    this.voiceElements = new Map();
    this.lastVoiceTime = -999;
    this.voiceCooldown = 1.6;
    this.lastProtagVoiceTime = -999;
    this.lastPedVoiceTime = -999;
    this.lastPedChatVoiceTime = -999;
    this.lastDispatchVoiceTime = -999;
    this.poolCursors = new Map();
    this.poolHistory = new Map();
    this.recentProtagClips = [];
    this.recentPedClips = [];
    this.lastResolvedClip = null;
    this.activeVoiceAudio = null;

    // Continuous procedural vehicle & siren nodes
    this.engineOsc = null;
    this.engineSubOsc = null;
    this.engineGain = null;
    this.screechGain = null;
    this.sirenOsc = null;
    this.sirenGain = null;
    this.sirenPhase = 0;

    this._setupUnlockListeners();
    this._preloadStaticAudioCatalog();
  }

  _setupUnlockListeners() {
    if (typeof window === 'undefined') return;
    const unlock = () => {
      this.ensureContext();
      if (this.ctx) {
        if (this.ctx.state === 'suspended') {
          this.ctx.resume().then(() => {
            if (this.ctx && this.ctx.state === 'running') {
              this.unlocked = true;
              if (!this.radioPaused && (!this.currentRadioAudio || this.currentRadioAudio.paused)) {
                this._startRadioPlaybackForCurrentStation();
              }
            }
          }).catch(() => {});
        } else if (this.ctx.state === 'running') {
          this.unlocked = true;
          if (!this.radioPaused && (!this.currentRadioAudio || this.currentRadioAudio.paused)) {
            this._startRadioPlaybackForCurrentStation();
          }
        }
      }
      if (!this.radioPaused && (!this.currentRadioAudio || this.currentRadioAudio.paused)) {
        this._startRadioPlaybackForCurrentStation();
      }
    };

    window.addEventListener('pointerdown', unlock, { passive: true });
    window.addEventListener('mousedown', unlock, { passive: true });
    window.addEventListener('keydown', unlock, { passive: true });
    window.addEventListener('touchstart', unlock, { passive: true });
    window.addEventListener('click', unlock, { passive: true });
  }

  ensureContext() {
    if (this.ctx || typeof window === 'undefined') return this.ctx;
    const AudioCtx = window.AudioContext || window.webkitAudioContext;
    if (!AudioCtx) return null;

    try {
      this.ctx = new AudioCtx();
      this.masterGain = this.ctx.createGain();
      this.masterGain.gain.value = 0.90;
      this.masterGain.connect(this.ctx.destination);

      this.musicGain = this.ctx.createGain();
      this.musicGain.gain.value = 0.65;
      this.musicGain.connect(this.masterGain);

      this.sfxGain = this.ctx.createGain();
      this.sfxGain.gain.value = 0.65;
      this.sfxGain.connect(this.masterGain);

      this.voiceGain = this.ctx.createGain();
      this.voiceGain.gain.value = 0.92;
      this.voiceGain.connect(this.masterGain);

      // Police Dispatch Bandpass + Radio Overdrive chain
      this.dispatchFilter = this.ctx.createBiquadFilter();
      this.dispatchFilter.type = 'bandpass';
      this.dispatchFilter.frequency.value = 1450;
      this.dispatchFilter.Q.value = 2.4;

      this.dispatchShaper = this.ctx.createWaveShaper();
      this.dispatchShaper.curve = this._makeRadioDistortionCurve(35);
      this.dispatchShaper.oversample = '2x';

      this.dispatchFilter.connect(this.dispatchShaper);
      this.dispatchShaper.connect(this.voiceGain);

      this._initContinuousLoops();
    } catch (_) {
      this.ctx = null;
    }
    return this.ctx;
  }

  _makeRadioDistortionCurve(amount = 30) {
    const samples = 256;
    const curve = new Float32Array(samples);
    const deg = Math.PI / 180;
    for (let i = 0; i < samples; i++) {
      const x = (i * 2) / samples - 1;
      curve[i] = ((3 + amount) * x * 20 * deg) / (Math.PI + amount * Math.abs(x));
    }
    return curve;
  }

  _initContinuousLoops() {
    if (!this.ctx) return;

    // 1. Car Engine dual-oscillator loop
    this.engineGain = this.ctx.createGain();
    this.engineGain.gain.value = 0.0001;

    const engineFilter = this.ctx.createBiquadFilter();
    engineFilter.type = 'lowpass';
    engineFilter.frequency.value = 340;

    this.engineOsc = this.ctx.createOscillator();
    this.engineOsc.type = 'sawtooth';
    this.engineOsc.frequency.value = 58;

    this.engineSubOsc = this.ctx.createOscillator();
    this.engineSubOsc.type = 'triangle';
    this.engineSubOsc.frequency.value = 29;

    this.engineOsc.connect(engineFilter);
    this.engineSubOsc.connect(engineFilter);
    engineFilter.connect(this.engineGain);
    this.engineGain.connect(this.sfxGain);

    this.engineOsc.start();
    this.engineSubOsc.start();

    // 2. Police Siren continuous oscillator
    this.sirenGain = this.ctx.createGain();
    this.sirenGain.gain.value = 0.0001;
    this.sirenOsc = this.ctx.createOscillator();
    this.sirenOsc.type = 'triangle';
    this.sirenOsc.frequency.value = 680;
    this.sirenOsc.connect(this.sirenGain);
    this.sirenGain.connect(this.sfxGain);
    this.sirenOsc.start();
  }

  _preloadStaticAudioCatalog() {
    if (typeof window === 'undefined' || typeof Audio === 'undefined') return;
    const inlineMap = window.__VC_INLINE_AUDIO__ || {};

    // Preload Radio MP3s
    for (const station of RADIO_STATIONS) {
      if (!station.src) continue;
      try {
        const audio = new Audio();
        audio.preload = 'auto';
        audio.loop = true;
        audio.volume = 0.65;
        audio.src = inlineMap[station.id] || station.src;
        audio.addEventListener('error', () => {
          audio.__vcLoadFailed = true;
        });
        audio.addEventListener('canplaythrough', () => {
          audio.__vcLoadFailed = false;
        });
        this.radioElements.set(station.id, audio);
      } catch (_) {
        // Ignore offline/CORS restriction; synth fallback handles seamlessly
      }
    }

    // Preload Voice Clips (.mp3 direct with .wav fallback)
    for (const key of Object.keys(VOICE_CLIPS)) {
      const clip = VOICE_CLIPS[key];
      const inlineUri = inlineMap[key] || inlineMap[clip.file];
      const mp3Src = inlineUri || `./assets/audio/voice/${clip.file}.mp3`;
      try {
        const audio = new Audio();
        audio.preload = 'auto';
        audio.src = mp3Src;
        audio.addEventListener(
          'error',
          () => {
            if (!audio.__vcTriedWav && !inlineUri) {
              audio.__vcTriedWav = true;
              audio.src = `./assets/audio/voice/${clip.file}.wav`;
            } else {
              audio.__vcLoadFailed = true;
            }
          },
          { passive: true }
        );
        this.voiceElements.set(key, audio);
      } catch (_) {}
    }
  }

  getCurrentRadioStation() {
    return RADIO_STATIONS[this.stationIndex] || RADIO_STATIONS[0];
  }

  isRadioPaused() {
    return Boolean(this.radioPaused);
  }

  toggleRadioPlayPause() {
    this.ensureContext();
    if (this.ctx && this.ctx.state === 'suspended') {
      this.ctx.resume().catch(() => {});
    }
    this.unlocked = true;

    const offIndex = RADIO_STATIONS.findIndex((s) => s.id === 'off');
    const isCurrentlyOff = this.stationIndex === (offIndex >= 0 ? offIndex : RADIO_STATIONS.length - 1);

    if (this.radioPaused || isCurrentlyOff) {
      // Resume / Play
      this.radioPaused = false;
      if (isCurrentlyOff) {
        const resumeIdx =
          this.lastActiveStationIndex !== undefined && this.lastActiveStationIndex !== offIndex
            ? this.lastActiveStationIndex
            : 0;
        return this.setRadioStation(resumeIdx);
      }

      const station = RADIO_STATIONS[this.stationIndex];
      if (this.currentRadioAudio) {
        try {
          this.currentRadioAudio.volume = 0.65;
          const p = this.currentRadioAudio.play();
          if (p && typeof p.catch === 'function') p.catch(() => {});
        } catch (_) {}
      } else {
        this._startRadioPlaybackForCurrentStation();
      }
      return station;
    } else {
      // Pause
      this.radioPaused = true;
      if (this.currentRadioAudio) {
        try {
          this.currentRadioAudio.pause();
        } catch (_) {}
      }
      return RADIO_STATIONS[this.stationIndex];
    }
  }

  cycleRadioStation(direction = 1) {
    this.ensureContext();
    if (this.ctx && this.ctx.state === 'suspended') {
      this.ctx.resume().catch(() => {});
    }
    this.unlocked = true;
    const len = RADIO_STATIONS.length;
    const step = typeof direction === 'number' && Number.isFinite(direction) ? direction : 1;
    const nextIndex = ((this.stationIndex + step) % len + len) % len;
    return this.setRadioStation(nextIndex);
  }

  setRadioStation(stationIdOrIndex) {
    this.ensureContext();
    if (this.ctx && this.ctx.state === 'suspended') {
      this.ctx.resume().catch(() => {});
    }
    this.unlocked = true;

    let idx = 0;
    if (typeof stationIdOrIndex === 'number') {
      idx = ((stationIdOrIndex % RADIO_STATIONS.length) + RADIO_STATIONS.length) % RADIO_STATIONS.length;
    } else if (typeof stationIdOrIndex === 'string') {
      const normalized = stationIdOrIndex.toLowerCase().replace(/[\s.-]+/g, '_');
      const found = RADIO_STATIONS.findIndex(
        (s) => s.id === normalized || s.name.toLowerCase().replace(/[\s.-]+/g, '_') === normalized
      );
      if (found >= 0) idx = found;
    }

    this.stationIndex = idx;
    const offIndex = RADIO_STATIONS.findIndex((s) => s.id === 'off');
    if (idx !== offIndex) {
      this.lastActiveStationIndex = idx;
      this.radioPaused = false;
    } else {
      this.radioPaused = true;
    }

    const station = RADIO_STATIONS[this.stationIndex];

    // Play FM tuning static burst
    this.playSFX('radio_tune');

    // Stop any previous HTMLAudioElement radio stream
    if (this.currentRadioAudio) {
      try {
        this.currentRadioAudio.pause();
      } catch (_) {}
      this.currentRadioAudio = null;
    }

    if (!this.radioPaused) {
      this._startRadioPlaybackForCurrentStation();
      // Trigger DJ intro voiceover if station has one
      if (station.djIntro) {
        this.playVoice(station.djIntro, { force: true });
      }
    }

    return station;
  }

  _startRadioPlaybackForCurrentStation() {
    const station = RADIO_STATIONS[this.stationIndex];
    if (!station || !station.src || this.muted || this.radioPaused) return;

    let audio = this.radioElements.get(station.id);
    if (!audio) {
      try {
        audio = new Audio();
        audio.preload = 'auto';
        audio.loop = true;
        audio.volume = 0.65;
        audio.src = station.src;
        audio.addEventListener('error', () => {
          audio.__vcLoadFailed = true;
        });
        audio.addEventListener('canplaythrough', () => {
          audio.__vcLoadFailed = false;
        });
        this.radioElements.set(station.id, audio);
      } catch (_) {}
    }

    if (audio && !audio.__vcLoadFailed) {
      this.currentRadioAudio = audio;
      audio.volume = 0.65;
      try {
        const playPromise = audio.play();
        if (playPromise && typeof playPromise.catch === 'function') {
          playPromise.catch(() => {});
        }
      } catch (_) {}
    }
  }

  /**
   * Plays a pre-generated Gemini 3.8 Flash TTS clip with strict per-speaker cooldowns,
   * non-repeating shuffle pools for protagonist lines, and Web Audio bandpass/squelch
   * filtering on ACPD police dispatch calls.
   */
  playVoice(clipId, options = {}) {
    if (this.muted || !clipId) return false;

    const rawId = String(clipId);
    const isProtag = rawId.startsWith('protag_');
    const isPed = rawId.startsWith('ped_');
    const isPedChat = rawId.startsWith('ped_chat');
    const isDispatch = rawId.startsWith('dispatch_');

    const now = typeof performance !== 'undefined' ? performance.now() * 0.001 : 0;

    if (!options.force) {
      if (isProtag && now - this.lastProtagVoiceTime < 16.0) {
        return false;
      }
      if (isPed) {
        const pedCooldown = isPedChat ? 9.5 : 11.0;
        if (now - this.lastPedVoiceTime < pedCooldown) {
          return false;
        }
      }
      if (isDispatch && now - this.lastDispatchVoiceTime < 11.0) {
        return false;
      }
      if (now - this.lastVoiceTime < this.voiceCooldown) {
        return false;
      }
    }

    // Resolve category pool to a non-repeating clip variation (3-clip history buffer per pool)
    let resolvedKey = rawId;
    const pool = VOICE_CATEGORY_POOLS[rawId];
    if (Array.isArray(pool) && pool.length > 0) {
      let cursor = this.poolCursors.get(rawId) || 0;
      const poolHist = this.poolHistory.get(rawId) || [];
      const blockLimit = Math.min(3, Math.max(1, pool.length - 1));
      const recentSlice = poolHist.slice(-blockLimit);
      let chosen = pool[cursor % pool.length];
      for (let attempt = 0; attempt < pool.length; attempt++) {
        const candidate = pool[(cursor + attempt) % pool.length];
        if (!recentSlice.includes(candidate)) {
          chosen = candidate;
          cursor = (cursor + attempt + 1) % pool.length;
          break;
        }
      }
      this.poolCursors.set(rawId, cursor);
      poolHist.push(chosen);
      if (poolHist.length > 3) {
        poolHist.shift();
      }
      this.poolHistory.set(rawId, poolHist);
      resolvedKey = chosen;
    }

    if (isProtag) {
      this.lastProtagVoiceTime = now;
      this.recentProtagClips.push(resolvedKey);
      if (this.recentProtagClips.length > 3) {
        this.recentProtagClips.shift();
      }
    } else if (isPed) {
      this.lastPedVoiceTime = now;
      if (isPedChat) {
        this.lastPedChatVoiceTime = now;
      }
      this.recentPedClips.push(resolvedKey);
      if (this.recentPedClips.length > 3) {
        this.recentPedClips.shift();
      }
    } else if (isDispatch) {
      this.lastDispatchVoiceTime = now;
    }
    this.lastVoiceTime = now;

    const clip = VOICE_CLIPS[resolvedKey] || VOICE_CLIPS[rawId] || {
      file: resolvedKey,
      speaker: isProtag ? 'RICO' : isPed ? 'MIAMI LOCAL' : 'RADIO',
      subtitle: resolvedKey.replace(/_/g, ' ').toUpperCase(),
      isDispatch,
    };
    this.lastResolvedClip = clip;

    this.ensureContext();

    // Stop any currently playing voice audio element so two voices never overlap
    if (this.activeVoiceAudio) {
      try {
        this.activeVoiceAudio.pause();
        this.activeVoiceAudio.currentTime = 0;
      } catch (_) {}
      this.activeVoiceAudio = null;
    }

    if (clip.isDispatch) {
      this._playDispatchSquelch(true);
    }

    if (this.onSubtitle && clip.subtitle) {
      this.onSubtitle(clip.speaker, clip.subtitle, clip.isDispatch);
    }

    let audioEl = this.voiceElements.get(resolvedKey);
    if (!audioEl || audioEl.__vcLoadFailed) {
      audioEl = this.voiceElements.get(rawId);
    }

    if (audioEl && !audioEl.__vcLoadFailed) {
      try {
        // Connect through dispatch bandpass filter if Web Audio MediaElementSource is not yet bound
        if (clip.isDispatch && this.ctx && !audioEl.__vcSourceConnected && !audioEl.src.startsWith('http')) {
          try {
            const source = this.ctx.createMediaElementSource(audioEl);
            source.connect(this.dispatchFilter);
            audioEl.__vcSourceConnected = true;
          } catch (_) {}
        }
        audioEl.currentTime = 0;
        audioEl.volume = clip.isDispatch ? 0.95 : 0.9;
        this.activeVoiceAudio = audioEl;
        const p = audioEl.play();
        if (p && typeof p.catch === 'function') {
          p.catch(() => {
            this._playSynthesizedVoiceCadence(clip);
          });
        }
        if (clip.isDispatch) {
          setTimeout(() => this._playDispatchSquelch(false), 1800);
        }
        return true;
      } catch (_) {}
    }

    // Fallback synthesized radio cadence if file is still decoding or offline
    this._playSynthesizedVoiceCadence(clip);
    return true;
  }

  _playDispatchSquelch(isStart = true) {
    if (!this.ctx) return;
    const t = this.ctx.currentTime;
    // Crisp police walkie-talkie beep + static burst
    const osc = this.ctx.createOscillator();
    const gain = this.ctx.createGain();
    osc.type = 'sine';
    osc.frequency.setValueAtTime(isStart ? 1850 : 1420, t);
    osc.frequency.setValueAtTime(isStart ? 2350 : 1120, t + 0.04);
    gain.gain.setValueAtTime(0.14, t);
    gain.gain.exponentialRampToValueAtTime(0.001, t + 0.09);
    osc.connect(this.dispatchFilter || this.sfxGain);
    gain.connect(this.sfxGain);
    osc.connect(gain);
    osc.start(t);
    osc.stop(t + 0.095);
    this._playNoiseBurst(0.06, 1600, 0.12);
  }

  _playSynthesizedVoiceCadence(clip) {
    if (!this.ctx) return;
    const t = this.ctx.currentTime;
    const syllables = clip.isDispatch ? 6 : 4;
    const baseFreq = clip.isDispatch ? 480 : 105; // Deep 105Hz baritone for non-dispatch
    for (let i = 0; i < syllables; i++) {
      const start = t + i * 0.095;
      const osc = this.ctx.createOscillator();
      const gain = this.ctx.createGain();
      osc.type = clip.isDispatch ? 'sawtooth' : 'triangle';
      osc.frequency.setValueAtTime(baseFreq + ((i * 23) % 45), start);
      osc.frequency.linearRampToValueAtTime(baseFreq + ((i * 17) % 30), start + 0.075);
      gain.gain.setValueAtTime(0.08, start);
      gain.gain.exponentialRampToValueAtTime(0.001, start + 0.08);
      osc.connect(gain);
      gain.connect(clip.isDispatch && this.dispatchFilter ? this.dispatchFilter : this.voiceGain);
      osc.start(start);
      osc.stop(start + 0.085);
    }
  }

  _playNoiseBurst(duration = 0.12, filterFreq = 1200, volume = 0.25, filterType = 'bandpass') {
    if (!this.ctx) return;
    const sampleRate = this.ctx.sampleRate;
    const length = Math.max(1, Math.floor(sampleRate * duration));
    const buffer = this.ctx.createBuffer(1, length, sampleRate);
    const data = buffer.getChannelData(0);
    for (let i = 0; i < length; i++) {
      data[i] = (Math.random() * 2 - 1) * Math.pow(1 - i / length, 1.35);
    }

    const src = this.ctx.createBufferSource();
    src.buffer = buffer;

    const filter = this.ctx.createBiquadFilter();
    filter.type = filterType;
    filter.frequency.value = filterFreq;
    filter.Q.value = 1.4;

    const gain = this.ctx.createGain();
    const now = this.ctx.currentTime;
    gain.gain.setValueAtTime(volume, now);
    gain.gain.exponentialRampToValueAtTime(0.001, now + duration);

    src.connect(filter);
    filter.connect(gain);
    gain.connect(this.sfxGain);

    src.start(now);
    src.stop(now + duration);
  }

  /**
   * Procedural & Spatial SFX synthesizer for weapons, explosions, cars, cash & UI
   */
  playSFX(sfxId, options = {}) {
    if (this.muted) return;
    this.ensureContext();
    if (!this.ctx) return;

    const t = this.ctx.currentTime;
    const id = String(sfxId || 'gunshot').toLowerCase();
    const vol = Math.min(1.0, Math.max(0.05, options.volume ?? 1.0));

    if (id === 'mac10' || id === 'smg' || id === 'uzi' || id === 'gunshot') {
      // Rapid punchy SMG pop + metallic bolt click
      this._playNoiseBurst(0.075, 1650, 0.32 * vol, 'bandpass');
      const osc = this.ctx.createOscillator();
      const g = this.ctx.createGain();
      osc.type = 'sawtooth';
      osc.frequency.setValueAtTime(260, t);
      osc.frequency.exponentialRampToValueAtTime(55, t + 0.065);
      g.gain.setValueAtTime(0.28 * vol, t);
      g.gain.exponentialRampToValueAtTime(0.001, t + 0.07);
      osc.connect(g);
      g.connect(this.sfxGain);
      osc.start(t);
      osc.stop(t + 0.072);
    } else if (id === 'revolver' || id === 'pistol' || id === 'python') {
      // Heavy .357 Magnum crack
      this._playNoiseBurst(0.14, 1200, 0.44 * vol, 'bandpass');
      const osc = this.ctx.createOscillator();
      const g = this.ctx.createGain();
      osc.type = 'triangle';
      osc.frequency.setValueAtTime(340, t);
      osc.frequency.exponentialRampToValueAtTime(48, t + 0.13);
      g.gain.setValueAtTime(0.38 * vol, t);
      g.gain.exponentialRampToValueAtTime(0.001, t + 0.135);
      osc.connect(g);
      g.connect(this.sfxGain);
      osc.start(t);
      osc.stop(t + 0.14);
    } else if (id === 'shotgun') {
      // Deep booming 12-gauge blast
      this._playNoiseBurst(0.24, 720, 0.58 * vol, 'lowpass');
      const osc = this.ctx.createOscillator();
      const g = this.ctx.createGain();
      osc.type = 'sawtooth';
      osc.frequency.setValueAtTime(175, t);
      osc.frequency.exponentialRampToValueAtTime(34, t + 0.22);
      g.gain.setValueAtTime(0.45 * vol, t);
      g.gain.exponentialRampToValueAtTime(0.001, t + 0.23);
      osc.connect(g);
      g.connect(this.sfxGain);
      osc.start(t);
      osc.stop(t + 0.24);
    } else if (id === 'm16' || id === 'rifle') {
      // Sharp high-velocity rifle crack
      this._playNoiseBurst(0.095, 2200, 0.38 * vol, 'bandpass');
      const osc = this.ctx.createOscillator();
      const g = this.ctx.createGain();
      osc.type = 'square';
      osc.frequency.setValueAtTime(390, t);
      osc.frequency.exponentialRampToValueAtTime(68, t + 0.085);
      g.gain.setValueAtTime(0.28 * vol, t);
      g.gain.exponentialRampToValueAtTime(0.001, t + 0.09);
      osc.connect(g);
      g.connect(this.sfxGain);
      osc.start(t);
      osc.stop(t + 0.095);
    } else if (id === 'stun_baton' || id === 'baton') {
      // Crisp 1980s high-voltage neon stun baton electric zap
      this._playNoiseBurst(0.09, 3200, 0.22 * vol, 'bandpass');
      const osc = this.ctx.createOscillator();
      const g = this.ctx.createGain();
      osc.type = 'sawtooth';
      osc.frequency.setValueAtTime(640, t);
      osc.frequency.linearRampToValueAtTime(1180, t + 0.05);
      osc.frequency.linearRampToValueAtTime(420, t + 0.12);
      g.gain.setValueAtTime(0.22 * vol, t);
      g.gain.exponentialRampToValueAtTime(0.001, t + 0.14);
      osc.connect(g);
      g.connect(this.sfxGain);
      osc.start(t);
      osc.stop(t + 0.15);
    } else if (id === 'flamethrower' || id === 'fire' || id === 'molotov') {
      // Roaring flame whoosh
      this._playNoiseBurst(0.32, 540, 0.36 * vol, 'bandpass');
    } else if (id === 'rpg' || id === 'rocket') {
      // Rocket launch whoosh + ignition thump
      this._playNoiseBurst(0.38, 950, 0.45 * vol, 'bandpass');
      const osc = this.ctx.createOscillator();
      const g = this.ctx.createGain();
      osc.type = 'sine';
      osc.frequency.setValueAtTime(140, t);
      osc.frequency.exponentialRampToValueAtTime(42, t + 0.28);
      g.gain.setValueAtTime(0.4 * vol, t);
      g.gain.exponentialRampToValueAtTime(0.001, t + 0.3);
      osc.connect(g);
      g.connect(this.sfxGain);
      osc.start(t);
      osc.stop(t + 0.31);
    } else if (id === 'katana' || id === 'melee' || id === 'fists' || id === 'punch') {
      // Crisp blade slash / impact thwack
      this._playNoiseBurst(0.08, 2800, 0.28 * vol, 'highpass');
      const osc = this.ctx.createOscillator();
      const g = this.ctx.createGain();
      osc.type = 'triangle';
      osc.frequency.setValueAtTime(520, t);
      osc.frequency.exponentialRampToValueAtTime(95, t + 0.08);
      g.gain.setValueAtTime(0.24 * vol, t);
      g.gain.exponentialRampToValueAtTime(0.001, t + 0.085);
      osc.connect(g);
      g.connect(this.sfxGain);
      osc.start(t);
      osc.stop(t + 0.09);
    } else if (id === 'explosion' || id === 'kaboom') {
      // Massive sub-bass detonation + debris crackle
      this._playNoiseBurst(0.75, 380, 0.72 * vol, 'lowpass');
      this._playNoiseBurst(0.45, 1450, 0.38 * vol, 'bandpass');
      const osc = this.ctx.createOscillator();
      const g = this.ctx.createGain();
      osc.type = 'sine';
      osc.frequency.setValueAtTime(125, t);
      osc.frequency.exponentialRampToValueAtTime(22, t + 0.65);
      g.gain.setValueAtTime(0.68 * vol, t);
      g.gain.exponentialRampToValueAtTime(0.001, t + 0.68);
      osc.connect(g);
      g.connect(this.sfxGain);
      osc.start(t);
      osc.stop(t + 0.7);
    } else if (id === 'car_crash' || id === 'crash' || id === 'sparks') {
      // Metallic crunch + high spark ping
      this._playNoiseBurst(0.22, 1100, 0.42 * vol, 'bandpass');
      const osc = this.ctx.createOscillator();
      const g = this.ctx.createGain();
      osc.type = 'sawtooth';
      osc.frequency.setValueAtTime(195, t);
      osc.frequency.exponentialRampToValueAtTime(48, t + 0.16);
      g.gain.setValueAtTime(0.32 * vol, t);
      g.gain.exponentialRampToValueAtTime(0.001, t + 0.18);
      osc.connect(g);
      g.connect(this.sfxGain);
      osc.start(t);
      osc.stop(t + 0.19);
    } else if (id === 'cop_takedown' || id === 'takedown') {
      // Arcade brass/synth power chord stinger + crash
      const notes = [523.25, 659.25, 783.99, 1046.5];
      notes.forEach((freq, idx) => {
        const start = t + idx * 0.055;
        const osc = this.ctx.createOscillator();
        const g = this.ctx.createGain();
        osc.type = 'sawtooth';
        osc.frequency.setValueAtTime(freq, start);
        g.gain.setValueAtTime(0.2 * vol, start);
        g.gain.exponentialRampToValueAtTime(0.001, start + 0.24);
        osc.connect(g);
        g.connect(this.sfxGain);
        osc.start(start);
        osc.stop(start + 0.25);
      });
    } else if (id === 'cash' || id === 'pickup' || id === 'deal') {
      // Crisp 80s arcade register chime
      const notes = [987.77, 1318.51];
      notes.forEach((freq, idx) => {
        const start = t + idx * 0.07;
        const osc = this.ctx.createOscillator();
        const g = this.ctx.createGain();
        osc.type = 'sine';
        osc.frequency.setValueAtTime(freq, start);
        g.gain.setValueAtTime(0.22 * vol, start);
        g.gain.exponentialRampToValueAtTime(0.001, start + 0.18);
        osc.connect(g);
        g.connect(this.sfxGain);
        osc.start(start);
        osc.stop(start + 0.19);
      });
    } else if (id === 'pager' || id === 'beep' || id === 'ui_click' || id === 'near_miss') {
      // Classic 80s Motorola pager two-tone beep
      const osc = this.ctx.createOscillator();
      const g = this.ctx.createGain();
      osc.type = 'square';
      osc.frequency.setValueAtTime(id === 'near_miss' ? 880 : 2048, t);
      osc.frequency.setValueAtTime(id === 'near_miss' ? 1174.66 : 2560, t + 0.06);
      g.gain.setValueAtTime(0.14 * vol, t);
      g.gain.exponentialRampToValueAtTime(0.001, t + 0.13);
      osc.connect(g);
      g.connect(this.sfxGain);
      osc.start(t);
      osc.stop(t + 0.14);
    } else if (id === 'radio_tune') {
      this._playNoiseBurst(0.11, 2400, 0.18 * vol, 'bandpass');
    }
  }

  /**
   * Updates continuous vehicle RPM, drift tire screech, police wail siren, and
   * warm 80s synthesized fallback loop if static MP3 is still loading.
   */
  update(dt, gameState = {}) {
    if (!this.ctx) return;
    if (this.ctx.state === 'suspended') {
      if (this.unlocked) {
        this.ctx.resume().catch(() => {});
      }
      return;
    }
    if (this.ctx.state !== 'running' || this.muted) return;

    const now = this.ctx.currentTime;
    const inVehicle = Boolean(gameState.inVehicle || gameState.driving || gameState.currentVehicle);
    const inAircraft = Boolean(
      gameState.inAircraft ||
        gameState.currentVehicle?.isAircraft ||
        gameState.playerState?.currentVehicle?.isAircraft
    );
    const speed = Math.abs(
      gameState.speed ??
        gameState.vehicleSpeed ??
        gameState.currentVehicle?.speed ??
        0
    );
    const isDrifting = Boolean(
      gameState.drifting ||
        gameState.isDrifting ||
        gameState.currentVehicle?.drifting
    );

    // 1. Continuous Car Engine RPM or 14Hz Aircraft Rotor/Propeller Modulation
    if (this.engineOsc && this.engineSubOsc && this.engineGain) {
      if (inAircraft) {
        this._rotorPhase = ((this._rotorPhase || 0) + dt * 14) % 1;
        const bladePulse = Math.sin(this._rotorPhase * Math.PI * 2);
        const vehType = String(gameState.currentVehicle?.type || '').toLowerCase();
        const isHeli = vehType.includes('heli') || vehType.includes('maverick');
        const rpmRatio = Math.min(1.0, speed / 48);
        const baseFreq = isHeli
          ? 44 + rpmRatio * 36 + bladePulse * 15
          : 68 + rpmRatio * 84 + bladePulse * 12;
        this.engineOsc.frequency.setTargetAtTime(baseFreq, now, 0.025);
        this.engineSubOsc.frequency.setTargetAtTime(baseFreq * 0.5 + bladePulse * 6, now, 0.025);
        const thrumGain = 0.085 + rpmRatio * 0.065 + Math.max(0, bladePulse) * 0.045;
        this.engineGain.gain.setTargetAtTime(thrumGain, now, 0.03);
      } else if (inVehicle) {
        const rpmRatio = Math.min(1.0, speed / 38);
        const gearMod = (speed % 11) / 11;
        const baseFreq = 52 + rpmRatio * 95 + gearMod * 28;
        this.engineOsc.frequency.setTargetAtTime(baseFreq, now, 0.05);
        this.engineSubOsc.frequency.setTargetAtTime(baseFreq * 0.5, now, 0.05);
        this.engineGain.gain.setTargetAtTime(0.07 + rpmRatio * 0.08, now, 0.06);
      } else {
        this.engineGain.gain.setTargetAtTime(0.0001, now, 0.08);
      }
    }

    // 2. Drift tire screech burst (ground vehicles only)
    if (inVehicle && !inAircraft && isDrifting && speed > 6) {
      this._screechCooldown = (this._screechCooldown || 0) - dt;
      if (this._screechCooldown <= 0) {
        this._screechCooldown = 0.09;
        this._playNoiseBurst(0.11, 2900, 0.11, 'bandpass');
      }
    }

    // 3. Police Wail / Yelp Siren modulation based on wanted level & closest cop
    const wanted = Number(gameState.wantedLevel ?? gameState.wantedStars ?? 0);
    if (this.sirenOsc && this.sirenGain) {
      if (wanted > 0) {
        this.sirenPhase += dt * (wanted >= 3 ? 4.8 : 2.2);
        const sweep = Math.sin(this.sirenPhase * Math.PI * 2);
        const freq = 760 + sweep * 260;
        this.sirenOsc.frequency.setTargetAtTime(freq, now, 0.03);
        const targetGain = Math.min(0.11, 0.035 + wanted * 0.015);
        this.sirenGain.gain.setTargetAtTime(targetGain, now, 0.08);
      } else {
        this.sirenGain.gain.setTargetAtTime(0.0001, now, 0.1);
      }
    }

    // 4. Warm 80s synthesized fallback groove if radio station is active & HTMLAudioElement is paused/decoding
    if (this.radioPaused) return;

    const station = RADIO_STATIONS[this.stationIndex];
    const htmlRadioPlaying =
      this.currentRadioAudio &&
      !this.currentRadioAudio.paused &&
      !this.currentRadioAudio.__vcLoadFailed &&
      this.currentRadioAudio.currentTime > 0;

    if (station && station.bpm > 0 && !htmlRadioPlaying) {
      const stepDuration = 60 / station.bpm / 2; // 8th notes
      this.synthRadioTimer += dt;
      if (this.synthRadioTimer >= stepDuration) {
        this.synthRadioTimer %= stepDuration;
        this._triggerSynthRadioStep(station, this.synthStepIndex++);
      }
    }
  }

  _triggerSynthRadioStep(station, step) {
    if (!this.ctx || !this.musicGain) return;
    const t = this.ctx.currentTime;
    const barStep = step % 8;
    const chordIdx = Math.floor(step / 8) % station.chordProg.length;
    const semitoneOffset = station.chordProg[chordIdx];
    const arpOffsets = [0, 7, 12, 7, 3, 7, 10, 12];
    const noteSemis = semitoneOffset + arpOffsets[barStep];
    const freq = station.rootNote * Math.pow(2, noteSemis / 12);

    // 1. Synth Arp Lead
    const osc = this.ctx.createOscillator();
    const gain = this.ctx.createGain();
    osc.type = station.id === 'v_rock' ? 'sawtooth' : 'triangle';
    osc.frequency.setValueAtTime(barStep % 2 === 0 ? freq * 0.5 : freq, t);

    gain.gain.setValueAtTime(0.22, t);
    gain.gain.exponentialRampToValueAtTime(0.001, t + 0.19);

    osc.connect(gain);
    gain.connect(this.musicGain);
    osc.start(t);
    osc.stop(t + 0.2);

    // 2. Punchy 80s Kick & Snare Drum rhythm
    if (barStep === 0 || barStep === 4) {
      const kickOsc = this.ctx.createOscillator();
      const kickGain = this.ctx.createGain();
      kickOsc.type = 'sine';
      kickOsc.frequency.setValueAtTime(130, t);
      kickOsc.frequency.exponentialRampToValueAtTime(42, t + 0.12);
      kickGain.gain.setValueAtTime(0.25, t);
      kickGain.gain.exponentialRampToValueAtTime(0.001, t + 0.14);
      kickOsc.connect(kickGain);
      kickGain.connect(this.musicGain);
      kickOsc.start(t);
      kickOsc.stop(t + 0.15);
    } else if (barStep === 2 || barStep === 6) {
      this._playNoiseBurst(0.08, 1800, 0.16, 'bandpass');
    }
  }
}

// ============================================================================
// MAIN VFX, COMIC HUD & SPATIAL AUDIO SYSTEM
// ============================================================================
