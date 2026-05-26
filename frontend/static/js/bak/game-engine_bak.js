/**
 * CONTRA: HỒNG THỦY KÝ SINH - Game Engine
 */

class GameState {
    constructor() {
        this.reset();
    }

    reset() {
        this.player = this.createPlayer();
        this.enemies = [];
        this.bullets = [];
        this.items = [];
        this.boss = null;
        this.bossProjectiles = [];
        this.platforms = [];
        this.mapElements = [];
        
        this.camera = { x: 0, y: 0, zoom: 1, shakeX: 0, shakeY: 0, shakeIntensity: 0, shakeDuration: 0 };
        
        this.stage = {
            backgroundKey: 'stage1',
            groundY: GROUND_Y,
            hazards: [],
            platforms: [],
            width: 3000,
            height: VH
        };
        
        this.effects = {
            glitch: { active: false, intensity: 0, duration: 0 },
            jumpscare: { active: false, timer: 0 },
            flash: { active: false, color: '#fff', alpha: 0, duration: 0 },
        };
        
        this.hud = {
            healthPercentage: 100,
            infectionPercentage: 0,
            currentWeapon: 'M',
            bombs: 0,
            lives: 3,
            score: 0,
            bossActive: false,
            bossName: '',
            bossHP: 100,
            bossPhase: 1,
            bossTotalPhases: 2,
            enemiesLeft: 10,
            stageNum: 1,
        };
        
        this.particleSystem = new ParticleSystem();
        this.gameTime = 0;
        this.paused = false;
        this.gameOver = false;
        this.victory = false;
        
        // Wave system
        this.enemiesPerStage = 10;
        this.enemiesKilled = 0;
        this.bossSpawned = false;
        this.wavesTriggered = [];
        this.stageWidth = 3000;
        this.playerCanMoveRight = true;
        
        // Boss system
        this.currentStageId = this.getCurrentStage();
        this.initStage(this.currentStageId);
    }

    getCurrentStage() {
        const params = new URLSearchParams(window.location.search);
        return parseInt(params.get('stage')) || 1;
    }

    initStage(stageId) {
        const cfg = STAGE_CONFIG[stageId];
        if (!cfg) return;
        
        this.stage.backgroundKey = cfg.background;
        this.stage.width = 3000;
        this.stage.platforms = cfg.platforms || [];
        this.stage.hazards = [];
        this.hud.stageNum = stageId;
        this.hud.enemiesLeft = this.enemiesPerStage;
        this.bossSpawned = false;
        this.enemiesKilled = 0;
        this.wavesTriggered = [];
        this.playerCanMoveRight = true;
        
        // Spawn map elements
        this.spawnMapElements(stageId);
    }

    spawnMapElements(stageId) {
        this.mapElements = [];
        const elements = {
            1: [
                { type: 'streetlamp', x: 200, y: GROUND_Y - 80, sprite: 'stage1_streetlamp_flicker', frames: 2 },
                { type: 'rubble', x: 600, y: GROUND_Y - 30, sprite: 'stage1_rubble_corpses', frames: 1 },
                { type: 'sewer', x: 1200, y: GROUND_Y - 40, sprite: 'stage1_sewer_entrance', frames: 1 },
                { type: 'streetlamp', x: 1800, y: GROUND_Y - 80, sprite: 'stage1_streetlamp_flicker', frames: 2 },
                { type: 'rubble', x: 2400, y: GROUND_Y - 30, sprite: 'stage1_rubble_corpses', frames: 1 },
            ],
            2: [
                { type: 'tank', x: 300, y: GROUND_Y - 80, sprite: 'stage2_glass_tank_fetus', frames: 1 },
                { type: 'pipe', x: 800, y: GROUND_Y - 50, sprite: 'stage2_blood_pipeline', frames: 2 },
                { type: 'broken_light', x: 1300, y: 30, sprite: 'stage2_broken_light', frames: 1 },
                { type: 'flesh_door', x: 2000, y: GROUND_Y - 64, sprite: 'stage2_flesh_door', frames: 2 },
            ],
            3: [
                { type: 'eye_tree', x: 400, y: GROUND_Y - 100, sprite: 'stage3_eye_tree', frames: 2 },
                { type: 'vent', x: 900, y: GROUND_Y - 40, sprite: 'stage3_clean_air_vent', frames: 2 },
                { type: 'quicksand', x: 1500, y: GROUND_Y - 16, sprite: 'stage3_quicksand', frames: 1 },
                { type: 'rock', x: 2100, y: 120, sprite: 'stage3_floating_rock', frames: 2 },
            ],
            4: [
                { type: 'conveyor', x: 500, y: GROUND_Y - 32, sprite: 'stage4_meat_conveyor', frames: 3 },
                { type: 'crusher', x: 1100, y: GROUND_Y - 60, sprite: 'stage4_crusher', frames: 2 },
                { type: 'welding', x: 1700, y: GROUND_Y - 40, sprite: 'stage4_welding_spark', frames: 2 },
                { type: 'skull_door', x: 2500, y: GROUND_Y - 64, sprite: 'stage4_skull_door', frames: 1 },
            ],
            5: [
                { type: 'flesh_wall', x: 300, y: 40, sprite: 'stage5_flesh_wall', frames: 3 },
                { type: 'face', x: 900, y: 60, sprite: 'stage5_trapped_face', frames: 2 },
                { type: 'blood_stream', x: 1500, y: GROUND_Y - 16, sprite: 'stage5_blood_stream', frames: 3 },
                { type: 'acid_pool', x: 2100, y: GROUND_Y - 12, sprite: 'stage5_acid_pool', frames: 2 },
                { type: 'womb_gate', x: 2700, y: GROUND_Y - 100, sprite: 'stage5_womb_entrance', frames: 1 },
            ],
        };

        const stageElements = elements[stageId] || elements[1];
        stageElements.forEach(el => {
            this.mapElements.push({
                ...el,
                animTimer: 0,
                animFrame: 0,
            });
        });
    }

    createPlayer() {
        return {
            x: 100, y: GROUND_Y - 48,
            w: 32, h: 48,
            vx: 0, vy: 0,
            onGround: true,
            facing: 1,
            anim: 'idle',
            animState: new AnimationState('player_idle'),
            shootRow: 0,
            isShooting: false,
            shootTimer: 0,
            shootDuration: 0.25,
            isHurting: false,
            isDead: false,
            isInfected: false,
            currentWeapon: 'M',
            weapons: ['M'],
            weaponIndex: 0,
            shootCooldown: 0,
            hp: 100,
            maxHp: 100,
            invincibleTimer: 0,
            barrierTimer: 0,
            keys: {},
        };
    }

    spawnEnemy(type, x, y) {
        const cfg = ENEMY_TYPES[type];
        if (!cfg) return null;

        const enemy = {
            id: Date.now() + Math.random(),
            type: type,
            name: cfg.name,
            x: x || this.player.x + 300 + Math.random() * 200,
            y: y || GROUND_Y - cfg.h,
            w: cfg.w, h: cfg.h,
            hp: cfg.hp, maxHp: cfg.hp,
            speed: cfg.speed,
            damage: cfg.damage,
            score: cfg.score,
            spriteKey: cfg.sprite,
            animState: new AnimationState(cfg.sprite),
            facingRight: false,
            alive: true,
            isAttacking: false,
            deathTimer: 0,
            deathDuration: 0.6,
            attackTimer: 0,
            attackCooldown: type === 'spider' ? 1.5 : (type === 'parasite' ? 1.0 : 2.0),
            hurtTimer: 0,
            vx: 0, vy: 0,
        };

        this.enemies.push(enemy);
        return enemy;
    }

    spawnBoss(bossType, x, y) {
        const cfg = BOSS_TYPES[bossType];
        if (!cfg) return null;

        this.boss = {
            id: Date.now(),
            name: cfg.name,
            type: bossType,
            x: x || this.stageWidth - 300,
            y: y || 30,
            w: cfg.w, h: cfg.h,
            hp: cfg.hp, maxHp: cfg.hp,
            spriteKey: cfg.sprite,
            animState: new AnimationState(cfg.sprite),
            alive: true,
            isAttacking: false,
            attackTimer: 0,
            attackCooldown: 2.0,
            attackPattern: 0,
            attackPatterns: cfg.attacks || [],
            moveDir: 1,
            moveSpeed: 1.0,
            weakPointActive: false,
            weakPointTimer: 2.0,
            weakPointX: 0, weakPointY: 0,
            weakPointW: 50, weakPointH: 50,
            phase: 1, maxPhase: 2,
            specialTimer: 0,
        };

        this.hud.bossActive = true;
        this.hud.bossName = cfg.name;
        this.hud.bossHP = 100;
        this.bossSpawned = true;
        this.showBossName();
        this.addCameraShake(8, 0.8);
        return this.boss;
    }

    spawnItem(x, y, type) {
        const symbol = type || ITEM_TYPES[Math.floor(Math.random() * ITEM_TYPES.length)];
        const item = {
            id: Date.now() + Math.random(),
            x: x, y: y,
            w: 24, h: 24,
            symbol: symbol,
            name: ITEM_NAMES[symbol] || '?',
            spriteKey: 'item_' + symbol.toLowerCase(),
            bobTimer: Math.random() * Math.PI * 2,
            bobAmp: symbol === 'C' ? 8 : 5,
            bobSpeed: 3.0,
            life: 15.0,
            glowPulse: 0,
            glowTimer: Math.random() * Math.PI * 2,
            collected: false,
        };
        this.items.push(item);
        return item;
    }

    fireWeapon() {
        const p = this.player;
        const wpn = WEAPONS[p.currentWeapon];
        if (!wpn || p.shootCooldown > 0) return;

        p.shootCooldown = wpn.fireRate;

        const gunX = p.facing === 1 ? p.x + p.w : p.x - 4;
        const gunY = p.y + 20;

        let aimX = p.facing, aimY = 0;
        if (p.shootRow === 1) aimY = -0.7;
        else if (p.shootRow === 2) aimY = 0.7;

        const len = Math.sqrt(aimX * aimX + aimY * aimY);
        aimX /= len; aimY /= len;

        const count = wpn.bulletsPerShot;
        const totalSpread = wpn.spread;

        for (let i = 0; i < count; i++) {
            let dirX = aimX, dirY = aimY;
            if (totalSpread > 0 && count > 1) {
                const angle = ((i / (count - 1)) - 0.5) * totalSpread * Math.PI / 180;
                const cos = Math.cos(angle), sin = Math.sin(angle);
                dirX = aimX * cos - aimY * sin;
                dirY = aimX * sin + aimY * cos;
            }

            this.bullets.push({
                x: gunX, y: gunY,
                vx: dirX * wpn.bulletSpeed,
                vy: dirY * wpn.bulletSpeed,
                w: wpn.bulletSize[0], h: wpn.bulletSize[1],
                color: wpn.bulletColor,
                damage: wpn.damage,
                weapon: p.currentWeapon,
                effectKey: wpn.effect || null,
                life: 2.0,
                trail: [],
                exploded: false,
                explosionTimer: 0,
            });
        }
    }

    collectItem(index) {
        const item = this.items[index];
        if (!item || item.collected) return;
        item.collected = true;

        const p = this.player;

        if (['M', 'S', 'L', 'F', 'X', 'R'].includes(item.symbol)) {
            this.giveWeapon(item.symbol);
        } else if (item.symbol === 'C') {
            p.isInfected = false;
            p.hp = Math.min(p.maxHp, p.hp + 30);
            this.hud.infectionPercentage = 0;
            this.particleSystem.emitHealGlow(p.x + p.w / 2, p.y + p.h / 2, 15);
            this.setPlayerAnim('idle');
        } else if (item.symbol === 'B') {
            p.barrierTimer = 10.0;
            this.particleSystem.emitBarrierSpark(p.x + p.w / 2, p.y + p.h / 2, 12);
        }

        this.items.splice(index, 1);
    }

    giveWeapon(symbol) {
        const p = this.player;
        if (!p.weapons.includes(symbol)) {
            if (p.weapons.length >= 2) {
                p.weapons[p.weaponIndex] = symbol;
            } else {
                p.weapons.push(symbol);
                p.weaponIndex = p.weapons.length - 1;
            }
        } else {
            p.weaponIndex = p.weapons.indexOf(symbol);
        }
        p.currentWeapon = p.weapons[p.weaponIndex];
        this.hud.currentWeapon = p.currentWeapon;
    }

    switchWeapon() {
        const p = this.player;
        if (p.weapons.length > 1) {
            p.weaponIndex = (p.weaponIndex + 1) % p.weapons.length;
            p.currentWeapon = p.weapons[p.weaponIndex];
            this.hud.currentWeapon = p.currentWeapon;
        }
    }

    setPlayerAnim(name) {
        const p = this.player;
        if (p.isInfected && !['death', 'idle_infected', 'infected', 'run_infected'].includes(name)) return;
        if (p.isDead && name !== 'idle' && name !== 'idle_infected') return;

        p.anim = name;

        let spriteKey = 'player_' + name;
        if (name === 'shoot') {
            if (p.shootRow === 1) spriteKey = 'player_shoot_up';
            else if (p.shootRow === 2) spriteKey = 'player_shoot_down';
            else spriteKey = 'player_shoot_straight';
        } else if (p.isInfected && name === 'idle') {
            spriteKey = 'player_idle_infected';
        } else if (p.isInfected && name === 'run') {
            spriteKey = 'player_run_infected';
        }

        p.animState = new AnimationState(spriteKey);

        if (name === 'shoot') p.shootTimer = p.shootDuration;
        if (name === 'death') { p.isDead = true; p.vy = -4; p.onGround = false; }
        if (name === 'hurt' && !p.isInfected) {
            p.isHurting = true;
            setTimeout(() => { if (p.anim === 'hurt') this.setPlayerAnim(p.isInfected ? 'idle_infected' : 'idle'); }, 400);
        }
        if (name === 'infected') {
            p.isInfected = true;
            setTimeout(() => { if (p.isInfected && p.anim === 'infected') this.setPlayerAnim('idle_infected'); }, 720);
        }
        if (name === 'idle_infected') p.isInfected = true;
        if (!['death', 'hurt', 'infected', 'idle_infected'].includes(name)) {
            p.isDead = false;
            p.isHurting = false;
        }
    }

    addCameraShake(intensity, duration) {
        this.camera.shakeIntensity = Math.max(this.camera.shakeIntensity, intensity);
        this.camera.shakeDuration = Math.max(this.camera.shakeDuration, duration);
    }

    triggerGlitch(intensity = 0.5, duration = 0.3) {
        this.effects.glitch.active = true;
        this.effects.glitch.intensity = intensity;
        this.effects.glitch.duration = duration;
    }

    triggerJumpscare(duration = 0.5) {
        this.effects.jumpscare.active = true;
        this.effects.jumpscare.timer = duration;
    }

    showBossName() {
        const display = document.getElementById('boss-name-display');
        const text = document.getElementById('boss-name-text');
        const bossHud = document.getElementById('boss-hud');
        if (display && text && this.boss) {
            text.textContent = '⚠ ' + this.boss.name + ' ⚠';
            display.classList.add('active');
            if (bossHud) bossHud.classList.add('active');
            setTimeout(() => display.classList.remove('active'), 3000);
        }
    }

    // ==================== BOSS ATTACK PATTERNS ====================
    bossAttack(boss) {
        if (!boss || !boss.alive) return;
        
        const pattern = boss.attackPattern;
        const stageId = this.currentStageId;
        
        switch (stageId) {
            case 1: this.boss1Attack(boss, pattern); break;
            case 2: this.boss2Attack(boss, pattern); break;
            case 3: this.boss3Attack(boss, pattern); break;
            case 4: this.boss4Attack(boss, pattern); break;
            case 5: this.boss5Attack(boss, pattern); break;
        }
        
        boss.attackPattern = (boss.attackPattern + 1) % boss.attackPatterns.length;
    }

    boss1Attack(boss, pattern) {
        switch (pattern) {
            case 0: // Spore shot
                this.bossProjectiles.push({
                    x: boss.x + boss.w / 2, y: boss.y + boss.h - 10,
                    vx: -3, vy: 2, w: 12, h: 12,
                    damage: 15, life: 3.0, spriteKey: 'boss1_spore_shot',
                });
                break;
            case 1: // Corpse chunk
                this.bossProjectiles.push({
                    x: boss.x + boss.w / 2, y: boss.y + boss.h - 10,
                    vx: -2, vy: 4, w: 16, h: 16,
                    damage: 20, life: 2.0, spriteKey: 'boss1_corpse_chunk',
                });
                break;
            case 2: // Tentacle sweep
                this.bossProjectiles.push({
                    x: boss.x, y: boss.y + 20,
                    vx: -4, vy: 0, w: 200, h: 30,
                    damage: 25, life: 1.0, spriteKey: 'boss1_tentacle_sweep',
                    isSweep: true,
                });
                break;
        }
    }

    boss2Attack(boss, pattern) {
        switch (pattern) {
            case 0: // Eye beam
                this.bossProjectiles.push({
                    x: boss.x + boss.w / 2, y: boss.y + boss.h / 2,
                    vx: -6, vy: 0, w: 80, h: 8,
                    damage: 20, life: 1.5, spriteKey: 'boss2_eye_beam',
                });
                break;
            case 1: // Parasite egg
                this.bossProjectiles.push({
                    x: boss.x + boss.w / 2, y: boss.y + boss.h - 10,
                    vx: -2, vy: -2, w: 14, h: 14,
                    damage: 10, life: 3.0, spriteKey: 'boss2_parasite_egg',
                    hatches: true,
                });
                break;
            case 2: // Shockwave
                this.addCameraShake(6, 0.5);
                this.bossProjectiles.push({
                    x: boss.x, y: GROUND_Y - 10,
                    vx: -3, vy: 0, w: 30, h: 10,
                    damage: 15, life: 2.0, spriteKey: 'boss2_shockwave',
                    groundHugging: true,
                });
                break;
        }
    }

    boss3Attack(boss, pattern) {
        switch (pattern) {
            case 0: // Acid blob
                this.bossProjectiles.push({
                    x: boss.x + boss.w / 2, y: boss.y + boss.h / 2,
                    vx: -2, vy: -3, w: 30, h: 20,
                    damage: 15, life: 2.5, spriteKey: 'boss3_acid_blob',
                    bouncy: true,
                });
                break;
            case 1: // Toxic pool
                const poolX = this.player.x;
                this.bossProjectiles.push({
                    x: poolX - 30, y: GROUND_Y - 10,
                    vx: 0, vy: 0, w: 60, h: 10,
                    damage: 10, life: 4.0, spriteKey: 'boss3_toxic_pool',
                    isStatic: true,
                });
                break;
            case 2: // Screen bugs
                this.triggerJumpscare(0.8);
                this.triggerGlitch(0.4, 0.8);
                break;
        }
    }

    boss4Attack(boss, pattern) {
        switch (pattern) {
            case 0: // Bone projectile
                this.bossProjectiles.push({
                    x: boss.x + 20, y: boss.y + boss.h / 2,
                    vx: -4, vy: -2, w: 10, h: 20,
                    damage: 18, life: 2.0, spriteKey: 'boss4_bone_projectile',
                });
                break;
            case 1: // Blood spray
                this.bossProjectiles.push({
                    x: boss.x + boss.w / 2, y: boss.y + boss.h - 10,
                    vx: -1, vy: 1, w: 40, h: 30,
                    damage: 12, life: 1.5, spriteKey: 'boss4_blood_spray',
                    spreadsDown: true,
                });
                break;
            case 2: // Hand slam
                this.addCameraShake(12, 0.6);
                this.bossProjectiles.push({
                    x: this.player.x - 40, y: 0,
                    vx: 0, vy: 8, w: 80, h: 40,
                    damage: 30, life: 0.8, spriteKey: 'boss4_crush_zone',
                    isCrush: true,
                });
                break;
        }
    }

    boss5Attack(boss, pattern) {
        switch (pattern) {
            case 0: // Blood pulse
                this.bossProjectiles.push({
                    x: boss.x + boss.w / 2, y: boss.y + boss.h / 2,
                    vx: -3, vy: 0, w: 100, h: 20,
                    damage: 20, life: 2.0, spriteKey: 'boss5_blood_pulse',
                    pulsing: true,
                });
                break;
            case 1: // Mirror clone
                this.spawnEnemy('soldier', boss.x - 100, GROUND_Y - 32);
                break;
            case 2: // Parasite fetus
                this.bossProjectiles.push({
                    x: boss.x + boss.w / 2, y: boss.y + boss.h / 2,
                    vx: -2, vy: -2, w: 16, h: 16,
                    damage: 15, life: 4.0, spriteKey: 'boss5_parasite_fetus',
                    homing: true,
                });
                break;
            case 3: // Giant eye (fake death)
                this.triggerJumpscare(1.5);
                this.triggerGlitch(0.8, 1.5);
                break;
        }
    }

    // ==================== UPDATE ====================
    update(dt) {
        if (this.paused || this.gameOver || this.victory) return;

        this.gameTime += dt;
        this.updatePlayer(dt);
        this.updateEnemies(dt);
        this.updateBullets(dt);
        this.updateBossProjectiles(dt);
        this.updateItems(dt);
        this.updateBoss(dt);
        this.updateMapElements(dt);
        this.checkBossSpawn();
        this.spawnWaveIfNeeded();
        this.updateEffects(dt);
        this.updateCamera(dt);
        this.updateHUD();
        this.particleSystem.update(dt);
    }

    updatePlayer(dt) {
        const p = this.player;
        if (p.shootCooldown > 0) p.shootCooldown -= dt;
        if (p.invincibleTimer > 0) p.invincibleTimer -= dt;
        if (p.barrierTimer > 0) p.barrierTimer -= dt;

        // Auto shoot when infected
        if (p.isInfected && p.shootCooldown <= 0 && !p.isDead) {
            p.shootCooldown = 0.5;
            p.shootRow = Math.floor(Math.random() * 3);
            this.setPlayerAnim('shoot');
            this.fireWeapon();
        }

        // Death
        if (p.isDead) {
            p.vy += 0.4; p.y += p.vy;
            p.animState.update(dt);
            if (p.y > GROUND_Y + 100) {
                p.y = GROUND_Y - p.h; p.vy = 0; p.onGround = true;
                p.isDead = false; p.hp = p.maxHp;
                this.setPlayerAnim('idle');
            }
            return;
        }

        // Shoot state
        if (p.anim === 'shoot') {
            p.shootTimer -= dt;
            p.animState.update(dt);
            if (p.shootTimer <= 0) this.setPlayerAnim(p.isInfected ? 'idle_infected' : 'idle');
            if (!p.onGround) p.vy += 0.5;
            p.x += p.vx; p.y += p.vy;
            this.clampPlayer();
            return;
        }

        // Hurt state
        if (p.anim === 'hurt') {
            p.animState.update(dt);
            if (!p.onGround) p.vy += 0.5;
            p.x += p.vx; p.y += p.vy;
            this.clampPlayer();
            return;
        }

        // Normal movement
        p.vx = 0;

        if ((p.keys['w'] || p.keys['arrowup'] || p.keys[' ']) && p.onGround) {
            p.vy = -7;
            p.onGround = false;
            this.setPlayerAnim('jump');
        }

        const speed = p.isInfected ? 1.2 : 2.5;
        const targetRunAnim = p.isInfected ? 'run_infected' : 'run';
        const targetIdleAnim = p.isInfected ? 'idle_infected' : 'idle';
        let isMoving = false;

        if (p.keys['a'] || p.keys['arrowleft']) {
            p.vx = -speed; p.facing = -1; isMoving = true;
            if (p.onGround && p.anim !== targetRunAnim && p.anim !== 'jump') this.setPlayerAnim(targetRunAnim);
        } else if (p.keys['d'] || p.keys['arrowright']) {
            // Don't move right if boss room is locked
            if (this.bossSpawned && p.x > this.stageWidth - 400 && !this.playerCanMoveRight) {
                p.vx = 0;
            } else {
                p.vx = speed; p.facing = 1; isMoving = true;
                if (p.onGround && p.anim !== targetRunAnim && p.anim !== 'jump') this.setPlayerAnim(targetRunAnim);
            }
        }

        if (!isMoving && p.onGround && p.anim !== targetIdleAnim && p.anim !== 'jump' && p.anim !== 'infected') {
            this.setPlayerAnim(targetIdleAnim);
        }

        p.animState.update(dt);

        if (!p.onGround) p.vy += 0.5;
        p.x += p.vx; p.y += p.vy;

        this.clampPlayer();

        if (p.hp <= 0 && !p.isDead) {
            this.setPlayerAnim('death');
            this.gameOver = true;
        }
    }

    clampPlayer() {
        const p = this.player;
        
        // Platform collision
        let onPlatform = false;
        for (const plat of this.stage.platforms) {
            if (p.vy >= 0 &&
                p.x + p.w > plat.x && p.x < plat.x + plat.w &&
                p.y + p.h >= plat.y && p.y + p.h - p.vy <= plat.y + 5) {
                p.y = plat.y - p.h;
                p.vy = 0;
                p.onGround = true;
                onPlatform = true;
                break;
            }
        }
        
        // Ground collision
        if (!onPlatform && p.y + p.h >= GROUND_Y) {
            p.y = GROUND_Y - p.h;
            p.vy = 0;
            if (!p.onGround) {
                p.onGround = true;
                if (p.anim === 'jump') {
                    this.setPlayerAnim(p.isInfected ? 'idle_infected' : 'idle');
                }
            }
        } else if (!onPlatform) {
            p.onGround = false;
        }
        
        // Horizontal bounds
        if (p.x < 0) p.x = 0;
        if (p.x + p.w > this.stage.width) p.x = this.stage.width - p.w;
        
        // Camera follow
        this.camera.x = Math.max(0, p.x - VW / 2);
        this.camera.x = Math.min(this.camera.x, this.stage.width - VW);
    }

    updateEnemies(dt) {
        for (const e of this.enemies) {
            if (!e.alive) {
                e.deathTimer -= dt;
                if (e.deathTimer <= 0) {
                    this.spawnItem(e.x + e.w / 2, e.y, null);
                    this.particleSystem.emitBloodSpray(e.x + e.w / 2, e.y + e.h / 2);
                    this.enemiesKilled++;
                    this.hud.enemiesLeft = Math.max(0, this.enemiesPerStage - this.enemiesKilled);
                    this.hud.score += e.score;
                    e.removeMe = true;
                }
                continue;
            }

            e.animState.update(dt);
            if (e.hurtTimer > 0) e.hurtTimer -= dt;

            const dx = this.player.x - e.x;
            const dy = this.player.y - e.y;
            const dist = Math.sqrt(dx * dx + dy * dy);

            if (dist > 30 && e.type !== 'whisperer') {
                e.facingRight = dx > 0;
                e.x += (dx / dist) * e.speed;
                if (e.type === 'parasite') e.y += (dy / dist) * e.speed * 0.7;
            }

            e.attackTimer -= dt;
            if (dist < 40 && e.attackTimer <= 0 && this.player.invincibleTimer <= 0 && this.player.barrierTimer <= 0 && e.type !== 'whisperer') {
                this.player.hp -= e.damage;
                this.player.invincibleTimer = 1.0;
                if (!this.player.isInfected) this.setPlayerAnim('hurt');
                e.attackTimer = e.attackCooldown;
                e.isAttacking = true;
                setTimeout(() => { if (e.alive) e.isAttacking = false; }, 400);
            }

            if (e.type === 'whisperer' && dist < 120 && e.attackTimer <= 0 && !this.player.isInfected) {
                this.player.isInfected = true;
                this.setPlayerAnim('infected');
                this.hud.infectionPercentage = 30;
                e.attackTimer = 4.0;
                this.triggerGlitch(0.3, 0.5);
            }

            if (e.y + e.h >= GROUND_Y) e.y = GROUND_Y - e.h;
            if (e.x < 10) e.x = 10;
            if (e.x + e.w > this.stage.width - 10) e.x = this.stage.width - 10 - e.w;
        }

        this.enemies = this.enemies.filter(e => !e.removeMe);
    }

    updateBullets(dt) {
        for (let i = this.bullets.length - 1; i >= 0; i--) {
            const b = this.bullets[i];
            b.x += b.vx; b.y += b.vy;
            b.life -= dt;

            b.trail.push({ x: b.x, y: b.y, life: 0.15 });
            b.trail = b.trail.filter(t => { t.life -= dt; return t.life > 0; });

            if (b.weapon === 'F' || b.weapon === 'X') b.vy += 90 * dt;
            if (b.weapon === 'X' && b.y >= GROUND_Y - 10 && !b.exploded) {
                b.exploded = true; b.explosionTimer = 0.8;
                b.vx = 0; b.vy = 0; b.w = 60; b.h = 60;
                this.addCameraShake(5, 0.3);
            }
            if (b.exploded) {
                b.explosionTimer -= dt;
                if (b.explosionTimer <= 0) { this.bullets.splice(i, 1); continue; }
            }
            if (b.life <= 0 || b.x < -50 || b.x > this.stage.width + 50 || b.y < -50 || b.y > VH + 50) {
                this.bullets.splice(i, 1); continue;
            }

            let hit = false;
            for (const e of this.enemies) {
                if (!e.alive) continue;
                if (b.x > e.x && b.x < e.x + e.w && b.y > e.y && b.y < e.y + e.h) {
                    e.hp -= b.damage; e.hurtTimer = 0.15;
                    if (!b.exploded) hit = true;
                    if (e.hp <= 0) {
                        e.alive = false;
                        e.deathTimer = e.deathDuration;
                    }
                    break;
                }
            }
            if (hit) { this.bullets.splice(i, 1); continue; }

            if (this.boss && this.boss.alive) {
                const boss = this.boss;
                if (b.x > boss.x && b.x < boss.x + boss.w && b.y > boss.y && b.y < boss.y + boss.h) {
                    let dmg = b.damage;
                    if (boss.weakPointActive &&
                        b.x > boss.weakPointX && b.x < boss.weakPointX + boss.weakPointW &&
                        b.y > boss.weakPointY && b.y < boss.weakPointY + boss.weakPointH) {
                        dmg *= 2;
                    }
                    boss.hp -= dmg;
                    if (!b.exploded) { this.bullets.splice(i, 1); continue; }
                    if (boss.hp <= 0) {
                        boss.alive = false;
                        this.hud.bossActive = false;
                        this.addCameraShake(12, 1.5);
                        this.particleSystem.emitExplosion(boss.x + boss.w / 2, boss.y + boss.h / 2, 60);
                        this.victory = true;
                    }
                }
            }
        }
    }

    updateBossProjectiles(dt) {
        for (let i = this.bossProjectiles.length - 1; i >= 0; i--) {
            const bp = this.bossProjectiles[i];
            bp.x += bp.vx; bp.y += bp.vy;
            bp.life -= dt;

            if (bp.bouncy) {
                if (bp.y + bp.h / 2 >= GROUND_Y) { bp.vy = -Math.abs(bp.vy) * 0.7; bp.y = GROUND_Y - bp.h / 2; }
            }
            if (bp.groundHugging) bp.y = GROUND_Y - bp.h;
            if (bp.homing) {
                const dx = this.player.x - bp.x;
                const dy = this.player.y - bp.y;
                const dist = Math.sqrt(dx * dx + dy * dy) || 1;
                bp.vx += (dx / dist) * 30 * dt;
                bp.vy += (dy / dist) * 30 * dt;
            }

            if (bp.life <= 0 || bp.x < -100 || bp.x > this.stageWidth + 100) {
                if (bp.hatches) this.spawnEnemy('parasite', bp.x, GROUND_Y - 16);
                this.bossProjectiles.splice(i, 1); continue;
            }

            if (this.player.invincibleTimer <= 0 && this.player.barrierTimer <= 0) {
                const pw = this.player.w, ph = this.player.h;
                if (bp.x + bp.w > this.player.x && bp.x < this.player.x + pw &&
                    bp.y + bp.h > this.player.y && bp.y < this.player.y + ph) {
                    this.player.hp -= bp.damage;
                    this.player.invincibleTimer = 0.8;
                    if (!this.player.isInfected) this.setPlayerAnim('hurt');
                    this.bossProjectiles.splice(i, 1);
                }
            }
        }
    }

    updateItems(dt) {
        for (const item of this.items) {
            item.bobTimer += dt * item.bobSpeed;
            item.glowTimer += dt * 3;
            item.glowPulse = (Math.sin(item.glowTimer) + 1) / 2;
            item.life -= dt;
        }
        for (let i = this.items.length - 1; i >= 0; i--) {
            if (this.items[i].life <= 0 && !this.items[i].collected) this.items.splice(i, 1);
        }
        const px = this.player.x + this.player.w / 2;
        const py = this.player.y + this.player.h / 2;
        for (let i = this.items.length - 1; i >= 0; i--) {
            if (this.items[i].collected) continue;
            const ix = this.items[i].x;
            const iy = this.items[i].y + Math.sin(this.items[i].bobTimer) * this.items[i].bobAmp;
            if (Math.sqrt((px - ix) ** 2 + (py - iy) ** 2) <= 35) this.collectItem(i);
        }
    }

    updateBoss(dt) {
        const boss = this.boss;
        if (!boss) return;
        if (!boss.alive) {
            this.bossProjectiles = [];
            this.hud.bossActive = false;
            this.boss = null;
            return;
        }

        boss.x += boss.moveDir * boss.moveSpeed;
        if (boss.x > this.stageWidth - boss.w - 50) boss.moveDir = -1;
        if (boss.x < this.stageWidth - 400) boss.moveDir = 1;

        boss.weakPointTimer -= dt;
        if (boss.weakPointTimer <= 0 && !boss.weakPointActive) {
            boss.weakPointActive = true;
            boss.weakPointTimer = 2.5;
            boss.weakPointX = boss.x + boss.w / 2 - boss.weakPointW / 2;
            boss.weakPointY = boss.y + boss.h / 2 - boss.weakPointH / 2;
        } else if (boss.weakPointTimer <= 0 && boss.weakPointActive) {
            boss.weakPointActive = false;
            boss.weakPointTimer = 3.0;
        }

        boss.attackTimer -= dt;
        if (boss.attackTimer <= 0) {
            boss.attackTimer = boss.attackCooldown;
            boss.isAttacking = true;
            this.bossAttack(boss);
            setTimeout(() => { if (boss && boss.alive) boss.isAttacking = false; }, 800);
        }

        if (boss.hp <= boss.maxHp * 0.5 && boss.phase < boss.maxPhase) {
            boss.phase++;
            this.hud.bossPhase = boss.phase;
            boss.attackCooldown *= 0.7;
            boss.moveSpeed *= 1.3;
        }

        boss.animState.update(dt);
        this.hud.bossHP = Math.max(0, (boss.hp / boss.maxHp) * 100);
    }

    updateMapElements(dt) {
        for (const el of this.mapElements) {
            if (el.frames > 1) {
                el.animTimer += dt;
                if (el.animTimer > 0.5) {
                    el.animTimer = 0;
                    el.animFrame = (el.animFrame + 1) % el.frames;
                }
            }
        }
    }

    checkBossSpawn() {
        if (!this.bossSpawned && this.enemiesKilled >= this.enemiesPerStage) {
            const bossTypes = ['boss1', 'boss2', 'boss3', 'boss4', 'boss5'];
            const bossType = bossTypes[this.currentStageId - 1] || 'boss1';
            this.spawnBoss(bossType, this.stageWidth - 300, 30);
            this.playerCanMoveRight = false;
        }
    }

    spawnWaveIfNeeded() {
        const stageCfg = STAGE_CONFIG[this.currentStageId];
        if (!stageCfg) return;
        const enemies = stageCfg.enemies || ['soldier'];
        const triggerPoints = [400, 800, 1300, 1800, 2300];

        for (const point of triggerPoints) {
            if (this.player.x > point && !this.wavesTriggered.includes(point)) {
                this.wavesTriggered.push(point);
                const type1 = enemies[Math.floor(Math.random() * enemies.length)];
                const type2 = enemies[Math.floor(Math.random() * enemies.length)];
                this.spawnEnemy(type1, point, GROUND_Y - 32);
                this.spawnEnemy(type2, point + 80, GROUND_Y - 32);
            }
        }
    }

    updateEffects(dt) {
        if (this.effects.glitch.active) {
            this.effects.glitch.duration -= dt;
            if (this.effects.glitch.duration <= 0) {
                this.effects.glitch.active = false;
                this.effects.glitch.intensity = 0;
            }
        }
        if (this.effects.jumpscare.active) {
            this.effects.jumpscare.timer -= dt;
            if (this.effects.jumpscare.timer <= 0) this.effects.jumpscare.active = false;
        }
    }

    updateCamera(dt) {
        if (this.camera.shakeDuration > 0) {
            this.camera.shakeDuration -= dt;
            this.camera.shakeX = (Math.random() - 0.5) * this.camera.shakeIntensity * 2;
            this.camera.shakeY = (Math.random() - 0.5) * this.camera.shakeIntensity * 2;
        } else {
            this.camera.shakeX = 0; this.camera.shakeY = 0; this.camera.shakeIntensity = 0;
        }
    }

    updateHUD() {
    if (!this.player) return;
    
    this.hud.healthPercentage = Math.max(0, Math.min(100, (this.player.hp / this.player.maxHp) * 100));
    
    if (this.player.isInfected) {
        this.hud.infectionPercentage = Math.min(100, this.hud.infectionPercentage + 0.1);
    } else {
        this.hud.infectionPercentage = Math.max(0, this.hud.infectionPercentage - 0.05);
    }
    
    if (this.hud.score !== undefined) {
        this.hud.score = Math.floor(this.hud.score);
    }
    
    this.hud.enemiesLeft = Math.max(0, this.enemiesPerStage - this.enemiesKilled);
    
    this.hud.currentWeapon = this.player.currentWeapon;
}
}

window.GameState = GameState;