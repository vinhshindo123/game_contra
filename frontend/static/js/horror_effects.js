/**
 * Horror Effects Controller for CONTRA: HỒNG THỦY KÝ SINH
 * Jump-scares, glitch effects, blood drips, screen effects
 */

// ==================== STATE ====================
let horrorState = {
    glitchTimer: null,
    jumpscareCooldown: false,
    lastJumpscareTime: 0,
    jumpscareCooldownTime: 30000, // 30 seconds
    parasiteBugs: [],
    bloodDrips: [],
    darknessActive: false,
};

// ==================== GLITCH EFFECT ====================
function triggerGlitch(intensity, duration) {
    const canvas = document.getElementById('game-canvas');
    const glitchOverlay = document.getElementById('glitch-overlay');
    
    if (!canvas) return;
    
    // Add glitch class to canvas
    canvas.classList.add('glitch-active');
    
    // Show glitch overlay with intensity
    if (glitchOverlay) {
        glitchOverlay.style.opacity = intensity * 0.5;
        glitchOverlay.style.background = `
            repeating-linear-gradient(
                0deg,
                transparent,
                transparent ${Math.random() * 3}px,
                rgba(255, 255, 255, ${intensity * 0.1}) ${Math.random() * 2}px,
                rgba(255, 255, 255, ${intensity * 0.05}) ${Math.random() * 4}px
            )
        `;
    }
    
    // Chromatic aberration flash (high intensity only)
    if (intensity > 0.5) {
        canvas.classList.add('chromatic-aberration');
        setTimeout(() => canvas.classList.remove('chromatic-aberration'), duration * 1000 * 0.5);
    }
    
    // Color inversion flash (high intensity)
    if (intensity > 0.7 && Math.random() < 0.3) {
        canvas.classList.add('color-invert');
        setTimeout(() => canvas.classList.remove('color-invert'), 150);
    }
    
    // Clear glitch after duration
    if (horrorState.glitchTimer) clearTimeout(horrorState.glitchTimer);
    horrorState.glitchTimer = setTimeout(() => {
        canvas.classList.remove('glitch-active');
        if (glitchOverlay) {
            glitchOverlay.style.opacity = '0';
        }
    }, duration * 1000);
}

// ==================== JUMP-SCARE ====================
function triggerJumpscare(imageKey, opacity) {
    // Cooldown check
    const now = Date.now();
    if (horrorState.jumpscareCooldown && 
        now - horrorState.lastJumpscareTime < horrorState.jumpscareCooldownTime) {
        console.log('[Horror] Jump-scare blocked by cooldown');
        return;
    }
    
    horrorState.jumpscareCooldown = true;
    horrorState.lastJumpscareTime = now;
    
    // Create overlay
    const overlay = document.createElement('div');
    overlay.className = 'jumpscare-overlay jumpscare-flash';
    
    // Set image based on key
    const imageMap = {
        'jumpscare_corpse_sewer': '/static/assets/sprites/effects/jumpscare_corpse.png',
        'jumpscare_white_face': '/static/assets/sprites/effects/jumpscare_face.png',
        'jumpscare_bone_trees': '/static/assets/sprites/effects/jumpscare_trees.png',
        'jumpscare_falling_corpse': '/static/assets/sprites/effects/jumpscare_corpse.png',
        'jumpscare_player_face': '/static/assets/sprites/effects/jumpscare_face.png',
        'jumpscare_default': '/static/assets/sprites/effects/jumpscare_face.png',
    };
    
    const imagePath = imageMap[imageKey] || imageMap['jumpscare_default'];
    overlay.style.backgroundImage = `url(${imagePath})`;
    
    // Add to body
    document.body.appendChild(overlay);
    
    // Play scream sound (via AudioContext if available)
    playHorrorSound('scream');
    
    // Screen shake
    if (window.ui) {
        window.ui.applyScreenShake(
            (Math.random() - 0.5) * 20,
            (Math.random() - 0.5) * 15
        );
    }
    
    // Remove after animation
    setTimeout(() => {
        overlay.remove();
        
        // Reset cooldown
        setTimeout(() => {
            horrorState.jumpscareCooldown = false;
        }, horrorState.jumpscareCooldownTime);
    }, 500);
    
    console.log('[Horror] Jump-scare triggered:', imageKey);
}

// ==================== HORROR SOUND ====================
function playHorrorSound(type) {
    try {
        const audioCtx = new (window.AudioContext || window.webkitAudioContext)();
        const oscillator = audioCtx.createOscillator();
        const gainNode = audioCtx.createGain();
        
        oscillator.connect(gainNode);
        gainNode.connect(audioCtx.destination);
        
        if (type === 'scream') {
            oscillator.type = 'sawtooth';
            oscillator.frequency.setValueAtTime(800, audioCtx.currentTime);
            oscillator.frequency.exponentialRampToValueAtTime(200, audioCtx.currentTime + 0.5);
            gainNode.gain.setValueAtTime(0.3, audioCtx.currentTime);
            gainNode.gain.exponentialRampToValueAtTime(0.01, audioCtx.currentTime + 0.5);
            oscillator.start(audioCtx.currentTime);
            oscillator.stop(audioCtx.currentTime + 0.5);
        } else if (type === 'heartbeat') {
            oscillator.type = 'sine';
            oscillator.frequency.setValueAtTime(50, audioCtx.currentTime);
            gainNode.gain.setValueAtTime(0.4, audioCtx.currentTime);
            gainNode.gain.exponentialRampToValueAtTime(0.01, audioCtx.currentTime + 0.2);
            oscillator.start(audioCtx.currentTime);
            oscillator.stop(audioCtx.currentTime + 0.2);
        } else if (type === 'whisper') {
            // White noise burst
            const bufferSize = audioCtx.sampleRate * 0.3;
            const buffer = audioCtx.createBuffer(1, bufferSize, audioCtx.sampleRate);
            const data = buffer.getChannelData(0);
            for (let i = 0; i < bufferSize; i++) {
                data[i] = Math.random() * 2 - 1;
            }
            const noise = audioCtx.createBufferSource();
            noise.buffer = buffer;
            const noiseGain = audioCtx.createGain();
            noiseGain.gain.setValueAtTime(0.1, audioCtx.currentTime);
            noiseGain.gain.exponentialRampToValueAtTime(0.01, audioCtx.currentTime + 0.3);
            noise.connect(noiseGain);
            noiseGain.connect(audioCtx.destination);
            noise.start(audioCtx.currentTime);
            noise.stop(audioCtx.currentTime + 0.3);
        }
    } catch (e) {
        // Audio not supported or blocked
    }
}

// ==================== BLOOD DRIP ====================
function spawnBloodDripEffect(x) {
    const drip = document.createElement('div');
    drip.className = 'blood-drip';
    drip.style.left = x + 'px';
    
    document.getElementById('hud-overlay')?.appendChild(drip);
    
    horrorState.bloodDrips.push(drip);
    
    // Cleanup
    setTimeout(() => {
        drip.remove();
        horrorState.bloodDrips = horrorState.bloodDrips.filter(d => d !== drip);
    }, 3000);
}

// ==================== DARKNESS EFFECT (Stage 2) ====================
function setDarkness(active) {
    const hudOverlay = document.getElementById('hud-overlay');
    if (!hudOverlay) return;
    
    if (active && !horrorState.darknessActive) {
        horrorState.darknessActive = true;
        
        const darkness = document.createElement('div');
        darkness.className = 'darkness-overlay';
        darkness.id = 'darkness-overlay';
        hudOverlay.appendChild(darkness);
        
        console.log('[Horror] Darkness activated');
    } else if (!active && horrorState.darknessActive) {
        horrorState.darknessActive = false;
        
        const darkness = document.getElementById('darkness-overlay');
        if (darkness) darkness.remove();
        
        console.log('[Horror] Darkness deactivated');
    }
}

// ==================== SCREEN CRACK ====================
function showScreenCrack(intensity) {
    const hudOverlay = document.getElementById('hud-overlay');
    if (!hudOverlay) return;
    
    // Remove existing crack
    document.querySelector('.screen-crack')?.remove();
    
    if (intensity > 0.5) {
        const crack = document.createElement('div');
        crack.className = 'screen-crack';
        crack.style.opacity = intensity;
        hudOverlay.appendChild(crack);
        
        // Auto-remove
        setTimeout(() => {
            crack.remove();
        }, 3000);
    }
}

// ==================== HEARTBEAT PULSE ====================
function triggerHeartbeatEffect(intensity) {
    const canvas = document.getElementById('game-canvas');
    if (!canvas) return;
    
    if (intensity > 0.3) {
        canvas.classList.add('heartbeat-pulse');
        playHorrorSound('heartbeat');
        setTimeout(() => canvas.classList.remove('heartbeat-pulse'), 500);
    }
}

// ==================== RANDOM AMBIENT HORROR ====================
function startAmbientHorror() {
    // Random whispers at high infection
    setInterval(() => {
        if (Math.random() < 0.1) {
            playHorrorSound('whisper');
        }
    }, 8000);
    
    // Random blood drips
    setInterval(() => {
        if (Math.random() < 0.15) {
            spawnBloodDripEffect(Math.random() * 1280);
        }
    }, 5000);
}

// ==================== INIT ====================
window.addEventListener('load', () => {
    startAmbientHorror();
    console.log('[Horror] Effects system ready');
});

// ==================== EXPORT ====================
window.horrorEffects = {
    triggerGlitch,
    triggerJumpscare,
    playHorrorSound,
    spawnBloodDripEffect,
    setDarkness,
    showScreenCrack,
    triggerHeartbeatEffect,
    getState: () => horrorState,
};

// Thêm vào cuối file horror_effects.js:

// ==================== SERVER EVENT LISTENERS ====================
// These are called from game_client.js when receiving events

function onServerGlitch(intensity, duration) {
    triggerGlitch(intensity, duration);
}

function onServerJumpscare(imageKey) {
    triggerJumpscare(imageKey, 1.0);
}

function onServerDarkness(active) {
    setDarkness(active);
}

function onServerHeartbeat(intensity) {
    triggerHeartbeatEffect(intensity);
}

function onServerScreenCrack(intensity) {
    showScreenCrack(intensity);
}

// Export additional functions
window.horrorEffects.onServerGlitch = onServerGlitch;
window.horrorEffects.onServerJumpscare = onServerJumpscare;
window.horrorEffects.onServerDarkness = onServerDarkness;
window.horrorEffects.onServerHeartbeat = onServerHeartbeat;
window.horrorEffects.onServerScreenCrack = onServerScreenCrack;