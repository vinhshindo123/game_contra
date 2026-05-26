/**
 * CONTRA: HỒNG THỦY KÝ SINH - Render Engine
 */

class RenderEngine {
    constructor(canvas, ctx, gameState, spriteManager) {
        this.canvas = canvas;
        this.ctx = ctx;
        this.G = gameState;
        this.sprites = spriteManager;
        this.debugMode = false;
        this.screenShakeX = 0;
        this.screenShakeY = 0;
    }

    render() {
        const ctx = this.ctx;
        const G = this.G;

        // Clear
        ctx.clearRect(0, 0, VW, VH);
        ctx.fillStyle = '#000';
        ctx.fillRect(0, 0, VW, VH);

        // 1. Background
        this.renderBackground();

        // 2. World (with camera offset)
        ctx.save();
        const cam = G.camera;
        ctx.translate(
            -cam.x + (cam.shakeX || 0),
            -cam.y + (cam.shakeY || 0)
        );

        // Map elements (behind everything)
        this.renderMapElements();

        // Platforms
        this.renderPlatforms();

        // Items
        this.renderItems();

        // Enemies
        this.renderEnemies();

        // Boss projectiles
        this.renderBossProjectiles();

        // Bullets
        this.renderBullets();

        // Player
        this.renderPlayer();

        // Boss
        this.renderBoss();

        // Barrier effect (on top of player)
        this.renderBarrier();

        ctx.restore();

        // 3. Screen-space effects
        this.renderParticles();
        this.renderGlitchEffect();
        this.renderJumpscare();
        this.renderScreenFlash();
        this.renderVignette();
        this.renderCrosshair();

        // 4. Debug
        if (this.debugMode) {
            this.renderDebug();
        }
    }

    // ==================== BACKGROUND ====================
    renderBackground() {
        const ctx = this.ctx;
        const stage = this.G.stage;
        const bgKey = stage.backgroundKey || 'stage1';
        const bgImg = this.sprites.get(bgKey);

        if (bgImg && bgImg.complete && bgImg.naturalWidth > 0) {
            const scrollSpeed = 0.3;
            const offsetX = -(this.G.camera.x * scrollSpeed) % VW;

            ctx.drawImage(bgImg, offsetX, 0, VW, VH);
            if (offsetX < 0) {
                ctx.drawImage(bgImg, offsetX + VW, 0, VW, VH);
            } else if (offsetX > 0) {
                ctx.drawImage(bgImg, offsetX - VW, 0, VW, VH);
            }
        } else {
            const gradients = {
                stage1: ['#1a0000', '#0d0d0d', '#000'],
                stage2: ['#001a00', '#0a0a0a', '#000'],
                stage3: ['#1a001a', '#0d0a0d', '#000'],
                stage4: ['#1a1a00', '#0d0d0a', '#000'],
                stage5: ['#1a000a', '#0d0005', '#000'],
            };
            const colors = gradients[bgKey] || gradients.stage1;
            const sky = ctx.createLinearGradient(0, 0, 0, VH);
            sky.addColorStop(0, colors[0]);
            sky.addColorStop(0.5, colors[1]);
            sky.addColorStop(1, colors[2]);
            ctx.fillStyle = sky;
            ctx.fillRect(0, 0, VW, VH);
        }

        // Ground
        const stageCfg = STAGE_CONFIG[this.G.currentStageId] || STAGE_CONFIG[1];
        const groundColor = stageCfg.groundColor || '#121212';
        ctx.fillStyle = groundColor;
        ctx.fillRect(0, GROUND_Y, VW, VH - GROUND_Y);

        // Ground top line
        ctx.strokeStyle = '#330000';
        ctx.lineWidth = 2;
        ctx.beginPath();
        ctx.moveTo(0, GROUND_Y);
        ctx.lineTo(VW, GROUND_Y);
        ctx.stroke();
    }

    // ==================== MAP ELEMENTS ====================
    renderMapElements() {
        const ctx = this.ctx;
        const G = this.G;

        G.mapElements.forEach(el => {
            const img = this.sprites.get(el.sprite);
            if (!img || !img.complete) return;

            let sx = 0, sy = 0;
            if (el.frames > 1) {
                const fw = img.naturalWidth / el.frames;
                sx = el.animFrame * fw;
            }

            let drawY = el.y;
            // Floating rock animation
            if (el.type === 'rock') {
                drawY = el.y + Math.sin(G.gameTime * 2 + el.x) * 15;
            }
            // Flesh wall pulsing
            if (el.type === 'flesh_wall') {
                const scale = 1 + Math.sin(G.gameTime * 1.5) * 0.03;
                ctx.save();
                ctx.translate(el.x + 32, drawY + 32);
                ctx.scale(scale, scale);
                ctx.drawImage(img, sx, 0, img.naturalWidth / Math.max(1, el.frames), img.naturalHeight, -32, -32, 64, 64);
                ctx.restore();
                return;
            }

            ctx.drawImage(img, sx, 0, img.naturalWidth / Math.max(1, el.frames), img.naturalHeight, el.x, drawY,
                el.type === 'streetlamp' ? 30 : el.type === 'eye_tree' ? 60 : el.type === 'womb_gate' ? 80 : 50,
                el.type === 'streetlamp' ? 80 : el.type === 'eye_tree' ? 100 : el.type === 'womb_gate' ? 100 : 50);
        });
    }

    // ==================== PLATFORMS ====================
    renderPlatforms() {
        const ctx = this.ctx;
        const G = this.G;
        const stageId = G.currentStageId || 1;

        G.stage.platforms.forEach(plat => {
            const tileImg = this.sprites.get(`stage${stageId}_platform_ruins`);

            if (tileImg && tileImg.complete) {
                // Tile the platform
                for (let tx = plat.x; tx < plat.x + plat.w; tx += 32) {
                    ctx.drawImage(tileImg, tx, plat.y, 32, plat.h || 12);
                }
            } else {
                // Fallback
                ctx.fillStyle = '#444';
                ctx.fillRect(plat.x, plat.y, plat.w, plat.h || 10);
                ctx.strokeStyle = '#666';
                ctx.lineWidth = 1;
                ctx.strokeRect(plat.x, plat.y, plat.w, plat.h || 10);
            }
        });
    }

    // ==================== ITEMS ====================
    renderItems() {
        const ctx = this.ctx;

        this.G.items.forEach(item => {
            if (item.collected) return;

            const bobY = Math.sin(item.bobTimer) * item.bobAmp;
            const ix = item.x - item.w / 2;
            const iy = item.y - item.h / 2 + bobY;

            // Glow effect for rare items
            if (['C', 'X', 'R'].includes(item.symbol)) {
                const alpha = 0.15 + item.glowPulse * 0.15;
                const color = item.symbol === 'C' ? `rgba(0,255,136,${alpha})` :
                    item.symbol === 'X' ? `rgba(255,215,0,${alpha})` : `rgba(255,150,0,${alpha})`;

                const glow = ctx.createRadialGradient(item.x, item.y + bobY, 0, item.x, item.y + bobY, 25);
                glow.addColorStop(0, color);
                glow.addColorStop(1, 'rgba(0,0,0,0)');
                ctx.fillStyle = glow;
                ctx.fillRect(item.x - 25, item.y + bobY - 25, 50, 50);
            }

            const img = this.sprites.get(item.spriteKey);
            if (img && img.complete && img.naturalWidth > 0) {
                ctx.drawImage(img, ix, iy, item.w, item.h);
            } else {
                ctx.fillStyle = ITEM_COLORS[item.symbol] || '#fff';
                ctx.fillRect(ix, iy, item.w, item.h);
                ctx.strokeStyle = '#fff';
                ctx.lineWidth = 1;
                ctx.strokeRect(ix, iy, item.w, item.h);
                ctx.fillStyle = '#000';
                ctx.font = 'bold 10px monospace';
                ctx.textAlign = 'center';
                ctx.fillText(item.symbol, item.x, item.y + bobY + 4);
                ctx.textAlign = 'left';
            }

            // Expiration warning
            if (item.life < 5) {
                const blink = Math.sin(this.G.gameTime * 10) > 0;
                if (blink) {
                    ctx.fillStyle = '#000';
                    ctx.fillRect(ix, iy - 6, item.w, 3);
                    ctx.fillStyle = item.life < 2 ? '#f00' : '#ff0';
                    ctx.fillRect(ix, iy - 6, item.w * (item.life / 15), 3);
                }
            }
        });
    }

    // ==================== ENEMIES ====================
    renderEnemies() {
        const ctx = this.ctx;

        this.G.enemies.forEach(e => {
            const img = this.sprites.get(e.spriteKey);

            if (img && img.complete && img.naturalWidth > 0) {
                const cfg = e.animState.config;
                const fw = img.naturalWidth / (cfg.frames || 1);
                const fh = img.naturalHeight / (cfg.rows || 1);
                const sx = e.animState.currentFrame * fw;
                const sy = e.isAttacking && cfg.rows > 1 ? fh : 0;

                ctx.save();

                if (!e.facingRight) {
                    ctx.translate(e.x + e.w, e.y);
                    ctx.scale(-1, 1);
                    ctx.drawImage(img, sx, sy, fw, fh, 0, 0, e.w, e.h);
                } else {
                    ctx.drawImage(img, sx, sy, fw, fh, e.x, e.y, e.w, e.h);
                }

                ctx.restore();

                // Death fade
                if (!e.alive && e.deathTimer > 0) {
                    const alpha = 1 - (e.deathTimer / e.deathDuration);
                    ctx.fillStyle = `rgba(0,0,0,${alpha * 0.5})`;
                    ctx.fillRect(e.x, e.y, e.w, e.h);
                }
            } else {
                const colors = { soldier: '#c44', zombie: '#464', spider: '#666', whisperer: '#648', parasite: '#8f4' };
                ctx.fillStyle = e.alive ? (colors[e.type] || '#844') : '#444';
                ctx.fillRect(e.x, e.y, e.w, e.h);
                if (e.alive) {
                    ctx.fillStyle = '#ff0';
                    ctx.fillRect(e.x + e.w - 6, e.y + 4, 4, 3);
                }
            }

            // HP bar
            if (e.alive && e.hp < e.maxHp) {
                const barY = e.y - 6;
                ctx.fillStyle = '#000';
                ctx.fillRect(e.x, barY, e.w, 3);
                const hpRatio = e.hp / e.maxHp;
                ctx.fillStyle = hpRatio > 0.5 ? '#0f0' : hpRatio > 0.25 ? '#ff0' : '#f00';
                ctx.fillRect(e.x, barY, e.w * hpRatio, 3);
            }

            // Hurt flash
            if (e.hurtTimer > 0) {
                ctx.fillStyle = `rgba(255,255,255,${e.hurtTimer * 3})`;
                ctx.fillRect(e.x, e.y, e.w, e.h);
            }
        });
    }

    // ==================== BOSS PROJECTILES ====================
    renderBossProjectiles() {
        const ctx = this.ctx;
        const G = this.G;

        G.bossProjectiles.forEach(bp => {
            const img = this.sprites.get(bp.spriteKey);
            if (img && img.complete && img.naturalWidth > 0) {
                if (bp.pulsing) {
                    const pulse = Math.sin(G.gameTime * 8) * 0.3 + 0.7;
                    ctx.globalAlpha = pulse;
                }
                if (bp.spreadsDown) {
                    ctx.globalAlpha = 0.7;
                }
                ctx.drawImage(img, bp.x, bp.y, bp.w, bp.h);
                ctx.globalAlpha = 1;
            } else {
                // Fallback shapes
                if (bp.isSweep) {
                    ctx.fillStyle = 'rgba(160, 0, 200, 0.6)';
                    ctx.fillRect(bp.x, bp.y, bp.w, bp.h);
                } else if (bp.isCrush) {
                    ctx.fillStyle = 'rgba(255, 50, 0, 0.7)';
                    ctx.fillRect(bp.x, bp.y, bp.w, bp.h);
                } else if (bp.isStatic) {
                    ctx.fillStyle = 'rgba(100, 255, 0, 0.5)';
                    ctx.fillRect(bp.x, bp.y, bp.w, bp.h);
                } else {
                    ctx.fillStyle = '#f44';
                    ctx.beginPath();
                    ctx.arc(bp.x + bp.w / 2, bp.y + bp.h / 2, bp.w / 2, 0, Math.PI * 2);
                    ctx.fill();
                }
            }

            // Warning indicator for crush zone
            if (bp.isCrush && bp.vy > 0) {
                const shadowAlpha = 0.3 + Math.sin(G.gameTime * 15) * 0.2;
                ctx.fillStyle = `rgba(255,0,0,${shadowAlpha})`;
                ctx.fillRect(bp.x, GROUND_Y - 5, bp.w, 10);
            }
        });
    }

    // ==================== BULLETS ====================
    renderBullets() {
        const ctx = this.ctx;
        const bulletSprites = {
            'M': 'bullet_mg',
            'S': 'bullet_spread',
            'L': 'bullet_laser',
            'F': 'bullet_flame',
            'X': 'bullet_bomb',
        };

        this.G.bullets.forEach(b => {
            // Trail
            b.trail.forEach(t => {
                ctx.fillStyle = b.color;
                ctx.globalAlpha = t.life / 0.15 * 0.3;
                ctx.fillRect(t.x - b.w / 2, t.y - b.h / 2, b.w, b.h);
            });
            ctx.globalAlpha = 1;

            if (b.exploded) {
                const progress = 1 - (b.explosionTimer / 0.8);
                const radius = b.w / 2 * (0.5 + progress * 0.5);
                const grad = ctx.createRadialGradient(b.x, b.y, 0, b.x, b.y, radius);
                grad.addColorStop(0, 'rgba(255,255,200,0.9)');
                grad.addColorStop(0.2, 'rgba(255,150,0,0.7)');
                grad.addColorStop(0.5, 'rgba(255,50,0,0.3)');
                grad.addColorStop(1, 'rgba(0,0,0,0)');
                ctx.fillStyle = grad;
                ctx.fillRect(b.x - radius, b.y - radius, radius * 2, radius * 2);
                return;
            }

            // Laser weapon = draw beam
            if (b.weapon === 'L') {
                ctx.strokeStyle = b.color;
                ctx.lineWidth = b.h;
                ctx.globalAlpha = 0.8;
                ctx.beginPath();
                ctx.moveTo(b.x, b.y);
                ctx.lineTo(b.x + b.w, b.y);
                ctx.stroke();
                ctx.globalAlpha = 1;
                return;
            }

            // Flame weapon = fireball
            if (b.weapon === 'F') {
                const grad = ctx.createRadialGradient(b.x, b.y, 0, b.x, b.y, b.w / 2);
                grad.addColorStop(0, '#fff');
                grad.addColorStop(0.3, '#ff0');
                grad.addColorStop(0.7, '#f60');
                grad.addColorStop(1, 'rgba(255,0,0,0)');
                ctx.fillStyle = grad;
                ctx.fillRect(b.x - b.w, b.y - b.w, b.w * 2, b.w * 2);
                return;
            }

            // Use bullet image
            const spriteKey = bulletSprites[b.weapon] || 'bullet_mg';
            const img = this.sprites.get(spriteKey);
            if (img && img.complete && img.naturalWidth > 0) {
                ctx.drawImage(img, b.x - b.w / 2, b.y - b.h / 2, b.w, b.h);
            } else {
                // Fallback to old rendering
                ctx.fillStyle = b.color;
                ctx.globalAlpha = 0.3;
                ctx.fillRect(b.x - b.w / 2 - 2, b.y - b.h / 2 - 2, b.w + 4, b.h + 4);
                ctx.globalAlpha = 1;
                ctx.fillStyle = '#fff';
                ctx.fillRect(b.x - b.w / 2 + 1, b.y - b.h / 2 + 1, b.w - 2, b.h - 2);
                ctx.fillStyle = b.color;
                ctx.fillRect(b.x - b.w / 2, b.y - b.h / 2, b.w, b.h);
            }
        });
        ctx.globalAlpha = 1;
    }

    // ==================== PLAYER ====================
    renderPlayer() {
        const ctx = this.ctx;
        const p = this.G.player;
        if (!p) return;

        const img = this.sprites.get(this.G.player?.animState?.spriteKey);

        // Invincible flash
        if (p.invincibleTimer > 0 && Math.floor(p.invincibleTimer * 10) % 2 === 0) {
            ctx.globalAlpha = 0.5;
        }

        if (img && img.complete && img.naturalWidth > 0) {
            const fw = p.animState.getFrameWidth(img);
            const fh = p.animState.getFrameHeight(img);
            const sx = p.animState.getSourceX(img);
            const sy = p.animState.getSourceY(img);

            ctx.save();
            if (p.facing === -1) {
                ctx.translate(p.x + p.w, p.y);
                ctx.scale(-1, 1);
                ctx.drawImage(img, sx, sy, fw, fh, 0, 0, p.w, p.h);
            } else {
                const px = p.x - this.G.camera.x;
                const py = p.y - this.G.camera.y;

                ctx.drawImage(img, sx, sy, fw, fh, px, py, p.w, p.h);
            }
            ctx.restore();
        } else {
            this.renderPlayerFallback();
        }

        ctx.globalAlpha = 1;

        // Player HP bar (in-world)
        const hpPercent = p.hp / p.maxHp;
        const barY = p.y - 8;
        ctx.fillStyle = '#000';
        ctx.fillRect(p.x, barY, p.w, 3);
        const hpColor = hpPercent > 0.5 ? '#0f0' : hpPercent > 0.25 ? '#ff0' : '#f00';
        ctx.fillStyle = hpColor;
        ctx.fillRect(p.x + 1, barY + 1, (p.w - 2) * hpPercent, 1);
    }

    renderPlayerFallback() {
        const ctx = this.ctx;
        const p = this.G.player;

        ctx.fillStyle = p.isInfected ? '#442288' : '#2255aa';
        ctx.fillRect(p.x + 4, p.y + 10, 24, 14);
        ctx.fillStyle = p.isInfected ? '#996644' : '#ddaa77';
        ctx.fillRect(p.x + 8, p.y, 16, 12);
        ctx.fillStyle = '#363';
        ctx.fillRect(p.x + 6, p.y - 2, 20, 5);
        ctx.fillStyle = p.isInfected ? '#f0f' : '#0cf';
        ctx.fillRect(p.x + 10, p.y + 2, 12, 3);
        ctx.fillStyle = '#555';
        const gunX = p.facing === -1 ? p.x - 4 : p.x + 24;
        ctx.fillRect(gunX, p.y + 14, 14, 3);
        ctx.fillStyle = '#336';
        ctx.fillRect(p.x + 6, p.y + 24, 8, 10);
        ctx.fillRect(p.x + 18, p.y + 24, 8, 10);

        if (p.isInfected) {
            ctx.strokeStyle = 'rgba(200,0,255,0.6)';
            ctx.lineWidth = 1;
            ctx.setLineDash([3, 3]);
            ctx.strokeRect(p.x - 1, p.y - 1, p.w + 2, p.h + 2);
            ctx.setLineDash([]);
        }
    }

    // ==================== BARRIER EFFECT ====================
    renderBarrier() {
        const p = this.G.player;
        if (p.barrierTimer <= 0) return;

        const ctx = this.ctx;
        const img = this.sprites.get('effect_barrier_shield');

        if (img && img.complete && img.naturalWidth > 0) {
            const pulse = Math.sin(this.G.gameTime * 5) * 0.2 + 0.6;
            ctx.globalAlpha = pulse;
            const cx = p.x + p.w / 2;
            const cy = p.y + p.h / 2;
            const radius = 35;
            ctx.drawImage(img, cx - radius, cy - radius, radius * 2, radius * 2);
            ctx.globalAlpha = 1;
        } else {
            // Fallback hexagon barrier
            const cx = p.x + p.w / 2;
            const cy = p.y + p.h / 2;
            const pulse = Math.sin(this.G.gameTime * 5) * 3 + 32;
            ctx.strokeStyle = `rgba(100,150,255,${0.4 + Math.sin(this.G.gameTime * 3) * 0.2})`;
            ctx.lineWidth = 2;
            ctx.beginPath();
            for (let i = 0; i < 6; i++) {
                const angle = (Math.PI / 3) * i;
                const x = cx + Math.cos(angle) * pulse;
                const y = cy + Math.sin(angle) * pulse;
                if (i === 0) ctx.moveTo(x, y);
                else ctx.lineTo(x, y);
            }
            ctx.closePath();
            ctx.stroke();
        }
    }

    // ==================== BOSS ====================
    renderBoss() {
        const ctx = this.ctx;
        const boss = this.G.boss;
        if (!boss || !boss.alive) return;

        const img = this.sprites.get(boss.spriteKey);

        if (img && img.complete && img.naturalWidth > 0) {
            const cfg = boss.animState.config;
            const fw = img.naturalWidth / (cfg.frames || 3);
            const sx = boss.animState.currentFrame * fw;
            ctx.drawImage(img, sx, 0, fw, img.naturalHeight, boss.x, boss.y, boss.w, boss.h);
        } else {
            ctx.fillStyle = '#800';
            ctx.fillRect(boss.x, boss.y, boss.w, boss.h);
            ctx.fillStyle = '#fff';
            ctx.font = '10px monospace';
            ctx.textAlign = 'center';
            ctx.fillText(boss.name || 'BOSS', boss.x + boss.w / 2, boss.y + boss.h / 2);
            ctx.textAlign = 'left';
        }

        // Weak point
        if (boss.weakPointActive) {
            const pulse = (Math.sin(this.G.gameTime * 8) + 1) / 2;
            ctx.strokeStyle = `rgba(255,40,40,${0.4 + pulse * 0.4})`;
            ctx.lineWidth = 3;
            ctx.setLineDash([4, 2]);
            ctx.strokeRect(boss.weakPointX, boss.weakPointY, boss.weakPointW, boss.weakPointH);

            // Arrow pointing to weak point
            const arrowY = boss.weakPointY - 12 + Math.sin(this.G.gameTime * 4) * 3;
            ctx.fillStyle = '#f00';
            ctx.font = '8px monospace';
            ctx.textAlign = 'center';
            ctx.fillText('▼', boss.weakPointX + boss.weakPointW / 2, arrowY);
            ctx.textAlign = 'left';
            ctx.setLineDash([]);
        }

        // Boss HP bar (in-world, above boss)
        const hpPercent = boss.hp / boss.maxHp;
        const barW = boss.w;
        const barX = boss.x;
        const barY = boss.y - 12;
        ctx.fillStyle = '#000';
        ctx.fillRect(barX, barY, barW, 5);
        ctx.fillStyle = hpPercent > 0.5 ? '#f00' : '#800';
        ctx.fillRect(barX + 1, barY + 1, (barW - 2) * hpPercent, 3);
    }

    // ==================== PARTICLES ====================
    renderParticles() {
        this.G.particleSystem.render(this.ctx, this.G.camera);
    }

    // ==================== GLITCH EFFECT ====================
    renderGlitchEffect() {
        const glitch = this.G.effects.glitch;
        if (!glitch.active) return;

        const ctx = this.ctx;
        const intensity = glitch.intensity;

        // Scanlines
        for (let y = 0; y < VH; y += 3) {
            if (Math.random() < intensity * 0.4) {
                ctx.fillStyle = `rgba(${Math.random() > 0.5 ? '255,0,0' : '0,255,255'},0.3)`;
                ctx.fillRect(0, y, VW, 1);
            }
        }

        // Horizontal slice shift
        if (Math.random() < intensity * 0.5) {
            const shiftY = Math.random() * VH;
            const shiftX = (Math.random() - 0.5) * 25 * intensity;
            const shiftH = Math.random() * 8 + 2;

            ctx.save();
            ctx.beginPath();
            ctx.rect(0, shiftY, VW, shiftH);
            ctx.clip();
            ctx.drawImage(this.canvas, shiftX, 0);
            ctx.restore();
        }

        // Color channel separation
        if (intensity > 0.5) {
            ctx.globalCompositeOperation = 'lighter';
            ctx.fillStyle = `rgba(255,0,0,${intensity * 0.2})`;
            ctx.fillRect(-2, 0, VW, VH);
            ctx.fillStyle = `rgba(0,255,255,${intensity * 0.2})`;
            ctx.fillRect(2, 0, VW, VH);
            ctx.globalCompositeOperation = 'source-over';
        }
    }

    // ==================== JUMPSCARE ====================
    renderJumpscare() {
        const js = this.G.effects.jumpscare;
        if (!js.active) return;

        const ctx = this.ctx;
        const progress = 1 - (js.timer / 0.5);
        const alpha = Math.sin(progress * Math.PI) * 0.9;

        ctx.fillStyle = `rgba(180,0,0,${alpha})`;
        ctx.fillRect(0, 0, VW, VH);

        // Random face overlay
        const faceImg = this.sprites.get('effect_parasite_bug_overlay');
        if (faceImg && faceImg.complete && Math.random() > 0.5) {
            ctx.globalAlpha = alpha * 0.7;
            const faceSize = 150 + Math.random() * 50;
            ctx.drawImage(faceImg, VW / 2 - faceSize / 2, VH / 2 - faceSize / 2, faceSize, faceSize);
            ctx.globalAlpha = 1;
        }
    }

    // ==================== SCREEN FLASH ====================
    renderScreenFlash() {
        const flash = this.G.effects.flash;
        if (!flash.active) return;

        const ctx = this.ctx;
        ctx.fillStyle = flash.color;
        ctx.globalAlpha = flash.alpha;
        ctx.fillRect(0, 0, VW, VH);
        ctx.globalAlpha = 1;
    }

    // ==================== VIGNETTE ====================
    renderVignette() {
        const ctx = this.ctx;

        // Standard vignette
        const vg = ctx.createRadialGradient(VW / 2, VH / 2, VW * 0.3, VW / 2, VH / 2, VW * 0.7);
        vg.addColorStop(0, 'rgba(0,0,0,0)');
        vg.addColorStop(1, 'rgba(0,0,0,0.45)');
        ctx.fillStyle = vg;
        ctx.fillRect(0, 0, VW, VH);

        // Infection vignette (purple edges)
        if (this.G.player.isInfected) {
            const infAlpha = (this.G.hud.infectionPercentage || 0) / 100 * 0.4;
            const infVg = ctx.createRadialGradient(VW / 2, VH / 2, VW * 0.35, VW / 2, VH / 2, VW * 0.75);
            infVg.addColorStop(0, 'rgba(0,0,0,0)');
            infVg.addColorStop(1, `rgba(100,0,100,${infAlpha})`);
            ctx.fillStyle = infVg;
            ctx.fillRect(0, 0, VW, VH);
        }

        // Low HP warning (red edges)
        if (this.G.player.hp < 30) {
            const hpWarnAlpha = (1 - this.G.player.hp / 30) * 0.3;
            const warnVg = ctx.createRadialGradient(VW / 2, VH / 2, VW * 0.4, VW / 2, VH / 2, VW * 0.7);
            warnVg.addColorStop(0, 'rgba(0,0,0,0)');
            warnVg.addColorStop(1, `rgba(255,0,0,${hpWarnAlpha})`);
            ctx.fillStyle = warnVg;
            ctx.fillRect(0, 0, VW, VH);
        }
    }

    // ==================== CROSSHAIR ====================
    renderCrosshair() {
        const ctx = this.ctx;
        const mx = window.G ? window.G.mouseX : VW / 2;
        const my = window.G ? window.G.mouseY : VH / 2;

        ctx.strokeStyle = '#f00';
        ctx.lineWidth = 1;
        ctx.beginPath();
        ctx.arc(mx, my, 6, 0, Math.PI * 2);
        ctx.stroke();
        ctx.beginPath();
        ctx.moveTo(mx - 10, my);
        ctx.lineTo(mx + 10, my);
        ctx.moveTo(mx, my - 10);
        ctx.lineTo(mx, my + 10);
        ctx.stroke();

        // Infection makes crosshair shake
        if (this.G.player.isInfected) {
            const shake = (this.G.hud.infectionPercentage || 0) / 100 * 5;
            ctx.strokeStyle = `rgba(200,0,200,0.6)`;
            ctx.beginPath();
            ctx.arc(mx + Math.sin(this.G.gameTime * 10) * shake, my + Math.cos(this.G.gameTime * 10) * shake, 8, 0, Math.PI * 2);
            ctx.stroke();
        }
    }

    // ==================== DEBUG ====================
    renderDebug() {
        const ctx = this.ctx;
        const G = this.G;

        ctx.fillStyle = 'rgba(0,0,0,0.7)';
        ctx.fillRect(0, VH - 80, 200, 80);

        ctx.fillStyle = '#0f0';
        ctx.font = '7px monospace';

        const lines = [
            `FPS: ${G.fps || 0}`,
            `Pos: (${Math.round(G.player.x)},${Math.round(G.player.y)})`,
            `Anim: ${G.player.anim}:${G.player.animState.currentFrame}`,
            `HP: ${G.player.hp}/${G.player.maxHp} | Inf: ${Math.round(G.hud.infectionPercentage)}%`,
            `Enemies: ${G.enemies.length} | Killed: ${G.enemiesKilled}/${G.enemiesPerStage}`,
            `Bullets: ${G.bullets.length} | Proj: ${G.bossProjectiles.length}`,
            `Items: ${G.items.length} | Particles: ${G.particleSystem.count}`,
            `Boss: ${G.boss && G.boss.alive ? G.boss.name + ' ' + Math.round(G.boss.hp) : 'NONE'}`,
            `BossSpawned: ${G.bossSpawned} | Phase: ${G.boss ? G.boss.phase : '-'}`,
            `Camera: ${Math.round(G.camera.x)} | Stage: ${G.currentStageId}`,
        ];

        let y = VH - 75;
        lines.forEach(line => {
            ctx.fillText(line, 5, y);
            y += 8;
        });

        // Hitboxes
        ctx.strokeStyle = 'rgba(0,255,0,0.3)';
        ctx.lineWidth = 1;
        ctx.setLineDash([2, 2]);

        // Player
        const px = G.player.x - G.camera.x;
        const py = G.player.y - G.camera.y;
        ctx.strokeRect(px, py, G.player.w, G.player.h);

        // Enemies
        ctx.strokeStyle = 'rgba(255,0,0,0.3)';
        G.enemies.forEach(e => {
            if (e.alive) {
                ctx.strokeRect(e.x - G.camera.x, e.y - G.camera.y, e.w, e.h);
            }
        });

        // Platforms
        ctx.strokeStyle = 'rgba(255,255,0,0.3)';
        G.stage.platforms.forEach(plat => {
            ctx.strokeRect(plat.x - G.camera.x, plat.y - G.camera.y, plat.w, plat.h || 10);
        });

        ctx.setLineDash([]);
    }
}

// Export
window.RenderEngine = RenderEngine;