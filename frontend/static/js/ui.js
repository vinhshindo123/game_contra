/**
 * UI Controller for CONTRA: HỒNG THỦY KÝ SINH
 * HUD updates, health bars, weapon display, boss health
 */

// ==================== HUD UPDATE ====================
function updateHUD(gameState) {
    if (!gameState) return;
    
    const hud = gameState.hud;
    const player = gameState.player;
    const effects = gameState.effects || {};
    
    // Health bar
    if (hud) {
        updateHealthBar(hud.health_percentage || 0);
        updateInfectionBar(hud.infection_percentage || 0);
        updateWeaponDisplay(hud.current_weapon || 'DEFAULT');
        updateBombDisplay(hud.bombs || 0);
        updateScore(hud.score || 0);
        updateLives(hud.lives || 0);
        updateBossHUD(hud);
    }
    
    // Infection stage visual effects
    if (player) {
        updateInfectionEffects(player.infection_stage || 'CLEAN', player.infection || 0);
    }
    
    // Parasite overlay
    if (effects.parasite_overlay) {
        updateParasiteOverlay(effects.parasite_overlay);
    }
}

// ==================== HEALTH BAR ====================
function updateHealthBar(percentage) {
    const fill = document.getElementById('health-fill');
    const text = document.getElementById('health-value');
    const width = Math.max(0, Math.min(100, percentage));
    if (fill) {
        fill.style.width = (192 * width / 100) + 'px';
        
        if (width < 30) {
            fill.classList.add('hud-warning');
        } else {
            fill.classList.remove('hud-warning');
        }
    }
    if (text) {
        text.textContent = `${Math.round(width)}/100`;
    }
}

// ==================== INFECTION BAR ====================
function updateInfectionBar(percentage) {
    const fill = document.getElementById('infection-fill');
    if (fill) {
        // Convert percentage (0-100) to width (0-192)
        const width = (192 * percentage) / 100;
        fill.style.width = width + 'px';
        
        // Color changes based on infection level
        if (percentage > 90) {
            fill.style.background = 'linear-gradient(180deg, #ff0000 0%, #660000 100%)';
            fill.style.boxShadow = '0 0 12px rgba(255, 0, 0, 0.8)';
        } else if (percentage > 60) {
            fill.style.background = 'linear-gradient(180deg, #ff6600 0%, #993300 100%)';
            fill.style.boxShadow = '0 0 8px rgba(255, 102, 0, 0.6)';
        } else if (percentage > 30) {
            fill.style.background = 'linear-gradient(180deg, #cc66ff 0%, #660099 100%)';
            fill.style.boxShadow = '0 0 6px rgba(139, 0, 255, 0.5)';
        }
    }
}

// ==================== WEAPON DISPLAY ====================
function updateWeaponDisplay(weapon) {
    const icon = document.getElementById('weapon-icon');
    const name = document.getElementById('weapon-name');
    const weaponSymbols = {
        'DEFAULT': '🔫',
        'MACHINE_GUN': '🔫',
        'SPREAD': '💥',
        'LASER': '⚡',
        'FLAME_THROWER': '🔥',
        'BOMB_LAUNCHER': '💣',
        'RAPID_FIRE': '⚡',
    };
    const symbol = weaponSymbols[weapon] || '🔫';
    if (icon) {
        icon.textContent = symbol;
        icon.style.transform = 'scale(1.2)';
        icon.style.color = '#ffff00';
        setTimeout(() => {
            icon.style.transform = 'scale(1)';
            icon.style.color = '#ffffff';
        }, 150);
    }
    if (name) {
        name.textContent = weapon.replace('_', ' ');
    }
}

// ==================== BOMB DISPLAY ====================
function updateBombDisplay(count) {
    const bombCount = document.getElementById('bomb-count');
    if (bombCount) {
        bombCount.textContent = 'x' + count;
        
        if (count > 0) {
            bombCount.style.color = '#ff4444';
        } else {
            bombCount.style.color = '#666666';
        }
    }
}

// ==================== SCORE & LIVES ====================
function updateScore(score) {
    const scoreEl = document.getElementById('score-value');
    if (scoreEl) {
        scoreEl.textContent = score.toString().padStart(6, '0');
    }
}

function updateStage(stageName) {
    const stageEl = document.getElementById('stage-value');
    if (stageEl && stageName) {
        stageEl.textContent = stageName;
    }
}

function updateLives(lives) {
    const livesEl = document.getElementById('hud-lives');
    if (livesEl) {
        livesEl.textContent = lives;
        
        if (lives <= 1) {
            livesEl.style.color = '#ff0000';
            livesEl.classList.add('hud-warning');
        } else {
            livesEl.style.color = '#ff4444';
            livesEl.classList.remove('hud-warning');
        }
    }
}

// ==================== BOSS HUD ====================
function updateBossHUD(hud) {
    const bossHud = document.getElementById('boss-hud');
    const bossName = document.getElementById('boss-name');
    const bossFill = document.getElementById('boss-bar-fill');
    
    if (hud.boss_active) {
        bossHud.style.display = 'block';
        bossName.textContent = hud.boss_name || 'BOSS';
        const bossPercentage = Math.max(0, Math.min(100, hud.boss_hp_percentage || 100));
        bossFill.style.width = (392 * bossPercentage / 100) + 'px';
    } else {
        bossHud.style.display = 'none';
    }
}

// ==================== INFECTION VISUAL EFFECTS ====================
function updateInfectionEffects(stage, infectionLevel) {
    const canvas = document.getElementById('game-canvas');
    if (!canvas) return;
    
    switch (stage) {
        case 'CLEAN':
            canvas.classList.remove('chromatic-aberration', 'scanlines');
            document.querySelector('.vignette-pulse')?.remove();
            break;
            
        case 'STAGE_1':
            // Subtle effects
            if (Math.random() < 0.05) {
                canvas.classList.add('glitch-active');
                setTimeout(() => canvas.classList.remove('glitch-active'), 300);
            }
            break;
            
        case 'STAGE_2':
            // Moderate effects
            canvas.classList.add('scanlines');
            if (Math.random() < 0.1) {
                canvas.classList.add('glitch-active');
                setTimeout(() => canvas.classList.remove('glitch-active'), 500);
            }
            break;
            
        case 'STAGE_3':
            // Severe effects
            canvas.classList.add('scanlines', 'chromatic-aberration');
            if (Math.random() < 0.2) {
                canvas.classList.add('glitch-active');
                setTimeout(() => canvas.classList.remove('glitch-active'), 700);
            }
            
            // Add vignette pulse
            if (!document.querySelector('.vignette-pulse')) {
                const vignette = document.createElement('div');
                vignette.className = 'vignette-pulse';
                document.getElementById('hud-overlay').appendChild(vignette);
            }
            break;
            
        case 'TRANSFORMED':
            // Screen crack
            if (!document.querySelector('.screen-crack')) {
                const crack = document.createElement('div');
                crack.className = 'screen-crack';
                document.getElementById('hud-overlay').appendChild(crack);
            }
            break;
    }
}

// ==================== PARASITE OVERLAY ====================
function updateParasiteOverlay(parasiteData) {
    const hudOverlay = document.getElementById('hud-overlay');
    if (!hudOverlay) return;
    
    // Remove old bugs
    document.querySelectorAll('.parasite-bug').forEach(el => el.remove());
    
    // Add current bugs
    if (parasiteData.bugs) {
        for (const bug of parasiteData.bugs) {
            const bugEl = document.createElement('img');
            bugEl.className = 'parasite-bug';
            bugEl.src = '/static/assets/sprites/effects/parasite_bug_overlay.png';
            bugEl.style.position = 'absolute';
            bugEl.style.left = bug.x + 'px';
            bugEl.style.top = bug.y + 'px';
            bugEl.style.width = bug.size + 'px';
            bugEl.style.height = bug.size + 'px';
            bugEl.style.opacity = bug.opacity;
            bugEl.style.transform = `rotate(${bug.rotation}deg)`;
            
            hudOverlay.appendChild(bugEl);
        }
    }
}

// ==================== CALM PROGRESS ====================
function showCalmProgress(progress) {
    const calmEl = document.getElementById('calm-progress');
    const fill = document.getElementById('calm-progress-fill');
    
    if (progress > 0) {
        calmEl.style.display = 'block';
        fill.style.width = (progress * 100) + '%';
    } else {
        calmEl.style.display = 'none';
    }
}

// ==================== UPDATE EFFECTS FROM SERVER ====================
function updateEffects(effects) {
    if (!effects) return;
    
    // Glitch
    if (effects.glitch && effects.glitch.is_active && window.horrorEffects) {
        window.horrorEffects.triggerGlitch(
            effects.glitch.intensity || 0.3,
            effects.glitch.duration || 0.5
        );
    }
    
    // Jump-scare
    if (effects.jumpscare && effects.jumpscare.is_active && window.horrorEffects) {
        window.horrorEffects.triggerJumpscare(
            effects.jumpscare.image || 'jumpscare_default',
            effects.jumpscare.opacity || 1
        );
    }
    
    // Parasite overlay
    if (effects.parasite_overlay) {
        updateParasiteOverlay(effects.parasite_overlay);
    }
    
    // Screen shake
    if (effects.glitch) {
        const shakeX = effects.glitch.shake_x || 0;
        const shakeY = effects.glitch.shake_y || 0;
        if (shakeX !== 0 || shakeY !== 0) {
            applyScreenShake(shakeX, shakeY);
        }
    }
}

// ==================== SCREEN SHAKE ====================
function applyScreenShake(x, y) {
    const canvas = document.getElementById('game-canvas');
    if (canvas) {
        canvas.style.transform = `translate(calc(-50% + ${x}px), calc(-50% + ${y}px))`;
        
        // Reset after short delay
        setTimeout(() => {
            canvas.style.transform = 'translate(-50%, -50%)';
        }, 100);
    }
}

// ==================== BLOOD EFFECT ====================
function spawnBloodDrip(x) {
    const drip = document.createElement('div');
    drip.className = 'blood-drip';
    drip.style.left = x + 'px';
    
    document.getElementById('hud-overlay').appendChild(drip);
    
    // Remove after animation
    setTimeout(() => drip.remove(), 3000);
}

// ==================== HEARTBEAT EFFECT (Stage 5) ====================
function triggerHeartbeat(intensity) {
    const canvas = document.getElementById('game-canvas');
    if (canvas) {
        canvas.classList.add('heartbeat-pulse');
        setTimeout(() => canvas.classList.remove('heartbeat-pulse'), 500);
    }
}

// ==================== EXPORT ====================
window.ui = {
    updateHUD,
    updateHealthBar,
    updateInfectionBar,
    updateWeaponDisplay,
    updateBombDisplay,
    updateScore,
    updateLives,
    updateBossHUD,
    updateInfectionEffects,
    updateParasiteOverlay,
    updateEffects,
    applyScreenShake,
    spawnBloodDrip,
    triggerHeartbeat,
    showCalmProgress,
    updateStage,
};