/**
 * CONTRA: HỒNG THỦY KÝ SINH - Weapons System
 */

const WEAPONS = {
    'M': {
        name: 'Machine Gun', color: '#ff4444', fireRate: 0.12, damage: 10, icon: '🔫',
        effectSprite: 'effect_machinegun_flash', totalFrames: 3, frameDuration: 0.1,
        bulletSpeed: 8, bulletSize: 6
    },
    'S': {
        name: 'Spread Shot', color: '#ff8800', fireRate: 0.30, damage: 8, icon: '🔫',
        effectSprite: 'effect_spread_pattern', totalFrames: 3, frameDuration: 0.1,
        bulletSpeed: 6, bulletSize: 4, bulletCount: 5, spread: 25
    },
    'L': {
        name: 'Laser', color: '#4488ff', fireRate: 0.18, damage: 25, icon: '⚡',
        effectSprite: 'effect_laser_beam', totalFrames: 3, frameDuration: 0.15,
        laserLength: 300
    },
    'F': {
        name: 'Flame Thrower', color: '#ff6600', fireRate: 0.15, damage: 18, icon: '🔥',
        effectSprite: 'effect_flame_spiral', totalFrames: 4, frameDuration: 0.12,
        bulletSpeed: 5, bulletSize: 10
    },
    'X': {
        name: 'Bomb Launcher', color: '#ff0000', fireRate: 0.80, damage: 50, icon: '💣',
        effectSprite: 'effect_bomb_explosion', totalFrames: 4, frameDuration: 0.2,
        bulletSpeed: 3, bulletSize: 20
    },
    'R': {
        name: 'Rapid Fire', color: '#ffcc00', fireRate: 0.06, damage: 5, icon: '⚡',
        effectSprite: 'effect_rapidfire_boost', totalFrames: 3, frameDuration: 0.08,
        bulletSpeed: 10, bulletSize: 5
    }
};

const ITEM_TYPES = ['M', 'S', 'L', 'F', 'X', 'B', 'C', 'R'];
const ITEM_NAMES = { M: 'Machine Gun', S: 'Spread Shot', L: 'Laser', F: 'Flame Thrower', X: 'Bomb Launcher', B: 'Barrier', C: 'Cure', R: 'Rapid Fire' };
const ITEM_COLORS = { M: '#f44', S: '#f80', L: '#48f', F: '#f60', X: '#f00', B: '#88f', C: '#0f8', R: '#ff0' };
// Thêm sau dòng const ITEM_COLORS = {...}
// ==================== ITEM DROP RATE CONFIG ====================
const ITEM_DROP_CONFIG = {
    baseDropRate: 0.35,  // 35% cơ bản sẽ rớt item (giảm từ 100% xuống)
    weaponRarity: {
        'M': 0.40,  // 40% trong số item rớt (phổ biến nhất)
        'S': 0.25,  // 25%
        'L': 0.15,  // 15%
        'F': 0.12,  // 12%
        'X': 0.08   // 8% (hiếm nhất)
    },
    specialItemRates: {
        'B': 0.15,  // Khiên - 15%
        'C': 0.20,  // Cure - 20% (tăng lên)
        'R': 0.12   // Tăng sức mạnh - 12%
    }
};

// Hàm random item dựa trên tỉ lệ
function getRandomItemDrop() {
    // Random xem có rớt item không
    if (Math.random() > ITEM_DROP_CONFIG.baseDropRate) {
        return null; // Không rớt item
    }
    
    // Random loại item: 70% vũ khí, 30% item đặc biệt
    const isWeapon = Math.random() < 0.7;
    
    if (isWeapon) {
        // Random vũ khí theo tỉ lệ hiếm
        const rand = Math.random();
        let cumulative = 0;
        for (const [weapon, rate] of Object.entries(ITEM_DROP_CONFIG.weaponRarity)) {
            cumulative += rate;
            if (rand <= cumulative) return weapon;
        }
        return 'M'; // fallback
    } else {
        // Random item đặc biệt (B, C, R)
        const rand = Math.random();
        if (rand < ITEM_DROP_CONFIG.specialItemRates['C']) return 'C';
        if (rand < ITEM_DROP_CONFIG.specialItemRates['C'] + ITEM_DROP_CONFIG.specialItemRates['B']) return 'B';
        return 'R';
    }
}