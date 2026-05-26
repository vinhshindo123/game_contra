/**
 * CONTRA: HỒNG THỦY KÝ SINH - Render System
 */

let renderLogCount = 0;
let lastRenderLogTime = 0;
let lastRenderTime = 0;

function renderGame(ctx, player, enemies, boss, items, projectileEffects, bossAttacks, particles, effects, groundEffects, overlays,
    imgs, animConfig, GROUND_Y, infectionLevel, shieldActive, shieldFrame, powerUpActive, powerUpFrame, transitionState, transitionFrame,
    WEAPONS, CANVAS_WIDTH, CANVAS_HEIGHT, camera, mapElements, stageWidth) {

    const now = Date.now();
    const dt = Math.min((now - lastRenderTime) / 1000, 0.05);
    lastRenderTime = now;

    renderLogCount++;
    if (now - lastRenderLogTime > 1000 || renderLogCount <= 5) {
        // console.log(`🎨 [RENDER #${renderLogCount}] ===== BẮT ĐẦU RENDER ====`);
        lastRenderLogTime = now;
    }

    if (!ctx) {
        console.error('❌ [RENDER] Canvas context is null!');
        return;
    }

    ctx.clearRect(0, 0, CANVAS_WIDTH, CANVAS_HEIGHT);

    // ========== BACKGROUND ẢNH ==========
    const stageId = getStageFromURL();
    const bgKey = `stage${stageId}`;
    const bgImg = imgs[bgKey];

    // Vẽ background tile (lặp lại nếu cần)
    if (bgImg && bgImg.complete && bgImg.naturalWidth > 0) {
        const bgWidth = bgImg.naturalWidth;
        const offsetX = camera.x * 0.2; // Parallax chậm hơn

        for (let x = -bgWidth; x < stageWidth + bgWidth; x += bgWidth) {
            ctx.drawImage(bgImg, x - offsetX, 0, bgWidth, CANVAS_HEIGHT);
        }
    } else {
        const sky = ctx.createLinearGradient(0, 0, 0, CANVAS_HEIGHT);
        sky.addColorStop(0, '#1a0000');
        sky.addColorStop(0.5, '#0d0d0d');
        sky.addColorStop(1, '#000');
        ctx.fillStyle = sky;
        ctx.fillRect(0, 0, CANVAS_WIDTH, CANVAS_HEIGHT);
    }

    // ========== VẼ MAP ELEMENTS ==========
    ctx.save();
    ctx.translate(-camera.x, 0);

    for (const el of mapElements) {
        const img = imgs[el.sprite];
        if (img && img.complete && img.naturalWidth > 0) {
            if (el.frames > 1) {
                const fw = img.naturalWidth / el.frames;
                const sx = el.animFrame * fw;
                ctx.drawImage(img, sx, 0, fw, img.naturalHeight, el.x, el.y, el.width || 50, el.height || 50);
            } else {
                ctx.drawImage(img, el.x, el.y, el.width || 50, el.height || 50);
            }
        } else {
            // Fallback
            ctx.fillStyle = el.hazard ? '#800' : (el.solid ? '#444' : '#666');
            ctx.fillRect(el.x, el.y, el.width || 50, el.height || 50);
            if (el.hazard) {
                ctx.fillStyle = '#f00';
                ctx.font = '10px monospace';
                ctx.fillText('⚠', el.x + 10, el.y + 20);
            }
        }
    }

    // ========== LANE BACKGROUND (1 lane duy nhất) ==========
    const laneId = getStageFromURL();
    const laneImg = imgs[`stage${laneId}_lane`];

    // CẤU HÌNH RIÊNG CHO TỪNG MÀN
    let laneY, laneScale;

    switch (laneId) {
        case 1: // MÀN 1: THÀNH PHỐ
            laneY = GROUND_Y - laneImg.naturalHeight - 10;  // +20 là cao hơn mặt đất 20px
            laneScale = 2.1;
            break;
        case 2: // MÀN 2: CĂN CỨ NGẦM
            laneY = GROUND_Y - laneImg.naturalHeight - 65;  // +35 (cao hơn)
            laneScale = 2.55;  // Scale nhỏ hơn
            break;
        case 3: // MÀN 3: ĐẦM LẦY
            laneY = GROUND_Y - laneImg.naturalHeight - 5;
            laneScale = 1.9;  // Scale lớn hơn
            break;
        case 4: // MÀN 4: NHÀ MÁY
            laneY = GROUND_Y - laneImg.naturalHeight;  // +25
            laneScale = 2;
            break;
        case 5: // MÀN 5: TỔ ONG
            laneY = GROUND_Y - laneImg.naturalHeight - 40;  // +40 (cao nhất)
            laneScale = 2.2;
            break;
        default:
            laneY = GROUND_Y - laneImg.naturalHeight + 20;
            laneScale = 2.5;
    }

    if (laneImg && laneImg.complete && laneImg.naturalWidth > 0) {
        const scaledWidth = laneImg.naturalWidth * laneScale;
        const scaledHeight = laneImg.naturalHeight * laneScale;
        for (let x = 0; x < stageWidth; x += scaledWidth) {
            ctx.drawImage(laneImg, x, laneY, scaledWidth, scaledHeight);
        }
    } else {
        // Fallback: vẽ đường màu xám
        ctx.fillStyle = '#3a3a3a';
        ctx.fillRect(0, GROUND_Y - 60, stageWidth, 60);
        ctx.fillStyle = '#555';
        ctx.fillRect(0, GROUND_Y - 10, stageWidth, 10);
    }

    // ========== ITEMS ==========
    for (const item of items) {
        if (item.collected) continue;
        const bobY = Math.sin(item.bobTimer) * item.bobAmp;
        const ix = item.x - item.w / 2, iy = item.y - item.h / 2 + bobY;
        const img = imgs['item_' + item.symbol.toLowerCase()];
        if (img && img.complete && img.naturalWidth > 0) {
            ctx.drawImage(img, ix, iy, item.w, item.h);
        } else {
            ctx.fillStyle = ITEM_COLORS[item.symbol] || '#fff';
            ctx.fillRect(ix, iy, item.w, item.h);
            ctx.fillStyle = '#000';
            ctx.font = 'bold 20px monospace';
            ctx.textAlign = 'center';
            ctx.fillText(item.symbol, item.x, item.y + bobY + 4);
            ctx.textAlign = 'left';
        }
    }

    // ========== ENEMIES ==========
    for (const e of enemies) {
        const img = imgs[e.sprite];
        if (img && img.complete && img.naturalWidth > 0) {
            const fw = img.naturalWidth / e.totalFrames;
            const fh = img.naturalHeight / e.totalRows;
            const sx = e.animFrame * fw;
            const sy = e.animRow * fh;

            if (!e.facingRight) {
                ctx.save();
                ctx.translate(e.x + e.w, e.y);
                ctx.scale(-1, 1);
                ctx.drawImage(img, sx, sy, fw, fh, 0, 0, e.w, e.h);
                ctx.restore();
            } else {
                ctx.drawImage(img, sx, sy, fw, fh, e.x, e.y, e.w, e.h);
            }
        } else {
            ctx.fillStyle = e.alive ? '#c44' : '#444';
            ctx.fillRect(e.x, e.y, e.w, e.h);
        }

        if (e.alive && e.hp < e.maxHp) {
            ctx.fillStyle = '#000';
            ctx.fillRect(e.x, e.y - 12, e.w, 6);
            ctx.fillStyle = '#f00';
            ctx.fillRect(e.x, e.y - 12, e.w * (e.hp / e.maxHp), 6);
        }

        if (e.hurtTimer > 0) {
            ctx.fillStyle = 'rgba(255,255,255,0.5)';
            ctx.fillRect(e.x, e.y, e.w, e.h);
        }
    }

    // ========== BOSS ==========
    if (boss && (boss.alive || boss.deathTimer > 0)) {
        const bImg = imgs[boss.sprite];
        if (bImg && bImg.complete && bImg.naturalWidth > 0) {
            const fw = bImg.naturalWidth / boss.totalFrames;
            const fh = bImg.naturalHeight;
            const sx = boss.animFrame * fw;
            ctx.drawImage(bImg, sx, 0, fw, fh, boss.x, boss.y, boss.w, boss.h);
            if (boss.hurtFlash > 0) {
                ctx.fillStyle = 'rgba(255,255,255,0.5)';
                ctx.fillRect(boss.x, boss.y, boss.w, boss.h);
                boss.hurtFlash -= 0.02;
            }
        }
        if (boss.weakPointActive) {
            const pulse = (Math.sin(Date.now() / 150) + 1) / 2;
            ctx.strokeStyle = 'rgba(255,0,0,' + (0.3 + pulse * 0.5) + ')';
            ctx.lineWidth = 4;
            ctx.strokeRect(boss.weakPointX, boss.weakPointY, boss.weakPointW, boss.weakPointH);
        }
    }

    // ========== BOSS ATTACKS ==========
    for (const a of bossAttacks) {
        const img = imgs[a.sprite];
        if (img && img.complete) {
            if (a.isLaser) {
                // Vẽ laser
                const fw = img.naturalWidth;
                const fh = img.naturalHeight / (a.totalFrames || 1);
                const sy = (a.frame || 0) * fh;
                const angle = Math.atan2(a.endY - a.y, a.endX - a.x);
                const length = Math.hypot(a.endX - a.x, a.endY - a.y);
                ctx.save();
                ctx.translate(a.x, a.y);
                ctx.rotate(angle);
                ctx.drawImage(img, 0, sy, fw, fh, 0, -a.size / 2, length, a.size);
                ctx.restore();
            } else {
                // Vẽ đạn thường
                const totalFrames = a.totalFrames || 1;
                const fw = img.naturalWidth / totalFrames;
                const fh = img.naturalHeight;
                const sx = (a.frame || 0) * fw;
                const drawSize = (a.size || 15) * 2;
                ctx.drawImage(img, sx, 0, fw, fh, a.x - drawSize / 2, a.y - drawSize / 2, drawSize, drawSize);
            }
        } else {
            // Fallback nếu không có ảnh
            ctx.fillStyle = a.color || '#ff0000';
            ctx.beginPath();
            ctx.arc(a.x, a.y, a.size || 10, 0, Math.PI * 2);
            ctx.fill();
        }
    }

    // ========== ENEMY ATTACKS (Sóng bán nguyệt của whisperer) ==========
    for (const a of enemyAttacks) {
        if (a.type === 'semicircle_wave') {
            const alpha = Math.max(0, 0.6 - (a.currentRadius / a.maxRadius) * 0.4);

            ctx.save();
            ctx.translate(a.x, a.y);

            // Vẽ bán nguyệt theo hướng
            let startAngle, endAngle, anticlockwise;

            if (a.direction === 1) {
                // Hướng phải: vẽ từ -90° đến 90°
                startAngle = -Math.PI / 2;
                endAngle = Math.PI / 2;
                anticlockwise = false;
            } else {
                // Hướng trái: vẽ từ 90° đến 270° (-90°)
                startAngle = Math.PI / 2;
                endAngle = -Math.PI / 2;
                anticlockwise = true;
            }

            // Viền đỏ với glow
            ctx.beginPath();
            ctx.arc(0, 0, a.currentRadius, startAngle, endAngle, anticlockwise);
            ctx.strokeStyle = `rgba(255, 0, 0, ${alpha})`;
            ctx.lineWidth = 5;
            ctx.stroke();

            // Fill bán trong suốt
            ctx.beginPath();
            ctx.arc(0, 0, a.currentRadius, startAngle, endAngle, anticlockwise);
            ctx.lineTo(0, 0);
            ctx.fillStyle = `rgba(255, 0, 0, ${alpha * 0.3})`;
            ctx.fill();

            // Tia sáng bên trong (tạo hiệu ứng lan tỏa)
            for (let i = 0; i < 8; i++) {
                const angle = startAngle + (endAngle - startAngle) * (i / 7);
                const x1 = Math.cos(angle) * (a.currentRadius * 0.2);
                const y1 = Math.sin(angle) * (a.currentRadius * 0.2);
                const x2 = Math.cos(angle) * a.currentRadius;
                const y2 = Math.sin(angle) * a.currentRadius;

                ctx.beginPath();
                ctx.moveTo(x1, y1);
                ctx.lineTo(x2, y2);
                ctx.strokeStyle = `rgba(255, 100, 100, ${alpha * 0.9})`;
                ctx.lineWidth = 2 + Math.sin(Date.now() / 100 + i) * 1;
                ctx.stroke();
            }

            ctx.restore();

            // Hiệu ứng glow bên ngoài
            ctx.save();
            ctx.translate(a.x, a.y);
            ctx.shadowBlur = 20;
            ctx.shadowColor = 'rgba(255, 0, 0, 0.8)';
            ctx.beginPath();
            ctx.arc(0, 0, a.currentRadius, startAngle, endAngle, anticlockwise);
            ctx.strokeStyle = `rgba(255, 50, 50, ${alpha * 0.5})`;
            ctx.lineWidth = 8;
            ctx.stroke();
            ctx.shadowBlur = 0;
            ctx.restore();
        }
    }

    // ========== ENEMY PROJECTILES ==========
    for (const a of projectileEffects) {
        if (a.owner === 'enemy' && a.type === 'enemy_bullet') {
            const img = imgs[a.sprite];
            // KIỂM TRA ẢNH KỸ HƠN
            if (img && img.complete && img.naturalWidth > 0 && img.naturalHeight > 0) {
                const fw = img.naturalWidth / (a.totalFrames || 1);
                const fh = img.naturalHeight;
                const sx = (a.frame || 0) * fw;
                const drawSize = (a.size || 15) * 2;
                try {
                    ctx.drawImage(img, sx, 0, fw, fh, a.x - drawSize / 2, a.y - drawSize / 2, drawSize, drawSize);
                } catch (e) {
                    // Fallback nếu drawImage lỗi
                    ctx.fillStyle = '#ff4444';
                    ctx.beginPath();
                    ctx.arc(a.x, a.y, (a.size || 10), 0, Math.PI * 2);
                    ctx.fill();
                }
            } else {
                // Fallback - vẽ hình tròn đỏ
                ctx.fillStyle = '#ff4444';
                ctx.beginPath();
                ctx.arc(a.x, a.y, (a.size || 10), 0, Math.PI * 2);
                ctx.fill();

                // Thêm glow effect
                ctx.fillStyle = 'rgba(255, 68, 68, 0.5)';
                ctx.beginPath();
                ctx.arc(a.x, a.y, (a.size || 10) + 5, 0, Math.PI * 2);
                ctx.fill();
            }
        }
    }

    // ========== PROJECTILE EFFECTS ==========
    for (const a of projectileEffects) {
        const img = imgs[a.sprite];
        if (img && img.complete) {
            if (a.isLaser) {
                const fw = img.naturalWidth;
                const fh = img.naturalHeight / a.totalFrames;
                const sy = a.frame * fh;
                const angle = Math.atan2(a.endY - a.y, a.endX - a.x);
                const length = Math.hypot(a.endX - a.x, a.endY - a.y);
                ctx.save();
                ctx.translate(a.x, a.y);
                ctx.rotate(angle);
                ctx.drawImage(img, 0, sy, fw, fh, 0, -a.size / 2, length, a.size);
                ctx.restore();
            } else {
                const fw = img.naturalWidth / a.totalFrames;
                const fh = img.naturalHeight;
                const sx = a.frame * fw;

                // Màu sắc khác nhau cho đạn enemy
                if (a.owner === 'enemy') {
                    ctx.fillStyle = '#ff4444';
                    ctx.beginPath();
                    ctx.arc(a.x, a.y, a.size / 2, 0, Math.PI * 2);
                    ctx.fill();
                    // Vẫn vẽ sprite nếu có
                    if (img && img.complete) {
                        ctx.drawImage(img, sx, 0, fw, fh, a.x - a.size, a.y - a.size, a.size * 2, a.size * 2);
                    }
                } else {
                    ctx.drawImage(img, sx, 0, fw, fh, a.x - a.size, a.y - a.size, a.size * 2, a.size * 2);
                }
            }
        }
    }

    // ========== PARTICLES ==========
    for (const p of particles) {
        const img = imgs[p.sprite];
        if (img && img.complete) {
            ctx.globalAlpha = p.life;
            ctx.drawImage(img, p.x - p.size, p.y - p.size, p.size * 2, p.size * 2);
        }
    }
    ctx.globalAlpha = 1;

    // ========== SHIELD EFFECT ==========
    if (shieldActive && shieldFrame === 2) {
        ctx.strokeStyle = '#44aaff';
        ctx.lineWidth = 6;
        ctx.beginPath();
        ctx.arc(player.x + player.w / 2, player.y + player.h / 2, 50, 0, Math.PI * 2);
        ctx.stroke();
        ctx.globalAlpha = 0.3;
        ctx.fillStyle = '#44aaff';
        ctx.fill();
        ctx.globalAlpha = 1;
    } else if (shieldActive && shieldFrame === 3) {
        ctx.strokeStyle = '#ffaa44';
        ctx.lineWidth = 6;
        ctx.beginPath();
        ctx.arc(player.x + player.w / 2, player.y + player.h / 2, 50, 0, Math.PI * 2);
        ctx.stroke();
        ctx.globalAlpha = 0.2;
        ctx.fillStyle = '#ffaa44';
        ctx.fill();
        ctx.globalAlpha = 1;
    }

    // ========== GROUND EFFECTS ==========
    for (const g of groundEffects) {
        const img = imgs[g.sprite];
        if (img && img.complete) {
            const fw = img.naturalWidth / g.totalFrames;
            const fh = img.naturalHeight;
            const sx = g.frame * fw;
            const drawSize = (g.size || 50) * (g.scale || 1);
            ctx.drawImage(img, sx, 0, fw, fh, g.x - drawSize / 2, g.y - drawSize / 2, drawSize, drawSize);
        }
    }

    // ========== PLAYER ==========
    renderPlayer(ctx, player, imgs, animConfig, shieldActive, powerUpActive, transitionState, transitionFrame);

    // ========== OVERLAYS ==========
    for (const ov of overlays) {
        const img = imgs[ov.sprite];
        if (img && img.complete) {
            ctx.globalAlpha = ov.intensity || 0.5;
            ctx.drawImage(img, 0, 0, CANVAS_WIDTH, CANVAS_HEIGHT);
        }
    }
    ctx.globalAlpha = 1;

    // ========== PORTAL ==========
    if (portal && portal.active) {
        const portalImg = imgs[portal.sprite];
        if (portalImg && portalImg.complete) {
            ctx.drawImage(portalImg, portal.x, portal.y, portal.w, portal.h);

            // Hiệu ứng glow
            ctx.globalAlpha = 0.3 + Math.sin(Date.now() / 500) * 0.2;
            ctx.drawImage(portalImg, portal.x, portal.y, portal.w, portal.h);
            ctx.globalAlpha = 1;
        } else {
            ctx.fillStyle = '#4a0';
            ctx.fillRect(portal.x, portal.y, portal.w, portal.h);
            ctx.fillStyle = '#0f0';
            ctx.font = '24px monospace';
            ctx.textAlign = 'center';
            ctx.fillText('➡', portal.x + portal.w / 2, portal.y + portal.h / 2);
            ctx.textAlign = 'left';
        }
    }
    ctx.restore(); // Restore camera transform

    if (renderLogCount <= 3) {
        console.log(`✅ [RENDER] Hoàn thành render #${renderLogCount}\n`);
    }
}

function renderPlayer(ctx, player, imgs, animConfig, shieldActive, powerUpActive, transitionState, transitionFrame) {
    let spriteKey = player.anim;
    let cfg;

    // Ưu tiên transitionState trước - GIỐNG FILE TEST
    if (transitionState === 'shield') {
        spriteKey = 'effect_barrier_shield';
        cfg = { frames: 4, rows: 1, speed: 0.1, loop: false };
        const img = imgs[spriteKey];
        if (img && img.complete) {
            const fw = img.naturalWidth / 4;
            const fh = img.naturalHeight;
            const sx = transitionFrame * fw;
            ctx.drawImage(img, sx, 0, fw, fh, player.x, player.y, player.w, player.h);
        }
        // Vẽ khung viền xanh cho transition
        ctx.strokeStyle = 'rgba(0,255,0,0.4)';
        ctx.strokeRect(player.x, player.y, player.w, player.h);
        return;
    } else if (transitionState === 'cure') {
        spriteKey = 'effect_cure_heal';
        cfg = { frames: 8, rows: 1, speed: 0.0625, loop: false };
        const img = imgs[spriteKey];
        if (img && img.complete) {
            const fw = img.naturalWidth / 8;
            const fh = img.naturalHeight;
            const sx = transitionFrame * fw;
            const offsetY = -transitionFrame * 6;
            ctx.drawImage(img, sx, 0, fw, fh, player.x, player.y + offsetY, player.w, player.h);
        }
        ctx.strokeStyle = 'rgba(0,255,0,0.4)';
        ctx.strokeRect(player.x, player.y, player.w, player.h);
        return;
    } else if (transitionState === 'powerup') {
        spriteKey = 'effect_rapidfire_boost';
        cfg = { frames: 6, rows: 1, speed: 0.083, loop: false };
        const img = imgs[spriteKey];
        if (img && img.complete) {
            const fw = img.naturalWidth / 6;
            const fh = img.naturalHeight;
            const sx = transitionFrame * fw;
            ctx.drawImage(img, sx, 0, fw, fh, player.x, player.y, player.w, player.h);
        }
        ctx.strokeStyle = 'rgba(0,255,0,0.4)';
        ctx.strokeRect(player.x, player.y, player.w, player.h);
        return;
    }

    // Xử lý infected
    if (player.isInfected && player.anim !== 'death' && player.anim !== 'idle_infected' && player.anim !== 'infected' && player.anim !== 'run_infected') {
        if (player.anim === 'run') spriteKey = 'run_infected';
        else if (player.anim === 'idle') spriteKey = 'idle_infected';
    }
    // Xử lý shield và powerup kết hợp
    else if (shieldActive && powerUpActive) {
        if (player.anim === 'shoot') {
            if (player.shootRow === 1) spriteKey = 'both_shoot_up';
            else if (player.shootRow === 2) spriteKey = 'both_shoot_down';
            else spriteKey = 'both_shoot_straight';
        } else {
            spriteKey = 'both_' + player.anim;
        }
    }
    // Chỉ shield
    else if (shieldActive) {
        if (player.anim === 'shoot') {
            if (player.shootRow === 1) spriteKey = 'shield_shoot_up';
            else if (player.shootRow === 2) spriteKey = 'shield_shoot_down';
            else spriteKey = 'shield_shoot_straight';
        } else {
            spriteKey = 'shield_' + player.anim;
        }
    }
    // Chỉ powerup
    else if (powerUpActive) {
        if (player.anim === 'shoot') {
            if (player.shootRow === 1) spriteKey = 'powerup_shoot_up';
            else if (player.shootRow === 2) spriteKey = 'powerup_shoot_down';
            else spriteKey = 'powerup_shoot_straight';
        } else {
            spriteKey = 'powerup_' + player.anim;
        }
    }
    // Bắn chéo
    else if (player.anim === 'shoot') {
        if (player.shootRow === 1) spriteKey = 'shoot_up';
        else if (player.shootRow === 2) spriteKey = 'shoot_down';
    }

    cfg = animConfig[spriteKey];
    if (!cfg) {
        if (spriteKey && spriteKey.includes('shoot')) cfg = animConfig['shoot'];
        else if (spriteKey && spriteKey.includes('jump')) cfg = animConfig['jump'];
        else if (spriteKey && spriteKey.includes('run')) cfg = animConfig['run'];
        else cfg = animConfig['idle'];
    }

    const img = imgs[spriteKey];
    if (img && img.complete && img.naturalWidth > 0) {
        const fw = img.naturalWidth / cfg.frames;
        const fh = img.naturalHeight / cfg.rows;
        const sx = player.frame * fw;
        const sy = 0;

        if (player.facing === -1) {
            ctx.save();
            ctx.translate(player.x + player.w, player.y);
            ctx.scale(-1, 1);
            ctx.drawImage(img, sx, sy, fw, fh, 0, 0, player.w, player.h);
            ctx.restore();
        } else {
            ctx.drawImage(img, sx, sy, fw, fh, player.x, player.y, player.w, player.h);
        }
    }

    // Hiệu ứng bất tử (nhấp nháy)
    if (player.invincibleTimer > 0 && Math.floor(player.invincibleTimer * 10) % 2 === 0) {
        ctx.fillStyle = 'rgba(255,255,255,0.4)';
        ctx.fillRect(player.x, player.y, player.w, player.h);
    }
}