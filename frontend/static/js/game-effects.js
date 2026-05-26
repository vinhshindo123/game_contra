/**
 * CONTRA: HỒNG THỦY KÝ SINH - Effects System
 */

// ==================== GLOBAL EFFECT ARRAYS ====================
let effects = [];
let particles = [];
let overlays = [];
let bossAttacks = [];
let enemyAttacks = [];
let projectileEffects = [];
let groundEffects = [];
let auraEffects = [];

// ==================== ITEM EFFECT STATES ====================
let shieldActive = false;
let shieldTimer = 0;
let shieldFrame = 0;
let powerUpActive = false;
let powerUpTimer = 0;
let powerUpFrame = 0;
let infectionLevel = 0;
let transitionState = null;
let transitionTimer = 0;
let transitionFrame = 0;
let transitionTotalFrames = 0;

// ==================== UPDATE EFFECTS ====================
function updateEffects(dt, player, enemies, boss, GROUND_Y, imgs, stageWidth) {
    // Update ground effects
    for (let i = groundEffects.length - 1; i >= 0; i--) {
        const g = groundEffects[i];
        g.life -= dt;
        if (g.totalFrames) {
            g.frameTimer = (g.frameTimer || 0) + dt;
            if (g.frameTimer >= (g.frameDuration || 0.05)) {
                g.frameTimer = 0;
                g.frame = (g.frame + 1) % g.totalFrames;
            }
        }
        if (g.life <= 0) groundEffects.splice(i, 1);
    }

    // ========== ENEMY ATTACKS (Sóng bán nguyệt của whisperer) ==========
    for (let i = enemyAttacks.length - 1; i >= 0; i--) {
        const a = enemyAttacks[i];

        if (a.type === 'semicircle_wave') {
            a.life -= dt;

            if (a.life <= 0) {
                enemyAttacks.splice(i, 1);
                continue;
            }

            const elapsed = (Date.now() - a.startTime) / 1000;
            const progress = Math.min(1, elapsed / a.duration);
            a.currentRadius = 40 + (a.maxRadius - 40) * progress;
            const alpha = Math.max(0, 0.6 - (a.currentRadius / a.maxRadius) * 0.4);

            ctx.save();
            ctx.translate(a.x, a.y);

            // SỬA: Vẽ bán nguyệt đúng hướng dựa trên direction
            let startAngle, endAngle, anticlockwise;

            if (a.direction === 1) {
                // Hướng phải: vẽ bán nguyệt hướng về bên phải (từ -90° đến 90°)
                startAngle = -Math.PI / 2;
                endAngle = Math.PI / 2;
                anticlockwise = false;
            } else {
                // Hướng trái: vẽ bán nguyệt hướng về bên trái (từ 90° đến 270°)
                startAngle = Math.PI / 2;
                endAngle = 3 * Math.PI / 2;  // SỬA: dùng 270° thay vì -90°
                anticlockwise = false;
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

            // Tia sáng bên trong
            for (let i = 0; i <= 8; i++) {
                const t = i / 8;
                const angle = startAngle + (endAngle - startAngle) * t;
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

            // Hiệu ứng glow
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

    // Trong hàm updateEffects, thêm phần cập nhật transition frame (giống file test)
    if (transitionState) {
        transitionTimer -= dt;
        if (transitionTimer <= 0) {
            transitionState = null;
        } else {
            // Tính frame dựa trên timer
            const totalTime = (transitionState === 'shield' ? 0.4 : (transitionState === 'cure' ? 0.5 : 0.5));
            const progress = 1 - (transitionTimer / totalTime);
            transitionFrame = Math.floor(progress * transitionTotalFrames);
            if (transitionFrame >= transitionTotalFrames) transitionFrame = transitionTotalFrames - 1;
        }
    }

    // Update shield
    if (shieldActive) {
        shieldTimer -= dt;
        if (shieldTimer > 7) shieldFrame = 1;
        else if (shieldTimer > 3) shieldFrame = 2;
        else if (shieldTimer > 1) shieldFrame = 3;
        else if (shieldTimer > 0) shieldFrame = 4;
        if (shieldTimer <= 0) { shieldActive = false; shieldFrame = 0; }
    }

    // Update power-up
    if (powerUpActive) {
        powerUpTimer -= dt;
        if (powerUpTimer > 8) powerUpFrame = 1;
        else if (powerUpTimer > 3) powerUpFrame = 2;
        else if (powerUpTimer > 0) powerUpFrame = 3;
        if (powerUpTimer <= 0) { powerUpActive = false; powerUpFrame = 0; }
    }

    // Update transition
    if (transitionState) {
        transitionTimer -= dt;
        if (transitionTimer <= 0) transitionState = null;
    }

    // Update projectile effects
    for (let i = projectileEffects.length - 1; i >= 0; i--) {
        const a = projectileEffects[i];
        a.life -= dt;

        // ========== XỬ LÝ ĐẠN ENEMY ==========
        if (a.owner === 'enemy' && a.type === 'enemy_bullet') {
            // Cập nhật quãng đường đã đi
            if (a.vx || a.vy) {
                const speed = Math.hypot(a.vx, a.vy);
                a.distanceTraveled = (a.distanceTraveled || 0) + speed * dt * 60;

                // Xóa đạn nếu vượt quá tầm bắn
                if (a.distanceTraveled > (a.maxDistance || 500)) {
                    projectileEffects.splice(i, 1);
                    continue;
                }
            }

            // Xóa đạn khi hết life hoặc ra khỏi màn hình
            if (a.life <= 0) {
                projectileEffects.splice(i, 1);
                continue;
            }

            if (a.x < -200 || a.x > stageWidth + 200 || a.y < -200 || a.y > CANVAS_HEIGHT + 200) {
                projectileEffects.splice(i, 1);
                continue;
            }

            // XỬ LÝ VA CHẠM VỚI PLAYER
            if (player && player.invincibleTimer <= 0 && !player.isDead && !a.hit) {
                const distToPlayer = Math.hypot(a.x - (player.x + player.w / 2), a.y - (player.y + player.h / 2));
                if (distToPlayer < a.size / 2 + 20) {
                    player.hp -= a.damage;
                    player.invincibleTimer = 0.8;
                    if (typeof playPlayerHurtSound === 'function') playPlayerHurtSound();
                    if (!player.isInfected) setPlayerAnimCallback('hurt', 0, 0);
                    a.hit = true;
                    a.hitTimer = 0.2;
                    a.damage = 0;

                    // Tạo hiệu ứng nổ nhỏ
                    groundEffects.push({
                        sprite: 'effect_bomb_explosion',
                        x: a.x, y: a.y,
                        frame: 0,
                        totalFrames: 4,
                        frameTimer: 0,
                        frameDuration: 0.05,
                        life: 0.2,
                        scale: 0.5
                    });

                    projectileEffects.splice(i, 1);
                    continue;
                }
            }

            // Di chuyển đạn
            a.x += a.vx * dt * 60;
            a.y += a.vy * dt * 60;
            continue;
        }

        if (a.hit) {
            a.hitTimer -= dt;
            if (a.hitTimer <= 0) { projectileEffects.splice(i, 1); continue; }
        }

        if (a.type === 'laser') {
            a.frameTimer = (a.frameTimer || 0) + dt;
            if (a.frameTimer >= a.frameDuration) {
                a.frameTimer = 0;
                a.frame++;
                if (a.frame >= a.totalFrames) { projectileEffects.splice(i, 1); continue; }
            }
            if (a.frame === 0) a.size = 6;
            else if (a.frame === 1) a.size = 18;
            else if (a.frame === 2) a.size = 8;
            continue;
        }

        // ========== MACHINE GUN & SPREAD ==========
        if (a.type === 'bullet' || a.type === 'spread') {
            if (a.frame === 0) {
                a.frameTimer = (a.frameTimer || 0) + dt;
                if (a.frameTimer >= a.frameDuration) {
                    a.frameTimer = 0;
                    a.frame = 1;
                    a.size = 18;
                    a.life = 2.5;
                }
                a.size = 28;  // Muzzle flash to
                a.damage = 0;
            } else if (a.frame === 1) {
                a.size = 18;
                a.damage = a.type === 'bullet' ? 12 : 10;
                a.x += a.vx * dt * 60;
                a.y += a.vy * dt * 60;

                let collided = false;

                // Va chạm với enemy
                for (let j = 0; j < enemies.length; j++) {
                    const enemy = enemies[j];
                    if (!enemy.alive) continue;
                    if (Math.hypot(a.x - (enemy.x + enemy.w / 2), a.y - (enemy.y + enemy.h / 2)) < a.size / 2 + 25) {
                        enemy.hp -= a.damage;
                        enemy.hurtTimer = 0.2;
                        collided = true;

                        if (typeof playEnemyHurtSound === 'function') playEnemyHurtSound();

                        // Tạo hiệu ứng nổ
                        groundEffects.push({
                            sprite: 'effect_bomb_explosion',
                            x: a.x, y: a.y,
                            frame: 0,
                            totalFrames: 4,
                            frameTimer: 0,
                            frameDuration: 0.05,
                            life: 0.3,
                            scale: 0.8
                        });

                        // Thêm particle máu
                        for (let p = 0; p < 8; p++) {
                            particles.push({
                                x: a.x, y: a.y,
                                vx: (Math.random() - 0.5) * 5,
                                vy: (Math.random() - 0.5) * 5 - 2,
                                sprite: 'blood_particle',
                                life: 0.5,
                                size: 4 + Math.random() * 4
                            });
                        }

                        if (enemy.hp <= 0 && enemy.alive) {
                            if (typeof playEnemyDeathSound === 'function') playEnemyDeathSound();
                            enemy.alive = false;
                            enemy.animFrame = enemy.totalFrames - 1;
                            enemy.deathTimer = 0.6;
                            enemiesKilled++;
                            gameScore += enemy.score;
                            updateScoreDisplay();

                            // ===== THÊM CODE NÀY: RỚT ITEM THEO TỈ LỆ MỚI =====
                            const dropItem = getRandomItemDrop();
                            if (dropItem) {
                                spawnItem(enemy.x + enemy.w / 2, enemy.y + enemy.h / 2, dropItem);
                            }
                            // ================================================
                        }
                        break;
                    }
                }

                // Va chạm với boss
                if (!collided && boss && boss.alive) {
                    if (Math.hypot(a.x - (boss.x + boss.w / 2), a.y - (boss.y + boss.h / 2)) < a.size / 2 + 45) {
                        boss.hp -= a.damage;
                        boss.hurtFlash = 0.3;
                        collided = true;

                        // Tạo hiệu ứng nổ to hơn cho boss
                        groundEffects.push({
                            sprite: 'effect_bomb_explosion',
                            x: a.x, y: a.y,
                            frame: 0,
                            totalFrames: 4,
                            frameTimer: 0,
                            frameDuration: 0.05,
                            life: 0.4,
                            scale: 1.2
                        });

                        // Thêm particle máu nhiều hơn
                        for (let p = 0; p < 12; p++) {
                            particles.push({
                                x: a.x, y: a.y,
                                vx: (Math.random() - 0.5) * 6,
                                vy: (Math.random() - 0.5) * 6 - 3,
                                sprite: 'blood_particle',
                                life: 0.6,
                                size: 5 + Math.random() * 5
                            });
                        }
                    }
                }

                if (collided) {
                    a.frame = 2;
                    a.hit = true;
                    a.hitTimer = 0.2;
                    a.damage = 0;
                    a.size = 35;
                    a.frameTimer = 0;
                }

                if (a.x < -100 || a.x > stageWidth + 100 || a.y < -100 || a.y > CANVAS_HEIGHT + 100) {
                    projectileEffects.splice(i, 1);
                    continue;
                }
            }
            continue;
        }

        // ========== FLAME ==========
        if (a.type === 'flame') {
            a.frameTimer = (a.frameTimer || 0) + dt;
            if (a.frameTimer >= a.frameDuration) {
                a.frameTimer = 0;
                if (a.frame < 2) a.frame++;
            }

            if (a.frame === 0) {
                a.size = 16;
                a.damage = 12;
            } else if (a.frame === 1) {
                a.size = 22;
                a.damage = 16;
            } else if (a.frame === 2) {
                a.size = 28;
                a.damage = 20;
            }

            if (!a.hit) {
                a.x += a.vx * dt * 60;
                a.y += a.vy * dt * 60;
            }

            if (!a.hit && a.frame >= 2) {
                let collided = false;

                for (let j = 0; j < enemies.length; j++) {
                    const enemy = enemies[j];
                    if (!enemy.alive) continue;
                    if (Math.hypot(a.x - (enemy.x + enemy.w / 2), a.y - (enemy.y + enemy.h / 2)) < a.size / 2 + 25) {
                        enemy.hp -= a.damage;
                        enemy.hurtTimer = 0.2;
                        collided = true;

                        if (typeof playEnemyHurtSound === 'function') playEnemyHurtSound();

                        // Hiệu ứng nổ lửa
                        groundEffects.push({
                            sprite: 'effect_flame_spiral',
                            x: a.x, y: a.y,
                            frame: 0,
                            totalFrames: 4,
                            frameTimer: 0,
                            frameDuration: 0.05,
                            life: 0.3,
                            scale: 0.7
                        });

                        if (enemy.hp <= 0 && enemy.alive) {
                            if (typeof playEnemyDeathSound === 'function') playEnemyDeathSound();
                            enemy.alive = false;
                            enemy.animFrame = enemy.totalFrames - 1;
                            enemy.deathTimer = 0.6;
                            enemiesKilled++;
                            gameScore += enemy.score;
                            updateScoreDisplay();

                            // ===== THÊM CODE NÀY: RỚT ITEM THEO TỈ LỆ MỚI =====
                            const dropItem = getRandomItemDrop();
                            if (dropItem) {
                                spawnItem(enemy.x + enemy.w / 2, enemy.y + enemy.h / 2, dropItem);
                            }
                            // ================================================
                        }
                        break;
                    }
                }

                if (!collided && boss && boss.alive) {
                    if (Math.hypot(a.x - (boss.x + boss.w / 2), a.y - (boss.y + boss.h / 2)) < a.size / 2 + 50) {
                        boss.hp -= a.damage;
                        boss.hurtFlash = 0.3;
                        collided = true;

                        groundEffects.push({
                            sprite: 'effect_flame_spiral',
                            x: a.x, y: a.y,
                            frame: 0,
                            totalFrames: 4,
                            frameTimer: 0,
                            frameDuration: 0.05,
                            life: 0.4,
                            scale: 1.0
                        });
                    }
                }

                if (collided) {
                    a.frame = 3;
                    a.hit = true;
                    a.hitTimer = 0.2;
                    a.damage = 0;
                    a.size = 40;
                    a.frameTimer = 0;
                }
            }

            if (!a.hit && (a.x < -100 || a.x > stageWidth + 100 || a.y < -100 || a.y > CANVAS_HEIGHT + 100)) {
                projectileEffects.splice(i, 1);
                continue;
            }

            if (a.life <= 0 || (a.hit && a.hitTimer <= 0)) {
                projectileEffects.splice(i, 1);
                continue;
            }
            continue;
        }

        // ========== BOMB ==========
        if (a.type === 'bomb') {
            a.frameTimer = (a.frameTimer || 0) + dt;
            if (a.frameTimer >= a.frameDuration) {
                a.frameTimer = 0;
                if (!a.exploded && a.frame < 1) a.frame++;
            }

            if (!a.exploded) {
                if (a.frame === 0) {
                    a.size = 18;
                    a.damage = 60;
                } else if (a.frame === 1) {
                    a.size = 24;
                    a.damage = 60;
                }
                a.y += a.vy * dt * 60;

                // Nổ khi chạm đất
                if (a.y >= a.targetY - 20) {
                    a.exploded = true;
                    a.frame = 2;
                    a.damage = 0;
                    a.hit = true;
                    a.hitTimer = 0.6;
                    a.y = a.targetY;

                    // Hiệu ứng nổ lớn
                    groundEffects.push({
                        sprite: 'effect_bomb_explosion',
                        x: a.x, y: a.y,
                        frame: 0,
                        totalFrames: 4,
                        frameTimer: 0,
                        frameDuration: 0.05,
                        life: 0.5,
                        scale: 1.5
                    });

                    // Hiệu ứng rung màn hình (nhẹ)
                    cameraShake = 0.2;

                    // Gây sát thương vùng cho enemy
                    for (let j = 0; j < enemies.length; j++) {
                        const enemy = enemies[j];
                        if (!enemy.alive) continue;
                        const dist = Math.hypot(a.x - (enemy.x + enemy.w / 2), a.y - (enemy.y + enemy.h / 2));
                        if (dist < 120) {
                            enemy.hp -= 60;
                            enemy.hurtTimer = 0.3;

                            // Thêm particle cho enemy
                            for (let p = 0; p < 6; p++) {
                                particles.push({
                                    x: enemy.x + enemy.w / 2, y: enemy.y + enemy.h / 2,
                                    vx: (Math.random() - 0.5) * 8,
                                    vy: (Math.random() - 0.5) * 8 - 4,
                                    sprite: 'blood_particle',
                                    life: 0.5,
                                    size: 4
                                });
                            }

                            if (enemy.hp <= 0 && enemy.alive) {
                                if (typeof playEnemyDeathSound === 'function') playEnemyDeathSound();
                                enemy.alive = false;
                                enemy.animFrame = enemy.totalFrames - 1;
                                enemy.deathTimer = 0.6;
                                enemiesKilled++;
                                gameScore += enemy.score;
                                updateScoreDisplay();

                                // ===== THÊM CODE NÀY: RỚT ITEM THEO TỈ LỆ MỚI =====
                                const dropItem = getRandomItemDrop();
                                if (dropItem) {
                                    spawnItem(enemy.x + enemy.w / 2, enemy.y + enemy.h / 2, dropItem);
                                }
                                // ================================================
                            }
                        }
                    }

                    // Sát thương cho boss
                    if (boss && boss.alive) {
                        const dist = Math.hypot(a.x - (boss.x + boss.w / 2), a.y - (boss.y + boss.h / 2));
                        if (dist < 130) {
                            boss.hp -= 60;
                            boss.hurtFlash = 0.4;

                            for (let p = 0; p < 10; p++) {
                                particles.push({
                                    x: boss.x + boss.w / 2, y: boss.y + boss.h / 2,
                                    vx: (Math.random() - 0.5) * 10,
                                    vy: (Math.random() - 0.5) * 8 - 4,
                                    sprite: 'blood_particle',
                                    life: 0.6,
                                    size: 6
                                });
                            }
                        }
                    }
                }
            }

            if (a.exploded) {
                if (a.frame === 2) {
                    a.size = 60;
                    a.frame = 3;
                    a.frameTimer = 0;
                } else if (a.frame === 3) {
                    a.size = 80;
                }
            }

            if (a.life <= 0 || (a.hit && a.hitTimer <= 0)) {
                projectileEffects.splice(i, 1);
                continue;
            }
            continue;
        }
    }

    // Update effects
    for (let i = effects.length - 1; i >= 0; i--) {
        const e = effects[i];
        e.life -= dt;
        if (e.life <= 0 && !e.loop) { effects.splice(i, 1); continue; }
        if (e.loop && e.life <= 0) { e.life = e.originalLife || 0.8; e.frame = 0; }
        if (e.followPlayer && player) { e.x = player.x + player.w / 2; e.y = player.y - (e.sprite === 'effect_cure_heal' ? 20 : player.h / 2); }
        if (e.vx) { e.x += e.vx; e.y += e.vy; }
        e.frameTimer = (e.frameTimer || 0) + dt;
        const frameDuration = e.frameDuration || 0.08;
        if (e.frameTimer >= frameDuration) {
            e.frameTimer = 0;
            e.frame = (e.frame + 1) % e.totalFrames;
        }
    }

    // Update particles
    for (let i = particles.length - 1; i >= 0; i--) {
        const p = particles[i];
        p.life -= dt;
        p.x += p.vx * dt * 60;
        p.y += p.vy * dt * 60;
        p.vy += 2 * dt * 60;
        if (p.life <= 0 || p.y > GROUND_Y + 50) particles.splice(i, 1);
    }

    // Update boss attacks
    for (let i = bossAttacks.length - 1; i >= 0; i--) {
        const a = bossAttacks[i];
        a.life -= dt;

        // Cập nhật frame animation cho boss attacks
        if (a.totalFrames) {
            a.frameTimer = (a.frameTimer || 0) + dt;
            const frameDuration = a.frameDuration || 0.1;
            if (a.frameTimer >= frameDuration) {
                a.frameTimer = 0;
                a.frame = (a.frame + 1) % a.totalFrames;
            }
        }

        // Di chuyển đạn (trừ laser và ground effects)
        if (!a.isLaser && a.type !== 'toxic' && a.type !== 'crush') {
            a.x += a.vx * dt * 60;
            a.y += a.vy * dt * 60;
        }

        // Xóa attack nếu hết life hoặc ra khỏi màn hình
        if (a.life <= 0 || a.x < -200 || a.x > stageWidth + 200 || a.y < -200 || a.y > CANVAS_HEIGHT + 200) {
            if (a.onHit) a.onHit();
            bossAttacks.splice(i, 1);
            continue;
        }

        // Xử lý va chạm với player
        if (player.invincibleTimer <= 0 && !player.isDead && a.owner === 'boss') {
            let distToPlayer;
            if (a.isLaser && a.frame === 1) {
                distToPlayer = pointToLineDistance(
                    { x: player.x + player.w / 2, y: player.y + player.h / 2 },
                    { x: a.x, y: a.y }, { x: a.endX, y: a.endY }
                );
            } else {
                distToPlayer = Math.hypot(a.x - (player.x + player.w / 2), a.y - (player.y + player.h / 2));
            }

            const hitRadius = a.isLaser ? 30 : (a.size + 20);
            if (distToPlayer < hitRadius && a.damage > 0) {
                player.hp -= a.damage;
                player.invincibleTimer = 0.8;
                if (typeof playPlayerHurtSound === 'function') playPlayerHurtSound();
                if (!player.isInfected) setPlayerAnimCallback('hurt', 0, 0);
                if (a.type !== 'toxic' && a.type !== 'crush') {
                    bossAttacks.splice(i, 1);
                    continue;
                }
            }
        }

        // Xử lý damage over time cho toxic pool
        if (a.type === 'toxic' && a.damageOverTime && player.invincibleTimer <= 0) {
            const distToPlayer = Math.hypot(a.x - (player.x + player.w / 2), a.y - (player.y + player.h / 2));
            if (distToPlayer < a.size) {
                player.hp -= a.damage * dt * 60;
                player.invincibleTimer = 0.2;
                if (!player.isInfected) setPlayerAnimCallback('hurt', 0, 0);
            }
        }

        // Xử lý crush zone
        if (a.type === 'crush' && player.invincibleTimer <= 0 && !player.isDead) {
            const distToPlayer = Math.hypot(a.x + a.size / 2 - (player.x + player.w / 2), a.y - (player.y + player.h / 2));
            if (Math.abs(distToPlayer) < a.size / 2 + 30) {
                player.hp -= a.damage;
                player.invincibleTimer = 0.8;
                if (!player.isInfected) setPlayerAnimCallback('hurt', 0, 0);
            }
        }
    }

    // Update infection level
    if (player && player.isInfected) {
        // Tăng infection level khi bị nhiễm
        infectionLevel = Math.min(100, infectionLevel + dt * 25);

        // Khởi tạo infectionStartTime nếu chưa có
        if (!player.infectionStartTime) {
            player.infectionStartTime = Date.now();
            console.log('🦠 Bắt đầu nhiễm!');
        }

        const infectionDuration = (Date.now() - player.infectionStartTime) / 1000;

        // Sau 3 giây, bắt đầu giảm dần infection level
        if (infectionDuration > 3.0) {
            infectionLevel = Math.max(0, infectionLevel - dt * 30);

            // Hiển thị log khi đang giảm
            if (Math.floor(infectionLevel) % 10 === 0 && infectionLevel > 0) {
                console.log(`💚 Đang hồi phục: ${Math.floor(infectionLevel)}%`);
            }

            // Khi infectionLevel về 0 thì hết nhiễm
            if (infectionLevel <= 0) {
                player.isInfected = false;
                player.infectionStartTime = null;
                infectionLevel = 0;
                // Đặt lại animation về bình thường
                if (typeof setPlayerAnimCallback === 'function') {
                    setPlayerAnimCallback('idle', 0, 0);
                }
                console.log('💚 Hết nhiễm! Trở lại bình thường.');
            }
        } else {
            // Log trạng thái nhiễm
            if (Math.floor(infectionDuration) !== Math.floor(infectionDuration - dt)) {
                console.log(`🦠 Đã nhiễm ${Math.floor(infectionDuration)} giây, sẽ hồi phục sau ${3 - Math.floor(infectionDuration)} giây`);
            }
        }
    } else {
        // Giảm dần infection level khi không bị nhiễm
        if (infectionLevel > 0) {
            infectionLevel = Math.max(0, infectionLevel - dt * 15);
            if (infectionLevel <= 0 && player) {
                player.isInfected = false;
                player.infectionStartTime = null;
                if (typeof setPlayerAnimCallback === 'function' && player.anim !== 'death') {
                    setPlayerAnimCallback('idle', 0, 0);
                }
            }
        }
    }

    // Update overlays
    for (let i = overlays.length - 1; i >= 0; i--) {
        overlays[i].timer -= dt;
        if (overlays[i].timer <= 0) overlays.splice(i, 1);
    }
}

function collectItemEffect(itemSymbol, player, imgs, setAnimCallback) {
    if (itemSymbol === 'B') {
        transitionState = 'shield';
        transitionTimer = 0.4;
        transitionFrame = 0;
        transitionTotalFrames = 4;
        shieldActive = false;
        setTimeout(() => {
            shieldActive = true;
            shieldTimer = 10.0;
            shieldFrame = 2;
            if (setAnimCallback) setAnimCallback(player.anim, 0, player.shootRow);
            transitionState = null;
        }, 400);
    } else if (itemSymbol === 'C') {
        player.isInfected = false;
        player.hp = Math.min(player.maxHp, player.hp + 30);
        transitionState = 'cure';
        transitionTimer = 0.5;
        transitionFrame = 0;
        transitionTotalFrames = 2;
        setTimeout(() => {
            transitionState = null;
            if (setAnimCallback) setAnimCallback('idle', 0, 0);
        }, 500);
    } else if (itemSymbol === 'R') {
        transitionState = 'powerup';
        transitionTimer = 0.5;
        transitionFrame = 0;
        transitionTotalFrames = 4;
        setTimeout(() => {
            powerUpActive = true;
            powerUpTimer = 10.0;
            powerUpFrame = 2;
            if (setAnimCallback) setAnimCallback(player.anim, 0, player.shootRow);
            transitionState = null;
        }, 500);
    }
}