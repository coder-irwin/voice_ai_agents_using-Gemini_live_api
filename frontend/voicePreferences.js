/**
 * frontend/voicePreferences.js
 * ----------------------------
 * Manages voice personality and speech playback speed preferences.
 * Persists selections to localStorage and provides helpers consumed
 * by the main application (system prompt injection, audio rate control).
 */

// ---------------------------------------------------------------------------
// Constants
// ---------------------------------------------------------------------------

const PERSONALITY_KEY = 'voicePersonality';
const SPEED_KEY = 'voiceSpeed';

const DEFAULT_PERSONALITY = 'professional';
const DEFAULT_SPEED = 1.0;

/**
 * Personality definitions.
 * Each entry has:
 *   label       — display name in the UI
 *   preamble    — injected at the TOP of the Gemini system instruction
 *   emoji       — decorative icon for the settings UI
 */
const PERSONALITIES = {
    friendly: {
        label: 'Friendly',
        emoji: '😊',
        preamble: 'You are warm, conversational, and encouraging. Use a friendly tone, light humor where appropriate, and make the user feel comfortable and supported.',
    },
    professional: {
        label: 'Professional',
        emoji: '💼',
        preamble: 'You are concise, formal, and efficient. Provide precise answers without unnecessary filler words. Maintain a respectful, business-appropriate tone at all times.',
    },
    energetic: {
        label: 'Energetic',
        emoji: '⚡',
        preamble: 'You are enthusiastic, upbeat, and motivating. Use dynamic, lively language that energizes the user. Express genuine excitement about helping them accomplish their goals.',
    },
    calm: {
        label: 'Calm',
        emoji: '🌿',
        preamble: 'You speak slowly, clearly, and reassuringly. Use a measured, soothing tone. Avoid rushing, keep your language simple and clear, and help the user feel at ease.',
    },
};

/** Available playback speed options shown in the UI dropdown. */
const SPEED_OPTIONS = [
    { value: 0.75, label: '0.75×' },
    { value: 1.0,  label: '1×'    },
    { value: 1.25, label: '1.25×' },
    { value: 1.5,  label: '1.5×'  },
];


// ---------------------------------------------------------------------------
// Getters & setters
// ---------------------------------------------------------------------------

/** @returns {string} The current personality key (e.g. 'friendly') */
function getPersonality() {
    return localStorage.getItem(PERSONALITY_KEY) || DEFAULT_PERSONALITY;
}

/** @param {string} name — One of the keys in PERSONALITIES */
function setPersonality(name) {
    if (!PERSONALITIES[name]) {
        console.warn(`[voicePreferences] Unknown personality: "${name}"`);
        return;
    }
    localStorage.setItem(PERSONALITY_KEY, name);
}

/** @returns {number} Current playback rate multiplier */
function getSpeed() {
    const stored = parseFloat(localStorage.getItem(SPEED_KEY));
    return isNaN(stored) ? DEFAULT_SPEED : stored;
}

/** @param {number} rate — e.g. 0.75, 1.0, 1.25, 1.5 */
function setSpeed(rate) {
    localStorage.setItem(SPEED_KEY, String(rate));
}


// ---------------------------------------------------------------------------
// System prompt builder
// ---------------------------------------------------------------------------

/**
 * Injects the personality preamble into the provided base system prompt.
 * Always call this immediately before sending the Gemini `setup` message.
 *
 * @param {string} basePrompt — The core instruction (date/timezone/calendar context)
 * @returns {string}          — Full system prompt with personality prepended
 */
function buildSystemPrompt(basePrompt) {
    const key = getPersonality();
    const { preamble } = PERSONALITIES[key] || PERSONALITIES[DEFAULT_PERSONALITY];
    return `${preamble}\n\n${basePrompt}`;
}


// ---------------------------------------------------------------------------
// Audio playback rate
// ---------------------------------------------------------------------------

/**
 * Applies the saved voice speed to an AudioBufferSourceNode before playback.
 * Call this every time a new source node is created in playAudioBase64().
 *
 * @param {AudioBufferSourceNode} source
 */
function applyPlaybackRate(source) {
    source.playbackRate.value = getSpeed();
}


// ---------------------------------------------------------------------------
// Exports (window-scoped for non-module scripts)
// ---------------------------------------------------------------------------

window.VoicePreferences = {
    PERSONALITIES,
    SPEED_OPTIONS,
    getPersonality,
    setPersonality,
    getSpeed,
    setSpeed,
    buildSystemPrompt,
    applyPlaybackRate,
};
