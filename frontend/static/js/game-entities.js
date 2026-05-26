/**
 * CONTRA: HỒNG THỦY KÝ SINH - Entities (Enemies, Boss)
 */

const ENEMY_TYPES = {
    soldier: {
        name: 'Soldier', hp: 30, w: 110, h: 150, speed: 1.0, damage: 15, score: 100,
        sprite: 'enemy_soldier', totalFrames: 3, totalRows: 1,
        attackRange: 500,  // Tăng từ 450 lên 500
        attackCooldown: 1.2,
        projectileCooldown: 1.2,
        stageUnlock: 2
    },
    zombie: {
        name: 'Zombie', hp: 20, w: 110, h: 150, speed: 0.6, damage: 10, score: 50,
        sprite: 'enemy_zombie', totalFrames: 3, totalRows: 1,
        attackRange: 40, attackCooldown: 1.2,   
        stageUnlock: 1
    },
    spider: {
        name: 'Spider Bot', hp: 40, w: 90, h: 120, speed: 1.8, damage: 20, score: 200,
        sprite: 'enemy_spider', totalFrames: 4, totalRows: 1,
        attackRange: 80, attackCooldown: 1.8,
        stageUnlock: 3
    },
    whisperer: {
        name: 'Whisperer', hp: 50, w: 120, h: 170, speed: 0.4, damage: 15, score: 300,
        sprite: 'enemy_whisperer', totalFrames: 3, totalRows: 1,
        attackRange: 400,  // Tăng từ 350 lên 400
        attackCooldown: 2.5,
        stageUnlock: 5
    },
    parasite: {
        name: 'Parasite Bug', hp: 10, w: 80, h: 70, speed: 3.0, damage: 5, score: 25,
        sprite: 'enemy_parasite_bug', totalFrames: 2, totalRows: 2,
        attackRange: 25, attackCooldown: 1.0, isFlying: true,
        stageUnlock: 4
    },
};

const BOSS_TYPES = {
    boss1: { name: 'Trực Thăng Nhiễm Nấm', hp: 400, w: 350, h: 140, sprite: 'boss1', totalFrames: 3, isFlying: true, stage: 1 },
    boss2: { name: 'Xe Tăng Nhện', hp: 600, w: 380, h: 160, sprite: 'boss2', totalFrames: 3, isFlying: false, stage: 2 },
    boss3: { name: 'Khối Thịt Ký Sinh', hp: 850, w: 380, h: 160, sprite: 'boss3', totalFrames: 3, isFlying: false, stage: 3 },
    boss4: { name: 'Tay Đập Đôi', hp: 1100, w: 400, h: 170, sprite: 'boss4', totalFrames: 3, isFlying: false, stage: 4 },
    boss5: { name: 'Tim Tổ Ong', hp: 1500, w: 400, h: 180, sprite: 'boss5', totalFrames: 3, isFlying: false, stage: 5 },
};

// Hàm helper để spawn enemy
function spawnEnemy(type, x, y, GROUND_Y, enemies, fromDirection = null) {
    const cfg = ENEMY_TYPES[type] || ENEMY_TYPES['soldier'];
    let spawnX = x;
    let spawnY = y || GROUND_Y - cfg.h;

    // Nếu không có tọa độ cụ thể, spawn ở vị trí random trong màn hình
    if (spawnX === undefined) {
        spawnX = player.x + 300 + Math.random() * 200;
    }

    enemies.push({
        x: spawnX,
        y: spawnY,
        w: cfg.w, h: cfg.h,
        type: type, name: cfg.name,
        hp: cfg.hp, maxHp: cfg.hp,
        speed: cfg.speed, damage: cfg.damage,
        score: cfg.score,
        sprite: cfg.sprite,
        totalFrames: cfg.totalFrames,
        totalRows: cfg.totalRows,
        animFrame: 0,
        animRow: 0,
        animTimer: 0,
        vx: 0, vy: 0, onGround: !cfg.isFlying, facingRight: true,
        alive: true,
        isAttacking: false,
        isJumping: false,
        deathTimer: 0,
        attackTimer: 0,
        attackCooldown: cfg.attackCooldown,
        attackRange: cfg.attackRange,
        hurtTimer: 0,
        isFlying: cfg.isFlying || false,
        projectileTimer: 0,
        projectileCooldown: cfg.projectileCooldown || 2.0,
        soundWaveCooldown: 0
    });
}

function spawnBoss(bossType, GROUND_Y, oldBoss) {
    if (oldBoss && oldBoss.alive) return oldBoss;
    const cfg = BOSS_TYPES[bossType] || BOSS_TYPES['boss1'];
    const isFlying = (bossType === 'boss1');

    const bossObj = {
        x: BOSS_SPAWN_X,
        y: isFlying ? 100 : GROUND_Y - cfg.h,
        w: cfg.w, h: cfg.h,
        name: cfg.name, hp: cfg.hp, maxHp: cfg.hp,
        sprite: cfg.sprite,
        totalFrames: cfg.totalFrames,
        animFrame: 0,
        animTimer: 0,
        frameDuration: 0.15,
        alive: true,
        isAttacking: false,
        isDead: false,
        deathTimer: 0,
        deathFallTimer: 0,
        attackTimer: 0.25,
        attackCooldown: 2.0,
        moveDir: 1,
        moveSpeed: isFlying ? 1.5 : 0.8,
        isFlying: isFlying,
        weakPointActive: false,
        weakPointTimer: 0,
        weakPointX: 0, weakPointY: 0, weakPointW: 50, weakPointH: 50,
        hurtFlash: 0
    };

    console.log('Spawn boss at:', bossObj.x, bossObj.y);
    return bossObj;
}