/**
 * CONTRA: HỒNG THỦY KÝ SINH - HUD Manager
 */

class HUDManager {
    constructor(gameState) {
        this.G = gameState;
        this.elements = {};
        this.cacheElements();
        this.warningActive = false;
    }

    cacheElements() {
        this.elements = {
            // HP
            hpFill: document.getElementById('hp-bar-fill'),
            hpText: document.getElementById('hp-text'),
            
            // Infection
            infectionFill: document.getElementById('infection-bar-fill'),
            infectionText: document.getElementById('infection-text'),
            
            // Weapon
            wpnSymbol: document.getElementById('wpn-symbol'),
            wpnName: document.getElementById('wpn-name'),
            
            // Stats
            bombCount: document.getElementById('bomb-count'),
            livesCount: document.getElementById('lives-count'),
            scoreDisplay: document.getElementById('score-display'),
            
            // Boss
            bossHud: document.getElementById('boss-hud'),
            bossBarFill: document.getElementById('boss-bar-fill'),
            bossPhase: document.getElementById('boss-phase'),
            
            // Boss name display (center screen)
            bossNameDisplay: document.getElementById('boss-name-display'),
            bossNameText: document.getElementById('boss-name-text'),
            
            // Stage info
            stageLabel: document.getElementById('stage-label'),
            enemiesLeft: document.getElementById('enemies-left'),
            stageName: document.getElementById('stage-name'),
            
            // Warning overlay
            warningOverlay: document.getElementById('warning-overlay'),
            
            // Status bar
            statusBar: document.getElementById('status'),
            
            // Game over / Victory
            gameoverOverlay: document.getElementById('gameover-overlay'),
            victoryOverlay: document.getElementById('victory-overlay'),
            goScore: document.getElementById('go-score'),
            goStage: document.getElementById('go-stage'),
            vicScore: document.getElementById('vic-score'),
            
            // Pause
            pauseOverlay: document.getElementById('pause-overlay'),
        };
    }

    update() {
        const h = this.G.hud;
        const p = this.G.player;

        // === HP BAR ===
        if (this.elements.hpFill) {
            const hpPercent = Math.max(0, Math.min(100, h.healthPercentage || 0));
            this.elements.hpFill.style.width = hpPercent + '%';
            
            // Dynamic color
            if (hpPercent > 60) {
                this.elements.hpFill.style.background = 'linear-gradient(90deg, #0f0, #0a0)';
            } else if (hpPercent > 30) {
                this.elements.hpFill.style.background = 'linear-gradient(90deg, #ff0, #f80)';
                this.elements.hpFill.style.animation = 'none';
            } else {
                this.elements.hpFill.style.background = 'linear-gradient(90deg, #f00, #800)';
                this.elements.hpFill.style.animation = 'pulse 0.5s infinite';
            }
        }
        if (this.elements.hpText) {
            this.elements.hpText.textContent = Math.round(h.healthPercentage || 0) + '%';
        }

        // === INFECTION BAR ===
        if (this.elements.infectionFill) {
            const infPercent = Math.max(0, Math.min(100, h.infectionPercentage || 0));
            this.elements.infectionFill.style.width = infPercent + '%';

            if (infPercent > 60) {
                this.elements.infectionFill.style.animation = 'pulse 0.3s infinite';
                this.showWarning(true);
            } else if (infPercent > 30) {
                this.elements.infectionFill.style.animation = 'pulse 0.6s infinite';
                this.showWarning(false);
            } else {
                this.elements.infectionFill.style.animation = 'none';
                this.showWarning(false);
            }
        }
        if (this.elements.infectionText) {
            this.elements.infectionText.textContent = Math.round(h.infectionPercentage || 0) + '%';
        }

        // === WEAPON ===
        if (this.elements.wpnSymbol) {
            const sym = h.currentWeapon || 'M';
            const symbols = { M: 'M', S: 'S', L: 'L', F: 'F', X: 'X', R: 'R' };
            this.elements.wpnSymbol.textContent = symbols[sym] || '-';
            
            const colors = { M: '#ff4444', S: '#ff8800', L: '#4488ff', F: '#ff6600', X: '#ff0000', R: '#ffcc00' };
            this.elements.wpnSymbol.style.color = colors[sym] || '#fff';
            
            // Glow effect for powerful weapons
            if (['L', 'X'].includes(sym)) {
                this.elements.wpnSymbol.style.textShadow = '0 0 8px ' + (colors[sym] || '#fff');
            } else {
                this.elements.wpnSymbol.style.textShadow = 'none';
            }
        }
        if (this.elements.wpnName) {
            const name = h.currentWeapon || 'M';
            const names = { 
                M: 'MACHINE GUN', S: 'SPREAD SHOT', L: 'LASER', 
                F: 'FLAME THROWER', X: 'BOMB LAUNCHER', R: 'RAPID FIRE' 
            };
            this.elements.wpnName.textContent = names[name] || 'PISTOL';
        }

        // === BOMBS ===
        if (this.elements.bombCount) {
            this.elements.bombCount.textContent = 'x' + (h.bombs || 0);
        }

        // === LIVES ===
        if (this.elements.livesCount) {
            const lives = Math.max(0, h.lives || 3);
            const hearts = [];
            for (let i = 0; i < 3; i++) {
                hearts.push(i < lives ? '❤' : '🖤');
            }
            this.elements.livesCount.textContent = 'x' + lives;
        }

        // === SCORE ===
        if (this.elements.scoreDisplay) {
            this.elements.scoreDisplay.textContent = String(h.score || 0).padStart(6, '0');
        }

        // === STAGE INFO ===
        if (this.elements.stageLabel) {
            const stageNames = {
                1: 'MÀN 1: TP CHẠNG VẠNG',
                2: 'MÀN 2: CĂN CỨ NGẦM',
                3: 'MÀN 3: THÁC ĐỘC TỐ',
                4: 'MÀN 4: XƯỞNG MÁU',
                5: 'MÀN 5: TÂM ĐỊA NGỤC',
            };
            this.elements.stageLabel.textContent = stageNames[h.stageNum] || 'MÀN ' + (h.stageNum || 1);
        }
        if (this.elements.enemiesLeft) {
            const left = h.enemiesLeft || 0;
            this.elements.enemiesLeft.textContent = 'QUÁI: ' + left;
            if (left <= 3) {
                this.elements.enemiesLeft.style.color = '#f00';
                this.elements.enemiesLeft.style.animation = 'blink 0.5s infinite';
            } else {
                this.elements.enemiesLeft.style.color = '#f44';
                this.elements.enemiesLeft.style.animation = 'none';
            }
        }

        // === BOSS HUD ===
        if (this.elements.bossHud) {
            if (h.bossActive) {
                this.elements.bossHud.classList.add('active');
                
                if (this.elements.bossBarFill) {
                    this.elements.bossBarFill.style.width = (h.bossHP || 100) + '%';
                    
                    if (h.bossHP < 25) {
                        this.elements.bossBarFill.style.animation = 'pulse 0.2s infinite';
                    } else {
                        this.elements.bossBarFill.style.animation = 'none';
                    }
                }
                
                if (this.elements.bossPhase) {
                    this.elements.bossPhase.textContent = 'PHASE ' + (h.bossPhase || 1) + '/' + (h.bossTotalPhases || 2);
                }
            } else {
                this.elements.bossHud.classList.remove('active');
            }
        }

        // === LOW HP WARNING ===
        if (p && p.hp < 30 && p.hp > 0) {
            const warningEl = this.elements.warningOverlay;
            if (warningEl && !this.warningActive) {
                this.warningActive = true;
                warningEl.classList.add('active');
            }
        } else if (this.warningActive) {
            this.warningActive = false;
            const warningEl = this.elements.warningOverlay;
            if (warningEl) warningEl.classList.remove('active');
        }
    }

    showWarning(active) {
        const warningEl = this.elements.warningOverlay;
        if (!warningEl) return;
        if (active && !this.warningActive) {
            this.warningActive = true;
            warningEl.classList.add('active');
        } else if (!active && this.warningActive) {
            this.warningActive = false;
            warningEl.classList.remove('active');
        }
    }

    showBossName(name) {
        const display = this.elements.bossNameDisplay;
        const text = this.elements.bossNameText;
        if (display && text) {
            text.textContent = '⚠ ' + name + ' ⚠';
            display.classList.add('active');
            setTimeout(() => display.classList.remove('active'), 3000);
        }
    }

    showStageName(stageNum) {
        const el = this.elements.stageName;
        if (!el) return;

        const stageNames = {
            1: 'THÀNH PHỐ CHẠNG VẠNG',
            2: 'CĂN CỨ NGẦM',
            3: 'THÁC ĐỘC TỐ',
            4: 'XƯỞNG MÁU',
            5: 'TÂM ĐỊA NGỤC',
        };

        // Show stage number first
        el.textContent = 'STAGE ' + stageNum;
        el.style.animation = 'none';
        el.offsetHeight;
        el.style.animation = 'stage-fade 2s ease-out forwards';

        // Show stage name after
        setTimeout(() => {
            if (el) {
                el.textContent = stageNames[stageNum] || '';
                el.style.animation = 'none';
                el.offsetHeight;
                el.style.animation = 'stage-fade 2.5s ease-out forwards';
            }
        }, 2500);
    }

    showDamageEffect() {
        // Red flash overlay
        const flash = document.createElement('div');
        flash.style.cssText = `
            position: fixed; top: 0; left: 0; width: 100%; height: 100%;
            pointer-events: none; z-index: 60;
            background: radial-gradient(ellipse at center, transparent 50%, rgba(255,0,0,0.4) 100%);
            animation: damage-flash 0.3s ease-out;
        `;
        document.body.appendChild(flash);
        setTimeout(() => flash.remove(), 300);
    }

    showHealEffect() {
        const flash = document.createElement('div');
        flash.style.cssText = `
            position: fixed; top: 0; left: 0; width: 100%; height: 100%;
            pointer-events: none; z-index: 60;
            background: radial-gradient(ellipse at center, transparent 50%, rgba(0,255,136,0.3) 100%);
            animation: heal-flash 0.5s ease-out;
        `;
        document.body.appendChild(flash);
        setTimeout(() => flash.remove(), 500);
    }

    showInfectionWarning() {
        const el = this.elements.infectionFill;
        if (!el) return;
        el.classList.add('warning');
        setTimeout(() => el.classList.remove('warning'), 1000);
    }

    showGameOver(score, stage) {
        const overlay = this.elements.gameoverOverlay;
        if (!overlay) return;
        overlay.classList.add('active');
        if (this.elements.goScore) this.elements.goScore.textContent = 'SCORE: ' + (score || 0);
        if (this.elements.goStage) this.elements.goStage.textContent = 'STAGE: ' + (stage || 1);
    }

    showVictory(score) {
        const overlay = this.elements.victoryOverlay;
        if (!overlay) return;
        overlay.classList.add('active');
        if (this.elements.vicScore) this.elements.vicScore.textContent = 'FINAL SCORE: ' + (score || 0);
    }

    showPause() {
        const overlay = this.elements.pauseOverlay;
        if (overlay) overlay.classList.add('active');
    }

    hidePause() {
        const overlay = this.elements.pauseOverlay;
        if (overlay) overlay.classList.remove('active');
    }

    hideAllOverlays() {
        if (this.elements.gameoverOverlay) this.elements.gameoverOverlay.classList.remove('active');
        if (this.elements.victoryOverlay) this.elements.victoryOverlay.classList.remove('active');
        if (this.elements.pauseOverlay) this.elements.pauseOverlay.classList.remove('active');
        if (this.elements.bossNameDisplay) this.elements.bossNameDisplay.classList.remove('active');
        if (this.elements.bossHud) this.elements.bossHud.classList.remove('active');
    }

    updateStatus(text, color) {
        const el = this.elements.statusBar;
        if (el) {
            el.textContent = text;
            el.style.color = color || '#0f0';
        }
    }

    updateLoadingProgress(percent, message) {
        const loadingBar = document.getElementById('loading-bar-fill');
        const loadingText = document.getElementById('loading-text');

        if (loadingBar) {
            loadingBar.style.width = Math.round(percent) + '%';
        }
        if (loadingText) {
            loadingText.textContent = message || ('ĐANG TẢI... ' + Math.round(percent) + '%');
        }
    }
}

// ==================== INJECT CSS ANIMATIONS ====================
(function injectAnimations() {
    if (document.getElementById('hud-animations')) return;
    
    const style = document.createElement('style');
    style.id = 'hud-animations';
    style.textContent = `
        @keyframes damage-flash {
            0% { opacity: 1; }
            100% { opacity: 0; }
        }
        
        @keyframes heal-flash {
            0% { opacity: 0.8; }
            100% { opacity: 0; }
        }
        
        @keyframes pulse {
            0%, 100% { opacity: 1; }
            50% { opacity: 0.4; }
        }
        
        @keyframes blink {
            0%, 100% { opacity: 1; }
            50% { opacity: 0.2; }
        }
        
        .warning {
            animation: warning-blink 0.2s 5 !important;
        }
        
        @keyframes warning-blink {
            0%, 100% { 
                background: linear-gradient(90deg, #c0f, #606) !important;
                box-shadow: 0 0 8px #c0f;
            }
            50% { 
                background: #f00 !important;
                box-shadow: 0 0 15px #f00;
            }
        }
        
        #warning-overlay {
            transition: opacity 0.3s;
            opacity: 0;
        }
        #warning-overlay.active {
            opacity: 1;
        }
    `;
    document.head.appendChild(style);
})();

// Export
window.HUDManager = HUDManager;