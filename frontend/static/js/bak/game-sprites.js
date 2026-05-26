/**
 * CONTRA: HỒNG THỦY KÝ SINH - Sprite Management
 */

const IMAGE_LIST = {
    // ==================== PLAYER ====================
    player_idle: '/static/assets/sprites/player/player_idle.png',
    player_run: '/static/assets/sprites/player/player_run.png',
    player_jump: '/static/assets/sprites/player/player_jump.png',
    player_shoot_straight: '/static/assets/sprites/player/player_shoot_straight.png',
    player_shoot_up: '/static/assets/sprites/player/player_shoot_up.png',
    player_shoot_down: '/static/assets/sprites/player/player_shoot_down.png',
    player_hurt: '/static/assets/sprites/player/player_hurt.png',
    player_death: '/static/assets/sprites/player/player_death.png',
    player_infected: '/static/assets/sprites/player/player_infected.png',
    player_idle_infected: '/static/assets/sprites/player/player_idle_infected.png',
    player_run_infected: '/static/assets/sprites/player/player_run_infected.png',

    // ==================== ENEMIES ====================
    enemy_soldier: '/static/assets/sprites/enemies/soldier.png',
    enemy_zombie: '/static/assets/sprites/enemies/zombie.png',
    enemy_spider: '/static/assets/sprites/enemies/spider_bot.png',
    enemy_whisperer: '/static/assets/sprites/enemies/whisperer.png',
    enemy_parasite_bug: '/static/assets/sprites/enemies/parasite_bug.png',

    // ==================== BOSSES ====================
    boss1: '/static/assets/sprites/bosses/boss1_heli.png',
    boss1_spore_shot: '/static/assets/sprites/bosses/boss1_spore_shot.png',
    boss1_corpse_chunk: '/static/assets/sprites/bosses/boss1_corpse_chunk.png',
    boss1_tentacle_sweep: '/static/assets/sprites/bosses/boss1_tentacle_sweep.png',
    
    boss2: '/static/assets/sprites/bosses/boss2_spider_tank.png',
    boss2_eye_beam: '/static/assets/sprites/bosses/boss2_eye_beam.png',
    boss2_parasite_egg: '/static/assets/sprites/bosses/boss2_parasite_egg.png',
    boss2_shockwave: '/static/assets/sprites/bosses/boss2_shockwave.png',
    
    boss3: '/static/assets/sprites/bosses/boss3_flesh_mass.png',
    boss3_acid_blob: '/static/assets/sprites/bosses/boss3_acid_blob.png',
    boss3_toxic_pool: '/static/assets/sprites/bosses/boss3_toxic_pool.png',
    boss3_screen_bugs: '/static/assets/sprites/bosses/boss3_screen_bugs.png',
    
    boss4: '/static/assets/sprites/bosses/boss4_twin_crushers.png',
    boss4_bone_projectile: '/static/assets/sprites/bosses/boss4_bone_projectile.png',
    boss4_blood_spray: '/static/assets/sprites/bosses/boss4_blood_spray.png',
    boss4_crush_zone: '/static/assets/sprites/bosses/boss4_crush_zone.png',
    
    boss5: '/static/assets/sprites/bosses/boss5_hive_heart.png',
    boss5_blood_pulse: '/static/assets/sprites/bosses/boss5_blood_pulse.png',
    boss5_mirror_clone: '/static/assets/sprites/bosses/boss5_mirror_clone.png',
    boss5_parasite_fetus: '/static/assets/sprites/bosses/boss5_parasite_fetus.png',
    boss5_giant_eye: '/static/assets/sprites/bosses/boss5_giant_eye.png',

    // ==================== ITEMS ====================
    item_m: '/static/assets/sprites/items/item_m.png',
    item_s: '/static/assets/sprites/items/item_s.png',
    item_l: '/static/assets/sprites/items/item_l.png',
    item_f: '/static/assets/sprites/items/item_f.png',
    item_x: '/static/assets/sprites/items/item_x.png',
    item_r: '/static/assets/sprites/items/item_r.png',
    item_b: '/static/assets/sprites/items/item_b.png',
    item_c: '/static/assets/sprites/items/item_c.png',

    // ==================== EFFECTS ====================
    effect_barrier_shield: '/static/assets/sprites/effects/effect_barrier_shield.png',
    effect_cure_heal: '/static/assets/sprites/effects/effect_cure_heal.png',
    effect_flame_spiral: '/static/assets/sprites/effects/effect_flame_spiral.png',
    effect_laser_beam: '/static/assets/sprites/effects/effect_laser_beam.png',
    effect_machinegun_flash: '/static/assets/sprites/effects/effect_machinegun_flash.png',
    effect_rapidfire_boost: '/static/assets/sprites/effects/effect_rapidfire_boost.png',
    effect_spread_pattern: '/static/assets/sprites/effects/effect_spread_pattern.png',
    effect_bomb_explosion: '/static/assets/sprites/effects/effect_bomb_explosion.png',
    effect_blood_particle: '/static/assets/sprites/effects/blood_particle.png',
    effect_explosion: '/static/assets/sprites/effects/explosion.png',
    effect_glitch_scanline: '/static/assets/sprites/effects/glitch_scanline.png',
    effect_parasite_bug_overlay: '/static/assets/sprites/effects/parasite_bug_overlay.png',

    // ==================== BULLETS ====================
    bullet_mg: '/static/assets/sprites/effects/bullet_mg.png',
    bullet_spread: '/static/assets/sprites/effects/bullet_spread.png',
    bullet_laser: '/static/assets/sprites/effects/bullet_laser.png',
    bullet_flame: '/static/assets/sprites/effects/bullet_flame.png',
    bullet_bomb: '/static/assets/sprites/effects/bullet_bomb.png',

    // ==================== BACKGROUNDS ====================
    stage1: '/static/assets/backgrounds/stage1_city.png',
    stage2: '/static/assets/backgrounds/stage2_lab.png',
    stage3: '/static/assets/backgrounds/stage3_swamp.png',
    stage4: '/static/assets/backgrounds/stage4_factory.png',
    stage5: '/static/assets/backgrounds/stage5_hive.png',

    // ==================== MAP ELEMENTS - STAGE 1 ====================
    stage1_platform_ruins: '/static/assets/backgrounds/stage1_platform_ruins.png',
    stage1_sewer_entrance: '/static/assets/backgrounds/stage1_sewer_entrance.png',
    stage1_streetlamp_flicker: '/static/assets/backgrounds/stage1_streetlamp_flicker.png',
    stage1_rubble_corpses: '/static/assets/backgrounds/stage1_rubble_corpses.png',

    // ==================== MAP ELEMENTS - STAGE 2 ====================
    stage2_glass_tank_fetus: '/static/assets/backgrounds/stage2_glass_tank_fetus.png',
    stage2_blood_pipeline: '/static/assets/backgrounds/stage2_blood_pipeline.png',
    stage2_broken_light: '/static/assets/backgrounds/stage2_broken_light.png',
    stage2_flesh_door: '/static/assets/backgrounds/stage2_flesh_door.png',

    // ==================== MAP ELEMENTS - STAGE 3 ====================
    stage3_eye_tree: '/static/assets/backgrounds/stage3_eye_tree.png',
    stage3_clean_air_vent: '/static/assets/backgrounds/stage3_clean_air_vent.png',
    stage3_quicksand: '/static/assets/backgrounds/stage3_quicksand.png',
    stage3_floating_rock: '/static/assets/backgrounds/stage3_floating_rock.png',

    // ==================== MAP ELEMENTS - STAGE 4 ====================
    stage4_meat_conveyor: '/static/assets/backgrounds/stage4_meat_conveyor.png',
    stage4_crusher: '/static/assets/backgrounds/stage4_crusher.png',
    stage4_welding_spark: '/static/assets/backgrounds/stage4_welding_spark.png',
    stage4_skull_door: '/static/assets/backgrounds/stage4_skull_door.png',

    // ==================== MAP ELEMENTS - STAGE 5 ====================
    stage5_flesh_wall: '/static/assets/backgrounds/stage5_flesh_wall.png',
    stage5_trapped_face: '/static/assets/backgrounds/stage5_trapped_face.png',
    stage5_blood_stream: '/static/assets/backgrounds/stage5_blood_stream.png',
    stage5_acid_pool: '/static/assets/backgrounds/stage5_acid_pool.png',
    stage5_womb_entrance: '/static/assets/backgrounds/stage5_womb_entrance.png',

    // ==================== UI ====================
    ui_logo: '/static/assets/ui/logo.png',
    ui_loading_bg: '/static/assets/ui/loading_screen.png',
    ui_hand_guide: '/static/assets/ui/hand_guide_overlay.png',
    ui_weapon_frame: '/static/assets/ui/weapon_frame.png',
    ui_health_bar: '/static/assets/ui/health_bar.png',
    ui_health_bar_bg: '/static/assets/ui/health_bar_bg.png',
    ui_infection_bar: '/static/assets/ui/infection_bar.png',
    ui_infection_bar_bg: '/static/assets/ui/infection_bar_bg.png',
    ui_boss_health_bar: '/static/assets/ui/boss_health_bar.png',
    ui_boss_health_bar_bg: '/static/assets/ui/boss_health_bar_bg.png',
    ui_jumpscare_overlay: '/static/assets/sprites/effects/parasite_bug_overlay.png',
};

// ==================== SPRITE ANIMATIONS ====================
const SPRITE_ANIMS = {
    // Player
    player_idle: { frames: 4, speed: 0.20, loop: true, rows: 1 },
    player_run: { frames: 6, speed: 0.08, loop: true, rows: 1 },
    player_jump: { frames: 2, speed: 0.15, loop: false, rows: 1 },
    player_shoot_straight: { frames: 4, speed: 0.08, loop: false, rows: 1 },
    player_shoot_up: { frames: 4, speed: 0.08, loop: false, rows: 1 },
    player_shoot_down: { frames: 4, speed: 0.08, loop: false, rows: 1 },
    player_hurt: { frames: 2, speed: 0.12, loop: false, rows: 1 },
    player_death: { frames: 6, speed: 0.15, loop: false, rows: 1 },
    player_infected: { frames: 4, speed: 0.18, loop: true, rows: 1 },
    player_idle_infected: { frames: 4, speed: 0.18, loop: true, rows: 1 },
    player_run_infected: { frames: 6, speed: 0.12, loop: true, rows: 1 },

    // Enemies
    enemy_soldier: { frames: 3, speed: 0.25, loop: true, rows: 1 },
    enemy_zombie: { frames: 3, speed: 0.30, loop: true, rows: 1 },
    enemy_spider: { frames: 3, speed: 0.15, loop: true, rows: 1 },
    enemy_whisperer: { frames: 3, speed: 0.35, loop: true, rows: 1 },
    enemy_parasite_bug: { frames: 1, speed: 0.20, loop: true, rows: 2 },

    // Bosses
    boss1: { frames: 3, speed: 0.30, loop: true, rows: 1 },
    boss1_spore_shot: { frames: 1, speed: 0.10, loop: false, rows: 1 },
    boss1_corpse_chunk: { frames: 1, speed: 0.10, loop: false, rows: 1 },
    boss1_tentacle_sweep: { frames: 4, speed: 0.12, loop: false, rows: 1 },
    boss2: { frames: 3, speed: 0.30, loop: true, rows: 1 },
    boss2_eye_beam: { frames: 3, speed: 0.10, loop: false, rows: 1 },
    boss2_parasite_egg: { frames: 1, speed: 0.10, loop: false, rows: 1 },
    boss2_shockwave: { frames: 3, speed: 0.08, loop: false, rows: 1 },
    boss3: { frames: 3, speed: 0.30, loop: true, rows: 1 },
    boss3_acid_blob: { frames: 4, speed: 0.10, loop: true, rows: 1 },
    boss3_toxic_pool: { frames: 1, speed: 0.10, loop: false, rows: 1 },
    boss3_screen_bugs: { frames: 2, speed: 0.15, loop: true, rows: 1 },
    boss4: { frames: 3, speed: 0.30, loop: true, rows: 1 },
    boss4_bone_projectile: { frames: 1, speed: 0.10, loop: false, rows: 1 },
    boss4_blood_spray: { frames: 3, speed: 0.08, loop: false, rows: 1 },
    boss4_crush_zone: { frames: 1, speed: 0.10, loop: false, rows: 1 },
    boss5: { frames: 3, speed: 0.30, loop: true, rows: 1 },
    boss5_blood_pulse: { frames: 4, speed: 0.10, loop: false, rows: 1 },
    boss5_mirror_clone: { frames: 4, speed: 0.15, loop: true, rows: 1 },
    boss5_parasite_fetus: { frames: 1, speed: 0.10, loop: false, rows: 1 },
    boss5_giant_eye: { frames: 1, speed: 0.10, loop: false, rows: 1 },

    // Effects
    effect_explosion: { frames: 8, speed: 0.06, loop: false, rows: 1 },
    effect_barrier_shield: { frames: 4, speed: 0.10, loop: false, rows: 1 },
    effect_cure_heal: { frames: 3, speed: 0.12, loop: false, rows: 1 },
    effect_flame_spiral: { frames: 4, speed: 0.08, loop: true, rows: 1 },
    effect_laser_beam: { frames: 3, speed: 0.06, loop: false, rows: 1 },
    effect_machinegun_flash: { frames: 3, speed: 0.05, loop: false, rows: 1 },
    effect_rapidfire_boost: { frames: 3, speed: 0.08, loop: true, rows: 1 },
    effect_spread_pattern: { frames: 2, speed: 0.10, loop: false, rows: 1 },
    effect_bomb_explosion: { frames: 4, speed: 0.08, loop: false, rows: 1 },
};

// ==================== IMAGE LOADER ====================
class SpriteManager {
    constructor() {
        this.images = {};
        this.loaded = 0;
        this.total = Object.keys(IMAGE_LIST).length;
        this.onProgress = null;
        this.onComplete = null;
    }

    loadAll() {
        console.log(`📦 Starting to load ${this.total} images...`);
        const promises = [];

        for (const [key, url] of Object.entries(IMAGE_LIST)) {
            const promise = new Promise((resolve) => {
                const img = new Image();
                img.onload = () => {
                    this.images[key] = img;
                    this.loaded++;
                    if (this.onProgress) {
                        this.onProgress(this.loaded, this.total, key);
                    }
                    resolve(key);
                };
                img.onerror = () => {
                    console.warn(`⚠️ Failed to load: ${key}`);
                    this.loaded++;
                    if (this.onProgress) {
                        this.onProgress(this.loaded, this.total, key);
                    }
                    resolve(key);
                };
                img.src = url;
            });
            promises.push(promise);
        }

        Promise.all(promises).then(() => {
            console.log('✅ All images loaded!');
            if (this.onComplete) {
                this.onComplete();
            }
        });

        return promises;
    }

    get(key) {
        return this.images[key] || null;
    }

    getProgress() {
        return this.total > 0 ? (this.loaded / this.total) * 100 : 0;
    }

    isComplete() {
        return this.loaded >= this.total;
    }
}

// ==================== ANIMATION STATE ====================
class AnimationState {
    constructor(spriteKey, customConfig = null) {
        this.spriteKey = spriteKey;
        this.config = customConfig || SPRITE_ANIMS[spriteKey] || { frames: 1, speed: 0.1, loop: true, rows: 1 };
        this.currentFrame = 0;
        this.timer = 0;
        this.finished = false;
        this.paused = false;
        this.row = 0;
    }

    update(dt) {
        if (this.paused || this.finished) return;

        this.timer += dt;
        if (this.timer >= this.config.speed) {
            this.timer -= this.config.speed;

            if (this.currentFrame < this.config.frames - 1) {
                this.currentFrame++;
            } else {
                if (this.config.loop) {
                    this.currentFrame = 0;
                } else {
                    this.finished = true;
                    this.currentFrame = this.config.frames - 1;
                }
            }
        }
    }

    reset() {
        this.currentFrame = 0;
        this.timer = 0;
        this.finished = false;
    }

    setRow(r) {
        this.row = r;
    }

    getFrameWidth(img) {
        return img.naturalWidth / this.config.frames;
    }

    getFrameHeight(img) {
        const rows = this.config.rows || 1;
        return img.naturalHeight / rows;
    }

    getSourceX(img) {
        return this.currentFrame * this.getFrameWidth(img);
    }

    getSourceY(img) {
        return this.row * this.getFrameHeight(img);
    }
}

// ==================== PARTICLE SYSTEM ====================
class Particle {
    constructor(x, y, vx, vy, life, color, size = 3) {
        this.x = x;
        this.y = y;
        this.vx = vx;
        this.vy = vy;
        this.life = life;
        this.maxLife = life;
        this.color = color;
        this.size = size;
        this.alpha = 1;
    }

    update(dt) {
        this.x += this.vx * dt * 60;
        this.y += this.vy * dt * 60;
        this.vy += 200 * dt;
        this.life -= dt;
        this.alpha = Math.max(0, this.life / this.maxLife);
        return this.life > 0;
    }

    render(ctx, camera = null) {
        ctx.globalAlpha = this.alpha;
        ctx.fillStyle = this.color;

        const rx = camera ? this.x - camera.x : this.x;
        const ry = camera ? this.y - camera.y : this.y;

        ctx.beginPath();
        ctx.arc(rx, ry, this.size, 0, Math.PI * 2);
        ctx.fill();
        ctx.globalAlpha = 1;
    }
}

class ParticleSystem {
    constructor() {
        this.particles = [];
    }

    emit(x, y, count, config = {}) {
        const { speed = 100, spread = Math.PI * 2, life = 1.0, color = '#ff0', size = 3 } = config;

        for (let i = 0; i < count; i++) {
            const angle = (Math.random() - 0.5) * spread;
            const vx = Math.cos(angle) * speed * (0.5 + Math.random());
            const vy = Math.sin(angle) * speed * (0.5 + Math.random()) - 100;
            const particleLife = life * (0.5 + Math.random() * 0.5);

            this.particles.push(new Particle(x, y, vx, vy, particleLife, color, size));
        }
    }

    emitBloodSpray(x, y, count = 15) {
        this.emit(x, y, count, { speed: 150, spread: Math.PI * 1.5, life: 0.8, color: '#8B0000', size: 2 + Math.random() * 3 });
    }

    emitExplosion(x, y, count = 30) {
        this.emit(x, y, Math.floor(count * 0.5), { speed: 200, spread: Math.PI * 2, life: 0.6, color: '#ff6600', size: 4 });
        this.emit(x, y, Math.floor(count * 0.3), { speed: 80, spread: Math.PI * 2, life: 1.2, color: '#888', size: 6 });
        this.emit(x, y, Math.floor(count * 0.2), { speed: 120, spread: Math.PI * 2, life: 0.4, color: '#fff', size: 2 });
    }

    emitHealGlow(x, y, count = 10) {
        this.emit(x, y, count, { speed: 50, spread: Math.PI * 2, life: 1.5, color: '#0f8', size: 3 });
    }

    emitBarrierSpark(x, y, count = 8) {
        this.emit(x, y, count, { speed: 80, spread: Math.PI * 2, life: 0.5, color: '#8bf', size: 2 });
    }

    update(dt) {
        for (let i = this.particles.length - 1; i >= 0; i--) {
            if (!this.particles[i].update(dt)) {
                this.particles.splice(i, 1);
            }
        }
    }

    render(ctx, camera = null) {
        for (const p of this.particles) {
            p.render(ctx, camera);
        }
    }

    clear() {
        this.particles = [];
    }

    get count() {
        return this.particles.length;
    }
}

// Export
window.SpriteManager = SpriteManager;
window.AnimationState = AnimationState;
window.ParticleSystem = ParticleSystem;
window.Particle = Particle;