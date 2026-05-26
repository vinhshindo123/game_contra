/**
 * CONTRA: HỒNG THỦY KÝ SINH - Player System
 */

function createPlayer() {
    let player = {
        x: 200, y: PLAYER_Y, w: PLAYER_WIDTH, h: PLAYER_HEIGHT,
        vx: 0, vy: 0, onGround: true, facing: 1,
        anim: 'idle', frame: 0, shootRow: 0,
        frameTimer: 0, frameDuration: 0.15,
        totalFrames: 4, totalRows: 1,
        keys: {}, isShooting: false,
        shootTimer: 0, shootDuration: 0.25,
        isHurting: false, isDead: false, isInfected: false,
        currentWeapon: 'M', weapons: ['M'], weaponIndex: 0,
        shootCooldown: 0,
        hp: 100, maxHp: 100,
        invincibleTimer: 0,
        lives: 3,
        bombCount: 0,
        canJump: true
    };

    // THÊM DÒNG NÀY
    player = extendPlayerWithGesture(player);   

    return player;
}

function setPlayerAnim(player, name, sf, sr, animConfig, shieldActive, powerUpActive, setAnimCallback) {
    if (player.isInfected && name !== 'death' && name !== 'idle_infected' && name !== 'infected' && name !== 'run_infected') return;
    if (player.isDead && name !== 'idle' && name !== 'idle_infected') return;

    let fullSpriteKey = name;

    if (player.isInfected && name !== 'death' && name !== 'idle_infected' && name !== 'infected' && name !== 'run_infected') {
        if (name === 'run') fullSpriteKey = 'run_infected';
        else if (name === 'idle') fullSpriteKey = 'idle_infected';
    } else if (shieldActive && powerUpActive) {
        if (name === 'shoot') {
            if (sr === 1) fullSpriteKey = 'both_shoot_up';
            else if (sr === 2) fullSpriteKey = 'both_shoot_down';
            else fullSpriteKey = 'both_shoot_straight';
        } else {
            fullSpriteKey = 'both_' + name;
        }
    } else if (shieldActive) {
        if (name === 'shoot') {
            if (sr === 1) fullSpriteKey = 'shield_shoot_up';
            else if (sr === 2) fullSpriteKey = 'shield_shoot_down';
            else fullSpriteKey = 'shield_shoot_straight';
        } else {
            fullSpriteKey = 'shield_' + name;
        }
    } else if (powerUpActive) {
        if (name === 'shoot') {
            if (sr === 1) fullSpriteKey = 'powerup_shoot_up';
            else if (sr === 2) fullSpriteKey = 'powerup_shoot_down';
            else fullSpriteKey = 'powerup_shoot_straight';
        } else {
            fullSpriteKey = 'powerup_' + name;
        }
    } else if (name === 'shoot') {
        if (sr === 1) fullSpriteKey = 'shoot_up';
        else if (sr === 2) fullSpriteKey = 'shoot_down';
    }

    let cfg = animConfig[fullSpriteKey];
    if (!cfg) {
        cfg = animConfig[name] || { frames: 4, rows: 1, speed: 0.15, loop: true };
    }

    player.anim = name;
    player.frame = sf !== undefined ? sf : 0;
    player.shootRow = sr !== undefined ? sr : 0;
    player.frameTimer = 0;
    player.totalFrames = cfg.frames;
    player.totalRows = cfg.rows;
    player.frameDuration = cfg.speed;

    if (name === 'shoot') player.shootTimer = player.shootDuration;
    if (name === 'death') {
        player.isDead = true;
        player.vy = -4;
        player.onGround = false;
    }
    if (name === 'hurt' && !player.isInfected) {
        player.isHurting = true;
        setTimeout(() => {
            if (player.anim === 'hurt') {
                setAnimCallback(player.isInfected ? 'idle_infected' : 'idle', 0, 0);
            }
        }, 400);
    }
    if (name === 'infected') {
        player.isInfected = true;
        setTimeout(() => {
            if (player.isInfected && player.anim === 'infected') {
                setAnimCallback('idle_infected', 0, 0);
            }
        }, cfg.frames * cfg.speed * 1000);
    }
    if (name === 'idle_infected') player.isInfected = true;
    if (name !== 'death' && name !== 'hurt' && name !== 'infected' && name !== 'idle_infected') {
        player.isDead = false;
        player.isHurting = false;
    }
}

function extendPlayerWithGesture(player) {
    player.gestureMoveDir = 0;
    player.gestureMoveActive = false;
    player.gestureAimAngle = 0;
    player.gestureShootRow = null;  // SỬA: null thay vì 0
    player.isJumpingFromGesture = false;
    player.gestureShootAngle = 0;
    player.lastLogMoveDir = 0;
    player.isShooting = false;  // THÊM DÒNG NÀY (nếu chưa có)
    return player;
}

function updatePlayer(player, dt, GROUND_Y, enemies, boss, items, spawnItemCallback, setAnimCallback, fireWeaponCallback, stageWidth) {
    if (player.shootCooldown > 0) player.shootCooldown -= dt;
    if (player.invincibleTimer > 0) player.invincibleTimer -= dt;

    // ==================== XỬ LÝ BẮN ====================
    if (player.isInfected && player.shootCooldown <= 0 && !player.isDead) {
        // Bắn tự động khi bị nhiễm
        player.shootCooldown = 0.5;
        player.shootRow = Math.floor(Math.random() * 3);
        setAnimCallback('shoot', 0, player.shootRow);
        fireWeaponCallback();
    } else {
        // ƯU TIÊN GESTURE SHOOT TRƯỚC
        let shouldShoot = false;
        let shootRow = 0;

        // Kiểm tra gesture bắn
        if (player.isShooting && player.shootCooldown <= 0 && !player.isDead) {
            shouldShoot = true;
            // Dùng gestureShootRow nếu có, nếu không thì dùng gestureShootAngle
            if (player.gestureShootRow !== undefined && player.gestureShootRow !== null) {
                shootRow = player.gestureShootRow;
            } else if (player.gestureShootAngle !== undefined) {
                if (player.gestureShootAngle < -15) {
                    shootRow = 1; // Up
                } else if (player.gestureShootAngle > 15) {
                    shootRow = 2; // Down
                } else {
                    shootRow = 0; // Straight
                }
            }
        }

        // Nếu không có gesture, kiểm tra keyboard (phím J)
        if (!shouldShoot && (player.keys['j'] || player.keys['J']) && player.shootCooldown <= 0 && !player.isDead) {
            shouldShoot = true;
            shootRow = player.shootRow; // Giữ nguyên shootRow hiện tại
        }

        // Thực hiện bắn
        if (shouldShoot) {
            player.shootRow = shootRow;
            setAnimCallback('shoot', 0, player.shootRow);
            fireWeaponCallback();
            player.shootCooldown = 0.2; // Cooldown để tránh bắn quá nhanh

            // Reset gesture shoot flags sau khi bắn (không reset ngay để tránh mất)
            // Sẽ reset trong frame tiếp theo
            setTimeout(() => {
                if (player) {
                    player.isShooting = false;
                    player.gestureShootRow = null;
                }
            }, 100);
        }
    }

    // ==================== XỬ LÝ CHẾT VÀ HỒI SINH ====================
    if (player.isDead) {
        player.vy += 0.4;
        player.y += player.vy;
        player.frameTimer += dt;
        if (player.frameTimer >= player.frameDuration) {
            player.frameTimer -= player.frameDuration;
            if (player.frame < player.totalFrames - 1) player.frame++;
        }
        if (player.y > GROUND_Y + 100) {
            if (player.lives > 0) {
                player.lives--;
                player.y = GROUND_Y - player.h;
                player.x = 200;
                player.vy = 0;
                player.onGround = true;
                player.isDead = false;
                player.hp = player.maxHp;
                player.invincibleTimer = 2.0;
                shieldActive = true;
                shieldTimer = 3.0;
                shieldFrame = 2;
                window.player = player;
                setAnimCallback('idle', 0, 0);
                updateHUD();
                console.log(`💚 Hồi sinh! Còn ${player.lives} mạng`);
            } else {
                isGameOver = true;
                const gameoverOverlay = document.getElementById('gameover-overlay');
                if (gameoverOverlay) gameoverOverlay.classList.add('active');
                const goScore = document.getElementById('go-score');
                if (goScore) goScore.textContent = `SCORE: ${gameScore}`;
                console.log('💀 GAME OVER - Hết mạng!');
            }
        }
        return;
    }

    // ==================== XỬ LÝ TRẠNG THÁI BẮN ====================
    if (player.anim === 'shoot') {
        player.shootTimer -= dt;
        player.frameTimer += dt;
        if (player.frameTimer >= player.frameDuration) {
            player.frameTimer -= player.frameDuration;
            player.frame = (player.frame + 1) % player.totalFrames;
        }
        if (player.shootTimer <= 0) {
            setAnimCallback(player.isInfected ? 'idle_infected' : 'idle', 0, 0);
        }
        if (!player.onGround) player.vy += 0.5;
        player.x += player.vx;
        player.y += player.vy;
        if (player.y + player.h >= GROUND_Y) {
            player.y = GROUND_Y - player.h;
            player.vy = 0;
            player.onGround = true;
        }
        return;
    }

    // ==================== XỬ LÝ TRẠNG THÁI BỊ THƯƠNG ====================
    if (player.anim === 'hurt') {
        player.frameTimer += dt;
        if (player.frameTimer >= player.frameDuration) {
            player.frameTimer -= player.frameDuration;
            if (player.frame < player.totalFrames - 1) player.frame++;
        }
        if (!player.onGround) player.vy += 0.5;
        player.x += player.vx;
        player.y += player.vy;
        if (player.y + player.h >= GROUND_Y) {
            player.y = GROUND_Y - player.h;
            player.vy = 0;
            player.onGround = true;
        }
        return;
    }

    // ==================== TRẠNG THÁI BÌNH THƯỜNG ====================
    const targetRunAnim = player.isInfected ? 'run_infected' : 'run';
    const targetIdleAnim = player.isInfected ? 'idle_infected' : 'idle';
    const speed = player.isInfected ? 3 : 5;
    let moveDir = 0;
    let isMoving = false;

    // THÊM LOG ĐỂ DEBUG
    console.log('🔍 Gesture state:', {
        gestureMoveActive: player.gestureMoveActive,
        gestureMoveDir: player.gestureMoveDir,
        keys_A: player.keys['a'],
        keys_ArrowLeft: player.keys['arrowleft'],
        keys_D: player.keys['d'],
        keys_ArrowRight: player.keys['arrowright']
    });

    // Ưu tiên gesture move (TỐI ƯU HÓA)
    if (player.gestureMoveActive && player.gestureMoveDir !== 0) {
        moveDir = player.gestureMoveDir;
        isMoving = true;

        // Debug log (chỉ log khi có thay đổi)
        if (player.lastLogMoveDir !== moveDir) {
            console.log(`🎮 Gesture moving: ${moveDir > 0 ? 'RIGHT' : 'LEFT'} speed: ${Math.abs(moveDir).toFixed(2)}`);
            player.lastLogMoveDir = moveDir;
        }
    }
    // Keyboard movement (nếu không có gesture)
    else {
        if (player.keys['a'] || player.keys['arrowleft']) {
            moveDir = -1;
            isMoving = true;
        } else if (player.keys['d'] || player.keys['arrowright']) {
            moveDir = 1;
            isMoving = true;
        }
    }

    // Apply movement
    player.vx = moveDir * (player.isInfected ? 3 : 5);
    if (moveDir !== 0) {
        player.facing = moveDir;
    }

    // Animation khi di chuyển
    if (isMoving && player.onGround && player.anim !== targetRunAnim && player.anim !== 'jump') {
        setAnimCallback(targetRunAnim, 0, 0);
    }


    //     console.log('🔍 Jump check:', {
    //     wantsJump: wantsJump,
    //     onGround: player.onGround,
    //     isJumpingFromGesture: player.isJumpingFromGesture,
    //     keys: player.keys
    // });

    // --- XỬ LÝ NHẢY (TỐI ƯU, KHÔNG DELAY) ---
    // Kiểm tra cả keyboard và gesture
    const wantsJump = (player.keys['w'] || player.keys['arrowup'] || player.keys[' ']) || player.isJumpingFromGesture === true;

    // Log để debug
    if (player.isJumpingFromGesture) {
        console.log('🔍 Jump requested from gesture, onGround:', player.onGround);
    }

    if (wantsJump && player.onGround && !player.isDead) {
        player.vy = -9;
        player.onGround = false;
        setAnimCallback('jump', 0, 0);
        // Reset ngay lập tức sau khi nhảy
        player.isJumpingFromGesture = false;
        if (typeof playPlayerJumpSound === 'function') playPlayerJumpSound();
        console.log('🦘 Jump executed! vy=', player.vy);
    }

    // --- ĐỨNG YÊN -> IDLE ---
    if (!isMoving && player.onGround && player.anim !== targetIdleAnim && player.anim !== 'jump' && player.anim !== 'infected') {
        setAnimCallback(targetIdleAnim, 0, 0);
    }

    // --- CẬP NHẬT FRAME ANIMATION ---
    player.frameTimer += dt;
    if (player.frameTimer >= player.frameDuration) {
        player.frameTimer -= player.frameDuration;
        if (player.anim === 'idle' || player.anim === 'idle_infected' ||
            player.anim === 'run' || player.anim === 'run_infected' ||
            player.anim === 'infected') {
            player.frame = (player.frame + 1) % player.totalFrames;
        } else if (player.anim === 'jump') {
            if (player.frame < player.totalFrames - 1) {
                player.frame++;
            }
        }
    }

    // --- TRỌNG LỰC ---
    if (!player.onGround) {
        player.vy += 0.5;
    }

    // --- CẬP NHẬT VỊ TRÍ ---
    player.x += player.vx;
    player.y += player.vy;

    // --- KIỂM TRA CHẠM ĐẤT ---
    if (player.y + player.h >= GROUND_Y) {
        player.y = GROUND_Y - player.h;
        player.vy = 0;
        if (!player.onGround) {
            player.onGround = true;
            if (player.anim === 'jump') {
                setAnimCallback(targetIdleAnim, 0, 0);
            }
        }
    }

    // --- GIỚI HẠN BIÊN ---
    if (player.x < 0) player.x = 0;
    if (player.x + player.w > stageWidth) player.x = stageWidth - player.w;

    // --- KIỂM TRA CHẾT ---
    if (player.hp <= 0 && !player.isDead) {
        setAnimCallback('death', 0, 0);
    }
}