/**
 * CONTRA: HỒNG THỦY KÝ SINH - Main Game Module
 */

// ==================== INITIALIZATION ====================
const canvas = document.getElementById('gc');
const ctx = canvas.getContext('2d');
ctx.imageSmoothingEnabled = false;

canvas.width = CANVAS_WIDTH;
canvas.height = CANVAS_HEIGHT;

// Game state
let player = createPlayer();
window.player = player;
let enemies = [];
let boss = null;
let items = [];
let portal = null;
let stageCompleted = false;

// Map elements (chướng ngại vật)
let mapElements = [];
let hazards = [];

// Score tracking
let gameScore = 0;
let enemiesKilled = 0;
let enemiesPerStage = 10;

// Game control
let isPaused = false;
let isGameOver = false;
let isVictory = false;

// Stage width
let stageWidth = 5000;

// Camera
let camera = { x: 0, y: 0 };

// Enemy spawn zones
let spawnZones = [];
let bossSpawned = false;

// Portal image
let portalImage = null;

let isTransitioning = false;

// ==================== ANIMATION CONFIG ====================
const animConfig = {
    idle: { frames: 4, rows: 1, speed: 0.15, loop: true },
    run: { frames: 6, rows: 1, speed: 0.06, loop: true },
    jump: { frames: 2, rows: 1, speed: 0.12, loop: false },
    shoot: { frames: 4, rows: 1, speed: 0.06, loop: false },
    hurt: { frames: 2, rows: 1, speed: 0.10, loop: false },
    death: { frames: 6, rows: 1, speed: 0.12, loop: false },
    infected: { frames: 4, rows: 1, speed: 0.15, loop: true },
    idle_infected: { frames: 4, rows: 1, speed: 0.15, loop: true },
    run_infected: { frames: 6, rows: 1, speed: 0.10, loop: true },
    shoot_up: { frames: 4, rows: 1, speed: 0.06, loop: false },
    shoot_down: { frames: 4, rows: 1, speed: 0.06, loop: false },
    shield_idle: { frames: 2, rows: 1, speed: 0.15, loop: true },
    shield_run: { frames: 2, rows: 1, speed: 0.08, loop: true },
    shield_jump: { frames: 1, rows: 1, speed: 0.12, loop: false },
    shield_shoot_straight: { frames: 2, rows: 1, speed: 0.08, loop: false },
    shield_shoot_up: { frames: 2, rows: 1, speed: 0.08, loop: false },
    shield_shoot_down: { frames: 2, rows: 1, speed: 0.08, loop: false },
    powerup_idle: { frames: 2, rows: 1, speed: 0.15, loop: true },
    powerup_run: { frames: 2, rows: 1, speed: 0.08, loop: true },
    powerup_jump: { frames: 1, rows: 1, speed: 0.12, loop: false },
    powerup_shoot_straight: { frames: 2, rows: 1, speed: 0.08, loop: false },
    powerup_shoot_up: { frames: 2, rows: 1, speed: 0.08, loop: false },
    powerup_shoot_down: { frames: 2, rows: 1, speed: 0.08, loop: false },
    both_idle: { frames: 2, rows: 1, speed: 0.15, loop: true },
    both_run: { frames: 2, rows: 1, speed: 0.08, loop: true },
    both_jump: { frames: 1, rows: 1, speed: 0.12, loop: false },
    both_shoot_straight: { frames: 2, rows: 1, speed: 0.08, loop: false },
    both_shoot_up: { frames: 2, rows: 1, speed: 0.08, loop: false },
    both_shoot_down: { frames: 2, rows: 1, speed: 0.08, loop: false },
    boss1_spore_shot: { frames: 1, rows: 1, speed: 0.1, loop: false },
    boss1_corpse_chunk: { frames: 1, rows: 1, speed: 0.1, loop: false },
    boss2_eye_beam: { frames: 1, rows: 1, speed: 0.1, loop: false },
    boss2_shockwave: { frames: 3, rows: 1, speed: 0.08, loop: true },
    boss3_acid_blob: { frames: 1, rows: 1, speed: 0.1, loop: false },
    boss3_toxic_pool: { frames: 1, rows: 1, speed: 0.1, loop: false },
    boss4_bone_projectile: { frames: 1, rows: 1, speed: 0.1, loop: false },
    boss4_blood_spray: { frames: 1, rows: 1, speed: 0.1, loop: false },
    boss4_crush_zone: { frames: 1, rows: 1, speed: 0.1, loop: false },
    boss5_blood_pulse: { frames: 1, rows: 1, speed: 0.1, loop: false },
};

// ==================== SPAWN ZONES ====================
const SPAWN_ZONES = {
    1: [
        { x: 600, enemies: ['soldier', 'zombie'], count: 3, directions: ['left', 'right', 'top'] },
        { x: 1200, enemies: ['soldier'], count: 4, directions: ['left', 'right'] },
        { x: 2000, enemies: ['zombie', 'spider'], count: 3, directions: ['top', 'bottom'] },
        { x: 2800, enemies: ['soldier', 'whisperer'], count: 3, directions: ['left', 'right', 'top'] },
        { x: 3600, enemies: ['spider', 'parasite'], count: 4, directions: ['all'] },
    ],
    2: [
        { x: 700, enemies: ['soldier', 'spider'], count: 3, directions: ['left', 'right'] },
        { x: 1400, enemies: ['whisperer'], count: 3, directions: ['top', 'bottom'] },
        { x: 2200, enemies: ['soldier', 'zombie', 'parasite'], count: 4, directions: ['all'] },
        { x: 3200, enemies: ['spider', 'whisperer'], count: 3, directions: ['left', 'right', 'top'] },
    ],
    3: [
        { x: 600, enemies: ['zombie', 'parasite'], count: 4, directions: ['top', 'bottom'] },
        { x: 1300, enemies: ['soldier', 'whisperer'], count: 3, directions: ['left', 'right'] },
        { x: 2100, enemies: ['zombie', 'spider', 'parasite'], count: 4, directions: ['all'] },
        { x: 3100, enemies: ['whisperer'], count: 3, directions: ['top', 'bottom', 'left'] },
    ],
    4: [
        { x: 800, enemies: ['soldier', 'spider'], count: 3, directions: ['left', 'right', 'top'] },
        { x: 1600, enemies: ['zombie', 'parasite'], count: 4, directions: ['all'] },
        { x: 2500, enemies: ['spider', 'whisperer'], count: 3, directions: ['left', 'right'] },
        { x: 3500, enemies: ['soldier', 'zombie', 'parasite'], count: 4, directions: ['top', 'bottom'] },
    ],
    5: [
        { x: 600, enemies: ['whisperer', 'parasite'], count: 4, directions: ['all'] },
        { x: 1400, enemies: ['soldier', 'spider', 'zombie'], count: 4, directions: ['left', 'right', 'top'] },
        { x: 2400, enemies: ['whisperer', 'parasite'], count: 3, directions: ['bottom', 'left'] },
        { x: 3600, enemies: ['spider', 'zombie', 'soldier'], count: 4, directions: ['all'] },
    ],
};

// Boss spawn position
const BOSS_SPAWN_X = 4500;

// Portal position
const PORTAL_X = 4800;

// ==================== MAP ELEMENTS CONFIG (1 LANE) ====================
const MAP_ELEMENTS = {
    1: [
        { type: 'streetlamp', x: 280, y: GROUND_Y - 440, sprite: 'stage1_streetlamp_flicker', frames: 2, decorative: true, width: 200, height: 400, animSpeed: 2 },
        { type: 'rubble', x: 650, y: GROUND_Y - 300, sprite: 'stage1_rubble_corpses', frames: 1, decorative: true, width: 400, height: 200, hazard: false },
        { type: 'streetlamp', x: 2100, y: GROUND_Y - 440, sprite: 'stage1_streetlamp_flicker', frames: 2, decorative: true, width: 200, height: 400, animSpeed: 2 },
        { type: 'rubble', x: 2500, y: GROUND_Y - 300, sprite: 'stage1_rubble_corpses', frames: 1, decorative: true, width: 400, height: 200, hazard: false },
        { type: 'platform_ruins', x: 3900, y: GROUND_Y - 260, sprite: 'stage1_platform_ruins', frames: 1, decorative: true, width: 300, height: 300 },
    ],
    2: [
        { type: 'tank', x: 500, y: GROUND_Y - 420, sprite: 'stage2_glass_tank_fetus', frames: 1, decorative: true, width: 200, height: 250, hazard: false, animSpeed: 0.2 },
        { type: 'pipe', x: 1000, y: GROUND_Y - 320, sprite: 'stage2_blood_pipeline', frames: 2, decorative: true, width: 300, height: 200, animSpeed: 1 },
        { type: 'broken_light', x: 1500, y: 50, sprite: 'stage2_broken_light', frames: 1, decorative: true, width: 200, height: 300 },
        { type: 'tank', x: 2500, y: GROUND_Y - 420, sprite: 'stage2_glass_tank_fetus', frames: 1, decorative: true, width: 200, height: 250, hazard: false, animSpeed: 0.2 },
    ],
    3: [
        { type: 'eye_tree', x: 600, y: GROUND_Y - 400, sprite: 'stage3_eye_tree', frames: 2, decorative: true, width: 150, height: 300, animSpeed: 1.5 },
        { type: 'vent', x: 1500, y: GROUND_Y - 300, sprite: 'stage3_clean_air_vent', frames: 2, decorative: true, width: 200, height: 200, animSpeed: 1 },
        { type: 'quicksand', x: 2600, y: GROUND_Y - 280, sprite: 'stage3_quicksand', frames: 1, decorative: false, width: 500, height: 200, hazard: false, slowEffect: true },
    ],
    4: [
        { type: 'conveyor', x: 500, y: GROUND_Y - 480, sprite: 'stage4_meat_conveyor', frames: 3, decorative: false, width: 200, height: 400, conveyor: true, speed: 3, animSpeed: 1.5 },
        { type: 'crusher', x: 1200, y: GROUND_Y - 400, sprite: 'stage4_crusher', frames: 2, decorative: false, width: 200, height: 250, hazard: false, animSpeed: 1 },
        { type: 'welding', x: 2000, y: GROUND_Y - 355, sprite: 'stage4_welding_spark', frames: 2, decorative: true, width: 150, height: 200, animSpeed: 0.8 },
    ],
    5: [
        { type: 'blood_stream', x: 100, y: GROUND_Y, sprite: 'stage5_blood_stream', frames: 3, decorative: false, width: 600, height: 300, hazard: false, animSpeed: 1.4 },
        { type: 'blood_stream', x: 800, y: GROUND_Y, sprite: 'stage5_blood_stream', frames: 3, decorative: false, width: 600, height: 300, hazard: false, animSpeed: 1.4 },
        { type: 'face', x: 1000, y: GROUND_Y - 350, sprite: 'stage5_trapped_face', frames: 2, decorative: true, width: 200, height: 300, animSpeed: 1 },
        { type: 'blood_stream', x: 1500, y: GROUND_Y, sprite: 'stage5_blood_stream', frames: 3, decorative: false, width: 600, height: 300, hazard: false, animSpeed: 1.4 },
        { type: 'acid_pool', x: 2300, y: GROUND_Y - 500, sprite: 'stage5_acid_pool', frames: 4, decorative: false, width: 400, height: 600, hazard: false, animSpeed: 0.8 },
        { type: 'blood_stream', x: 2300, y: GROUND_Y, sprite: 'stage5_blood_stream', frames: 3, decorative: false, width: 600, height: 300, hazard: false, animSpeed: 1.4 },
        { type: 'blood_stream', x: 3100, y: GROUND_Y, sprite: 'stage5_blood_stream', frames: 3, decorative: false, width: 600, height: 300, hazard: false, animSpeed: 1.4 },
    ],
};

// ==================== AUDIO SYSTEM ====================
let audioContext = null;
let isAudioEnabled = true;
let currentBGM = null;
let currentStage = 1;

// Cấu hình âm thanh
const SOUNDS = {
    // Tiếng súng
    gun_machine: null,
    gun_spread: null,
    gun_laser: null,
    gun_flame: null,
    gun_bomb: null,
    // Tiếng boss
    boss1_appear: null,
    boss2_appear: null,
    boss3_appear: null,
    boss4_appear: null,
    boss5_appear: null,
    // Tiếng enemy
    enemy_hurt: null,
    enemy_death: null,
    // Tiếng player
    player_hurt: null,
    player_jump: null
};

// ==================== KHỞI TẠO AUDIO CONTEXT ====================
function initAudio() {
    if (audioContext) return;

    try {
        audioContext = new (window.AudioContext || window.webkitAudioContext)();

        // Tải file MP3 trước
        loadAllSounds();

        // Tạo fallback sounds (sẽ ghi đè sau khi MP3 tải xong)
        createGunSounds();
        createBossSounds();
        createEnemySounds();
        createPlayerSounds();

        console.log('🎵 Audio system initialized - MP3 files loading...');
    } catch (e) {
        console.warn('Web Audio API not supported:', e);
        isAudioEnabled = false;
    }
}

// ==================== TẠO TIẾNG SÚNG (DÙNG FILE MP3) ====================
function createGunSounds() {
    // Machine Gun - dùng file MP3 nếu có
    SOUNDS.gun_machine = () => {
        if (soundBuffers.gun_machine) {
            playSoundBuffer(soundBuffers.gun_machine, 0.25);
        } else {
            // Fallback nếu chưa tải xong hoặc lỗi
            playBeep(880, 0.08, 0.1, 'sawtooth');
        }
    };

    // Spread Shot
    SOUNDS.gun_spread = () => {
        if (soundBuffers.gun_spread) {
            playSoundBuffer(soundBuffers.gun_spread, 0.35);
        } else {
            playBeep(660, 0.12, 0.15, 'square');
        }
    };

    // Laser
    SOUNDS.gun_laser = () => {
        if (soundBuffers.gun_laser) {
            playSoundBuffer(soundBuffers.gun_laser, 0.3);
        } else {
            playBeep(440, 0.05, 0.05, 'sine');
            setTimeout(() => playBeep(880, 0.08, 0.08, 'sine'), 30);
            setTimeout(() => playBeep(1320, 0.1, 0.1, 'sine'), 60);
        }
    };

    // Flame Thrower
    SOUNDS.gun_flame = () => {
        if (soundBuffers.gun_flame) {
            playSoundBuffer(soundBuffers.gun_flame, 0.3);
        } else {
            playBeep(220, 0.15, 0.1, 'sawtooth');
        }
    };

    // Bomb Launcher
    SOUNDS.gun_bomb = () => {
        if (soundBuffers.gun_bomb) {
            playSoundBuffer(soundBuffers.gun_bomb, 0.5);
        } else {
            playBeep(100, 0.3, 0.3, 'sawtooth');
            setTimeout(() => playBeep(80, 0.2, 0.2, 'triangle'), 50);
        }
    };
}

// ==================== TẠO TIẾNG BOSS ====================
function createBossSounds() {
    SOUNDS.boss1_appear = () => {
        for (let i = 0; i < 3; i++) {
            setTimeout(() => playBeep(120, 0.1, 0.2, 'sawtooth'), i * 150);
        }
        setTimeout(() => {
            playBeep(200, 0.5, 0.4, 'square');
            playBeep(150, 0.6, 0.3, 'sawtooth');
        }, 300);
    };

    SOUNDS.boss2_appear = () => {
        playBeep(300, 0.2, 0.3, 'square');
        setTimeout(() => playBeep(250, 0.25, 0.25, 'sawtooth'), 100);
        setTimeout(() => playBeep(200, 0.3, 0.2, 'square'), 250);
        setTimeout(() => playBeep(350, 0.2, 0.3, 'sawtooth'), 400);
    };

    SOUNDS.boss3_appear = () => {
        playBeep(80, 0.5, 0.2, 'sine');
        setTimeout(() => playBeep(100, 0.4, 0.15, 'triangle'), 200);
        setTimeout(() => playBeep(70, 0.6, 0.25, 'sine'), 450);
        setTimeout(() => playBeep(120, 0.3, 0.2, 'sawtooth'), 700);
    };

    SOUNDS.boss4_appear = () => {
        playBeep(150, 0.15, 0.3, 'square');
        setTimeout(() => playBeep(120, 0.2, 0.25, 'sawtooth'), 80);
        setTimeout(() => playBeep(100, 0.25, 0.2, 'square'), 180);
        setTimeout(() => {
            playBeep(400, 0.1, 0.4, 'sawtooth');
            playBeep(350, 0.12, 0.35, 'square');
        }, 300);
    };

    SOUNDS.boss5_appear = () => {
        for (let i = 0; i < 5; i++) {
            setTimeout(() => playBeep(60, 0.15, 0.1, 'sine'), i * 200);
        }
        setTimeout(() => playBeep(880, 0.4, 0.3, 'sawtooth'), 600);
        setTimeout(() => playBeep(440, 0.3, 0.25, 'square'), 800);
        setTimeout(() => playBeep(220, 0.5, 0.2, 'sine'), 1000);
    };
}

// ==================== TẠO TIẾNG ENEMY (DÙNG FILE MP3) ====================
function createEnemySounds() {
    SOUNDS.enemy_hurt = () => {
        if (soundBuffers.enemy_hurt) {
            playSoundBuffer(soundBuffers.enemy_hurt, 0.3);
        } else {
            playBeep(440, 0.08, 0.1, 'sawtooth');
        }
    };

    SOUNDS.enemy_death = () => {
        if (soundBuffers.enemy_death) {
            playSoundBuffer(soundBuffers.enemy_death, 0.4);
        } else {
            playBeep(330, 0.1, 0.15, 'square');
            setTimeout(() => playBeep(220, 0.12, 0.1, 'sawtooth'), 50);
        }
    };
}

// ==================== TẠO TIẾNG PLAYER (DÙNG FILE MP3) ====================
function createPlayerSounds() {
    SOUNDS.player_hurt = () => {
        if (soundBuffers.player_hurt) {
            playSoundBuffer(soundBuffers.player_hurt, 0.4);
        } else {
            playBeep(660, 0.15, 0.2, 'square');
        }
    };

    SOUNDS.player_jump = () => {
        if (soundBuffers.player_jump) {
            playSoundBuffer(soundBuffers.player_jump, 0.25);
        } else {
            playBeep(440, 0.05, 0.08, 'sine');
        }
    };
}

// ==================== LOAD SOUND FILES ====================
// Cache các audio buffer
const soundBuffers = {};

function loadSound(url, callback) {
    if (!audioContext) return;

    fetch(url)
        .then(response => response.arrayBuffer())
        .then(arrayBuffer => audioContext.decodeAudioData(arrayBuffer))
        .then(audioBuffer => {
            if (callback) callback(audioBuffer);
        })
        .catch(e => console.warn(`Failed to load sound: ${url}`, e));
}

function playSoundBuffer(buffer, volume = 0.5) {
    if (!isAudioEnabled || !audioContext || !buffer) return;

    try {
        const source = audioContext.createBufferSource();
        const gain = audioContext.createGain();

        source.buffer = buffer;
        gain.gain.value = volume;

        source.connect(gain);
        gain.connect(audioContext.destination);

        source.start();
    } catch (e) {
        console.warn('Play buffer error:', e);
    }
}

// Hàm tải tất cả sound files
function loadAllSounds() {
    const soundFiles = {
        gun_machine: '/static/assets/audio/gun_machine.mp3',
        gun_spread: '/static/assets/audio/gun_spread.mp3',
        gun_laser: '/static/assets/audio/gun_laser.mp3',
        gun_flame: '/static/assets/audio/gun_flame.mp3',
        gun_bomb: '/static/assets/audio/gun_bomb.mp3',
        enemy_hurt: '/static/assets/audio/enemy_hurt.mp3',
        enemy_death: '/static/assets/audio/enemy_death.mp3',
        player_hurt: '/static/assets/audio/player_hurt.mp3',
        player_jump: '/static/assets/audio/player_jump.mp3'
    };

    for (const [key, url] of Object.entries(soundFiles)) {
        loadSound(url, (buffer) => {
            soundBuffers[key] = buffer;
            console.log(`✅ Loaded: ${key}`);
        });
    }
}

// ==================== HÀM PHÁT ÂM THANH CƠ BẢN ====================
function playBeep(frequency, duration, volume = 0.3, type = 'sine') {
    if (!isAudioEnabled || !audioContext) return;

    try {
        const now = audioContext.currentTime;
        const oscillator = audioContext.createOscillator();
        const gain = audioContext.createGain();

        oscillator.type = type;
        oscillator.frequency.value = frequency;

        gain.gain.value = volume;

        oscillator.connect(gain);
        gain.connect(audioContext.destination);

        oscillator.start(now);
        gain.gain.exponentialRampToValueAtTime(0.00001, now + duration);
        oscillator.stop(now + duration);
    } catch (e) {
        console.warn('Play sound error:', e);
    }
}

// ==================== NHẠC NỀN TỪ FILE MP3 CHO TỪNG MÀN ====================
let bgmAudio = null;
let currentBGMStage = null;

function startBGM(stageId) {
    stopBGM();

    if (!isAudioEnabled) return;

    // Lưu stage hiện tại
    currentBGMStage = stageId;

    // Tạo audio element mới
    bgmAudio = new Audio();

    // Chọn nhạc theo màn
    let bgmUrl = '';
    switch (stageId) {
        case 1:
            bgmUrl = '/static/assets/audio/stage1.mp3';
            break;
        case 2:
            bgmUrl = '/static/assets/audio/stage2.mp3';
            break;
        case 3:
            bgmUrl = '/static/assets/audio/stage3.mp3';
            break;
        case 4:
            bgmUrl = '/static/assets/audio/stage4.mp3';
            break;
        case 5:
            bgmUrl = '/static/assets/audio/stage5.mp3';
            break;
        default:
            bgmUrl = '/static/assets/audio/stage1.mp3';
    }

    bgmAudio.src = bgmUrl;
    bgmAudio.loop = true;
    bgmAudio.volume = 0.5;  // Âm lượng 50%

    // Load và phát
    bgmAudio.load();

    // Lắng nghe lỗi
    bgmAudio.onerror = (e) => {
        console.warn(`⚠️ Không thể tải nhạc nền cho màn ${stageId}:`, e);
        console.log('🎵 Vẫn tiếp tục game nhưng không có nhạc nền');
    };

    // Đợi người dùng tương tác để phát (Web Audio policy)
    const playPromise = bgmAudio.play();
    if (playPromise !== undefined) {
        playPromise.catch(error => {
            console.log('BGM play failed, waiting for user interaction:', error);
        });
    }

    console.log(`🎵 BGM started for stage ${stageId} from ${bgmUrl}`);
}

function stopBGM() {
    if (bgmAudio) {
        bgmAudio.pause();
        bgmAudio.currentTime = 0;
        bgmAudio = null;
    }
    currentBGMStage = null;
}

// Thay đổi nhạc khi gặp boss
function startBossBGM() {
    if (!isAudioEnabled) return;

    // Dừng nhạc nền hiện tại
    if (bgmAudio) {
        bgmAudio.pause();
    }

    // Phát nhạc boss (nếu có file)
    const bossAudio = new Audio();
    bossAudio.src = '/static/assets/audio/boss.mp3';
    bossAudio.loop = true;
    bossAudio.volume = 0.6;
    bossAudio.load();

    bossAudio.onerror = () => {
        console.log('⚠️ Không có file nhạc boss, tiếp tục nhạc nền màn');
        // Nếu không có nhạc boss, tiếp tục phát nhạc nền
        if (bgmAudio && currentBGMStage) {
            bgmAudio.play().catch(e => console.log('Cannot resume BGM:', e));
        }
    };

    const playPromise = bossAudio.play();
    if (playPromise !== undefined) {
        playPromise.catch(error => console.log('Boss BGM play failed:', error));
    }

    // Lưu để có thể dừng sau
    window.currentBossBGM = bossAudio;
}

function stopBossBGM() {
    if (window.currentBossBGM) {
        window.currentBossBGM.pause();
        window.currentBossBGM = null;
    }
}

// ==================== HÀM PHÁT ÂM THANH CHO GAME ====================
function playGunSound(weaponType) {
    if (!isAudioEnabled || !audioContext) return;

    switch (weaponType) {
        case 'M':
            if (SOUNDS.gun_machine) SOUNDS.gun_machine();
            break;
        case 'S':
            if (SOUNDS.gun_spread) SOUNDS.gun_spread();
            break;
        case 'L':
            if (SOUNDS.gun_laser) SOUNDS.gun_laser();
            break;
        case 'F':
            if (SOUNDS.gun_flame) SOUNDS.gun_flame();
            break;
        case 'X':
            if (SOUNDS.gun_bomb) SOUNDS.gun_bomb();
            break;
        default:
            if (SOUNDS.gun_machine) SOUNDS.gun_machine();
    }
}

function playBossAppearSound(stageId) {
    if (!isAudioEnabled || !audioContext) return;

    const soundKey = `boss${stageId}_appear`;
    if (SOUNDS[soundKey]) {
        SOUNDS[soundKey]();
        // Đổi sang nhạc boss
        startBossBGM();
        console.log(`👹 Boss appear sound for stage ${stageId}`);
    }
}

function playEnemyHurtSound() {
    if (SOUNDS.enemy_hurt) SOUNDS.enemy_hurt();
}

function playEnemyDeathSound() {
    if (SOUNDS.enemy_death) SOUNDS.enemy_death();
}

function playPlayerHurtSound() {
    if (SOUNDS.player_hurt) SOUNDS.player_hurt();
}

function playPlayerJumpSound() {
    if (SOUNDS.player_jump) SOUNDS.player_jump();
}

// Bỏ các hàm không dùng
function playItemCollectSound() { }  // Không dùng
function playPortalSound() { }       // Không dùng

// ==================== KÍCH HOẠT AUDIO BẰNG TƯƠNG TÁC ====================
let audioUnlocked = false;

function unlockAudio() {
    if (audioUnlocked) return;

    if (audioContext && audioContext.state === 'suspended') {
        audioContext.resume().then(() => {
            audioUnlocked = true;
            console.log('🔊 Audio context resumed');

            // Phát âm thanh chào mừng nhẹ để unlock
            playBeep(440, 0.1, 0.05, 'sine');

            // Khôi phục BGM nếu đang chơi và chưa có nhạc
            if (currentBGMStage && !bgmAudio) {
                startBGM(currentBGMStage);
            }
        });
    }
}

// Thêm event listener để unlock audio
document.addEventListener('click', unlockAudio);
document.addEventListener('keydown', unlockAudio);
document.addEventListener('touchstart', unlockAudio);

// ==================== LOAD MAP ELEMENTS ====================
function loadMapElements(stageId) {
    mapElements = [];
    hazards = [];
    const elements = MAP_ELEMENTS[stageId] || MAP_ELEMENTS[1];

    elements.forEach(el => {
        mapElements.push({
            ...el,
            animTimer: 0,
            animFrame: 0,
            rect: { x: el.x, y: el.y, w: el.width || 50, h: el.height || 50 }
        });

        if (el.hazard) {
            hazards.push({
                x: el.x, y: el.y, w: el.width || 50, h: el.height || 50,
                damage: el.damage || 10,
                type: el.type,
                slowEffect: el.slowEffect || false,
                conveyor: el.conveyor || false,
                speed: el.speed || 0
            });
        }
    });
}

function updateSpawnZonesByStage(stageId) {
    // Lấy danh sách quái được phép xuất hiện ở màn hiện tại
    const allowedEnemies = [];
    for (const [type, cfg] of Object.entries(ENEMY_TYPES)) {
        if (cfg.stageUnlock <= stageId) {
            allowedEnemies.push(type);
        }
    }

    // Cập nhật SPAWN_ZONES với quái phù hợp
    const newZones = [];
    const zoneConfigs = {
        1: [
            { x: 600, enemies: allowedEnemies, count: 3, directions: ['left', 'right', 'top'] },
            { x: 1200, enemies: allowedEnemies, count: 4, directions: ['left', 'right'] },
            { x: 2000, enemies: allowedEnemies, count: 3, directions: ['top', 'bottom'] },
            { x: 2800, enemies: allowedEnemies, count: 3, directions: ['left', 'right', 'top'] },
            { x: 3600, enemies: allowedEnemies, count: 4, directions: ['all'] },
        ],
        2: [
            { x: 700, enemies: allowedEnemies, count: 3, directions: ['left', 'right'] },
            { x: 1400, enemies: allowedEnemies, count: 3, directions: ['top', 'bottom'] },
            { x: 2200, enemies: allowedEnemies, count: 4, directions: ['all'] },
            { x: 3200, enemies: allowedEnemies, count: 3, directions: ['left', 'right', 'top'] },
        ],
        3: [
            { x: 600, enemies: allowedEnemies, count: 4, directions: ['top', 'bottom'] },
            { x: 1300, enemies: allowedEnemies, count: 3, directions: ['left', 'right'] },
            { x: 2100, enemies: allowedEnemies, count: 4, directions: ['all'] },
            { x: 3100, enemies: allowedEnemies, count: 3, directions: ['top', 'bottom', 'left'] },
        ],
        4: [
            { x: 800, enemies: allowedEnemies, count: 3, directions: ['left', 'right', 'top'] },
            { x: 1600, enemies: allowedEnemies, count: 4, directions: ['all'] },
            { x: 2500, enemies: allowedEnemies, count: 3, directions: ['left', 'right'] },
            { x: 3500, enemies: allowedEnemies, count: 4, directions: ['top', 'bottom'] },
        ],
        5: [
            { x: 600, enemies: allowedEnemies, count: 4, directions: ['all'] },
            { x: 1400, enemies: allowedEnemies, count: 4, directions: ['left', 'right', 'top'] },
            { x: 2400, enemies: allowedEnemies, count: 3, directions: ['bottom', 'left'] },
            { x: 3600, enemies: allowedEnemies, count: 4, directions: ['all'] },
        ],
    };

    const zones = zoneConfigs[stageId] || zoneConfigs[1];
    zones.forEach(zone => {
        newZones.push({ ...zone, triggered: false });
    });

    return newZones;
}

// ==================== LOAD SPAWN ZONES ====================
function loadSpawnZones(stageId) {
    spawnZones = updateSpawnZonesByStage(stageId);
}

// ==================== CHECK SPAWN ENEMIES - XUẤT HIỆN TỪ XUNG QUANH ====================
function checkSpawnEnemies(playerX) {
    for (const zone of spawnZones) {
        if (!zone.triggered && playerX >= zone.x) {
            zone.triggered = true;
            for (let i = 0; i < zone.count; i++) {
                const enemyType = zone.enemies[Math.floor(Math.random() * zone.enemies.length)];
                const directions = zone.directions;
                // Chỉ lấy left hoặc right (không lấy top/bottom)
                const validDirs = directions.filter(d => d === 'left' || d === 'right');
                const dir = validDirs.length > 0 ? validDirs[Math.floor(Math.random() * validDirs.length)] : 'left';

                let spawnX, spawnY;
                const enemyHeight = ENEMY_TYPES[enemyType].h;
                const targetY = GROUND_Y - enemyHeight;

                if (dir === 'left') {
                    // Spawn bên trái màn hình, cách lề trái 50-200px
                    const cameraLeft = camera.x;
                    spawnX = cameraLeft + 50 + Math.random() * 150;
                    spawnY = targetY;
                } else {
                    // Spawn bên phải màn hình, cách lề phải 50-200px
                    const cameraRight = camera.x + CANVAS_WIDTH;
                    spawnX = cameraRight - 150 - Math.random() * 150;
                    spawnY = targetY;
                }

                spawnX = Math.max(50, Math.min(spawnX, stageWidth - 150));

                spawnEnemy(enemyType, spawnX, spawnY, GROUND_Y, enemies, dir);
            }
        }
    }
}

// ==================== CHECK BOSS SPAWN ====================
function checkBossSpawn(playerX, stageId) {
    if (!bossSpawned && enemiesKilled >= enemiesPerStage && playerX >= BOSS_SPAWN_X) {
        bossSpawned = true;

        // Dừng nhạc nền màn khi boss xuất hiện
        if (bgmAudio) {
            bgmAudio.pause();
        }

        const bossType = `boss${stageId}`;
        if (BOSS_TYPES[bossType]) {
            boss = spawnBoss(bossType, GROUND_Y, boss);
            if (boss && boss.isFlying) {
                boss.y = 100;
            }
            playBossAppearSound(stageId);
            console.log('🔥 BOSS SPAWNED:', bossType, 'cho màn', stageId);
        } else {
            console.error('Không tìm thấy boss cho màn', stageId);
        }
    }
}

function showStageStory(stageId) {
    if (isIntroShowing) return;
    isIntroShowing = true;

    // Tạm dừng game khi hiển thị story
    const wasPaused = isPaused;
    if (!wasPaused) {
        pause();
    }

    const storyData = getStageStoryData(stageId);

    const modal = document.createElement('div');
    modal.className = 'intro-modal';
    modal.style.cssText = `
        position: fixed; top: 0; left: 0; width: 100%; height: 100%;
        background: rgba(0,0,0,0.95); z-index: 4000;
        display: flex; justify-content: center; align-items: center;
        backdrop-filter: blur(8px); font-family: 'Press Start 2P', monospace;
    `;
    modal.innerHTML = `
        <div style="background: linear-gradient(135deg, #0a0000 0%, #1a0505 100%);
                    border: 3px solid #ff0000; max-width: 700px; width: 90%;
                    padding: 30px; position: relative; box-shadow: 0 0 50px rgba(255,0,0,0.3);">
            <div style="font-size: 14px; color: #ff0000; text-align: center; margin-bottom: 25px;
                        border-bottom: 1px solid #f00; padding-bottom: 12px;">
                ${storyData.title}
            </div>
            <div style="font-size: 10px; line-height: 1.8; color: #ccc; margin: 20px 0;
                        max-height: 400px; overflow-y: auto; padding: 10px;">
                ${storyData.story.map(p => p === '' ? '<br>' : `<p>${p}</p>`).join('')}
                <div style="background: rgba(255,0,0,0.1); border-left: 3px solid #f00; padding: 12px; margin: 15px 0;">
                    <span style="color:#ff8888;">🔴 BOSS: ${storyData.boss}</span>
                </div>
                <div style="background: rgba(0,0,0,0.5); padding: 12px; text-align: center; border: 1px dashed #ff6600;">
                    🎯 MỤC TIÊU: ${storyData.objective}
                </div>
                <div style="background: rgba(255,102,0,0.1); border-left: 3px solid #ff6600; padding: 12px; margin-top: 15px;">
                    <span style="color:#ffaa44;">⚠️ ${storyData.warning}</span>
                </div>
                <div style="margin-top: 20px; text-align: center; color: #ff6666; font-style: italic;">
                    "CHIẾN ĐẤU BẰNG CHÍNH ĐÔI TAY CỦA BẠN"
                </div>
            </div>
            <div style="display: flex; gap: 15px; justify-content: center; margin-top: 20px;">
                <button id="story-continue-btn" style="padding: 10px 25px; background: #8b0000; color: #fff;
                    border: 1px solid #ff0000; font-family: 'Press Start 2P', monospace; font-size: 10px;
                    cursor: pointer;">▶ TIẾP TỤC</button>
            </div>
            <div style="position: absolute; bottom: 0; left: 0; right: 0; height: 3px;
                        background: linear-gradient(90deg, transparent, #f00, #800, transparent);
                        animation: drip 2s infinite;"></div>
        </div>
    `;

    document.body.appendChild(modal);

    const continueBtn = modal.querySelector('#story-continue-btn');
    continueBtn.onclick = () => {
        modal.remove();
        isIntroShowing = false;
        // Tiếp tục game
        if (wasPaused) {
            resume();
        }
    };
}

// ==================== HÀM RESET GAME CHO MÀN MỚI ====================
function resetGameForNewStage(stageId, skipStory = false) {
    // Reset các biến trạng thái
    isTransitioning = false;
    stageCompleted = false;
    bossSpawned = false;
    boss = null;
    portal = null;

    // Reset quái
    enemies = [];
    enemyAttacks = [];

    // Reset các effect
    enemiesKilled = 0;

    // Cập nhật số lượng quái cần tiêu diệt cho màn mới
    enemiesPerStage = 10 + Math.floor(stageId / 2);

    // Reset vị trí player
    player = createPlayer();
    window.player = player;
    player.x = 200;
    player.y = PLAYER_Y;
    player.hp = player.maxHp;
    player.isDead = false;
    player.isInfected = false;
    player.invincibleTimer = 2.0;

    // Reset camera
    camera = { x: 0, y: 0 };

    // Reset boss attacks và projectiles
    bossAttacks = [];
    projectileEffects = [];
    particles = [];

    // Reset item effects
    shieldActive = false;
    shieldTimer = 0;
    powerUpActive = false;
    powerUpTimer = 0;
    infectionLevel = 0;

    if (player) {
        player.gestureMoveDir = 0;
        player.gestureMoveActive = false;
        player.gestureShootAngle = 0;
        player.gestureShootRow = null;
        player.isJumpingFromGesture = false;
        player.isShooting = false;
        player.onGround = true;
        player.vy = 0;
    }

    // Load map và spawn zones mới
    loadMapElements(stageId);
    loadSpawnZones(stageId);

    startBGM(stageId);

    // Spawn item khởi đầu
    setTimeout(() => {
        spawnItem(250, GROUND_Y - 100, 'M');
        spawnItem(370, GROUND_Y - 100, 'S');
    }, 500);

    // Nếu không skip story và không phải màn 1, hiển thị cốt truyện
    if (!skipStory && stageId > 1) {
        // Đợi một chút để game ổn định rồi hiển thị story
        setTimeout(() => {
            showStageStory(stageId);
        }, 100);
    }
}

function checkPortal() {
    // Portal chỉ xuất hiện sau khi tiêu diệt boss
    if (boss === null && !stageCompleted && enemiesKilled >= enemiesPerStage) {
        if (bossSpawned === true) {
            stageCompleted = true;

            const stageId = getStageFromURL();
            let portalSprite = 'stage1_sewer_entrance';

            switch (stageId) {
                case 1: portalSprite = 'stage1_sewer_entrance'; break;
                case 2: portalSprite = 'stage2_flesh_door'; break;
                case 3: portalSprite = 'stage3_floating_rock'; break;
                case 4: portalSprite = 'stage4_skull_door'; break;
                case 5: portalSprite = 'stage5_womb_entrance'; break;
            }

            portal = {
                x: PORTAL_X,
                y: GROUND_Y - 150,
                w: 100,
                h: 150,
                active: true,
                sprite: portalSprite,
                animTimer: 0,
                animFrame: 0
            };
        }
    }

    // KIỂM TRA VA CHẠM VỚI PORTAL
    if (portal && portal.active && !isTransitioning) {
        const playerRight = player.x + player.w;
        const playerLeft = player.x;
        const portalRight = portal.x + portal.w;
        const portalLeft = portal.x;
        const playerBottom = player.y + player.h;
        const playerTop = player.y;
        const portalBottom = portal.y + portal.h;
        const portalTop = portal.y;

        const isColliding = (playerRight > portalLeft &&
            playerLeft < portalRight &&
            playerBottom > portalTop &&
            playerTop < portalBottom);

        if (isColliding) {
            playPortalSound();
            const currentStage = getStageFromURL();
            const nextStage = currentStage + 1;

            if (nextStage <= 5) {
                // Chuyển sang màn tiếp theo
                isTransitioning = true;

                // Lưu tiến trình
                if (window.opener && window.opener.GameProgress) {
                    window.opener.GameProgress.completeStage(currentStage);
                }
                if (window.GameProgress) {
                    window.GameProgress.completeStage(currentStage);
                }

                // ===== QUAN TRỌNG: GỌI RESET VỚI skipStory = false =====
                // Để hiển thị cốt truyện cho màn tiếp theo
                resetGameForNewStage(nextStage, false);

                // Chuyển trang, không skip intro
                window.location.href = `/game?stage=${nextStage}`;
            } else {
                // HOÀN THÀNH GAME
                isVictory = true;
                isTransitioning = true;

                if (window.opener && window.opener.GameProgress) {
                    window.opener.GameProgress.completeStage(currentStage);
                    window.opener.GameProgress.showEnding();
                } else if (window.GameProgress) {
                    window.GameProgress.completeStage(currentStage);
                    window.GameProgress.showEnding();
                } else {
                    const victoryOverlay = document.getElementById('victory-overlay');
                    if (victoryOverlay) victoryOverlay.classList.add('active');
                    const vicScore = document.getElementById('vic-score');
                    if (vicScore) vicScore.textContent = `FINAL SCORE: ${gameScore}`;
                }
            }
        }
    }
}

// ==================== UPDATE MAP ELEMENTS ANIMATION ====================
function updateMapElementsAnimation(dt) {
    for (const el of mapElements) {
        if (el.frames > 1) {
            el.animTimer += dt;
            const animSpeed = el.animSpeed || 2.0;  // Mặc định 2 giây
            if (el.animTimer >= animSpeed) {
                el.animTimer = 0;
                el.animFrame = (el.animFrame + 1) % el.frames;
            }
        }
    }
}

// ==================== CHECK HAZARD COLLISION ====================
function checkHazardCollision(player, dt) {
    for (const hazard of hazards) {
        if (player.x + player.w > hazard.x && player.x < hazard.x + hazard.w &&
            player.y + player.h > hazard.y && player.y < hazard.y + hazard.h) {

            if (player.invincibleTimer <= 0) {
                player.hp -= hazard.damage;
                player.invincibleTimer = 0.8;
                if (!player.isInfected) setPlayerAnimCallback('hurt', 0, 0);
            }

            if (hazard.slowEffect) {
                player.vx *= 0.5;
            }

            if (hazard.conveyor) {
                player.x += hazard.speed * dt * 60;
            }
        }
    }
}

// ==================== CAMERA UPDATE ====================
function updateCamera() {
    let targetX = player.x + player.w / 2 - CANVAS_WIDTH / 2;
    targetX = Math.max(0, Math.min(targetX, stageWidth - CANVAS_WIDTH));
    camera.x += (targetX - camera.x) * 0.1;
}

// ==================== IMAGE LOADING ====================
const imgs = {};
const imgList = {
    idle: '/static/assets/sprites/player/player_idle.png',
    run: '/static/assets/sprites/player/player_run.png',
    jump: '/static/assets/sprites/player/player_jump.png',
    shoot: '/static/assets/sprites/player/player_shoot_straight.png',
    shoot_up: '/static/assets/sprites/player/player_shoot_up.png',
    shoot_down: '/static/assets/sprites/player/player_shoot_down.png',
    hurt: '/static/assets/sprites/player/player_hurt.png',
    death: '/static/assets/sprites/player/player_death.png',
    infected: '/static/assets/sprites/player/player_infected.png',
    run_infected: '/static/assets/sprites/player/player_run_infected.png',
    idle_infected: '/static/assets/sprites/player/player_idle_infected.png',
    item_m: '/static/assets/sprites/items/item_m.png', item_s: '/static/assets/sprites/items/item_s.png',
    item_l: '/static/assets/sprites/items/item_l.png', item_f: '/static/assets/sprites/items/item_f.png',
    item_x: '/static/assets/sprites/items/item_x.png', item_b: '/static/assets/sprites/items/item_b.png',
    item_c: '/static/assets/sprites/items/item_c.png', item_r: '/static/assets/sprites/items/item_r.png',
    enemy_soldier: '/static/assets/sprites/enemies/soldier.png',
    enemy_zombie: '/static/assets/sprites/enemies/zombie.png',
    enemy_spider: '/static/assets/sprites/enemies/spider_bot.png',
    enemy_whisperer: '/static/assets/sprites/enemies/whisperer.png',
    enemy_parasite_bug: '/static/assets/sprites/enemies/parasite_bug.png',
    boss1: '/static/assets/sprites/bosses/boss1_heli.png',
    boss2: '/static/assets/sprites/bosses/boss2_spider_tank.png',
    boss3: '/static/assets/sprites/bosses/boss3_flesh_mass.png',
    boss4: '/static/assets/sprites/bosses/boss4_twin_crushers.png',
    boss5: '/static/assets/sprites/bosses/boss5_hive_heart.png',
    bullet_flame: '/static/assets/sprites/effects/bullet_flame.png',
    boss1_spore_shot: '/static/assets/sprites/bosses/boss1_spore_shot.png',
    boss1_tentacle_sweep: '/static/assets/sprites/bosses/boss1_tentacle_sweep.png',
    boss1_corpse_chunk: '/static/assets/sprites/bosses/boss1_corpse_chunk.png',
    boss2_eye_beam: '/static/assets/sprites/bosses/boss2_eye_beam.png',
    boss2_parasite_egg: '/static/assets/sprites/bosses/boss2_parasite_egg.png',
    boss2_shockwave: '/static/assets/sprites/bosses/boss2_shockwave.png',
    boss3_acid_blob: '/static/assets/sprites/bosses/boss3_acid_blob.png',
    boss3_screen_bugs: '/static/assets/sprites/bosses/boss3_screen_bugs.png',
    boss3_toxic_pool: '/static/assets/sprites/bosses/boss3_toxic_pool.png',
    boss4_bone_projectile: '/static/assets/sprites/bosses/boss4_bone_projectile.png',
    boss4_blood_spray: '/static/assets/sprites/bosses/boss4_blood_spray.png',
    boss4_crush_zone: '/static/assets/sprites/bosses/boss4_crush_zone.png',
    boss5_blood_pulse: '/static/assets/sprites/bosses/boss5_blood_pulse.png',
    boss5_mirror_clone: '/static/assets/sprites/bosses/boss5_mirror_clone.png',
    boss5_giant_eye: '/static/assets/sprites/bosses/boss5_giant_eye.png',
    boss5_parasite_fetus: '/static/assets/sprites/bosses/boss5_parasite_fetus.png',
    effect_machinegun_flash: '/static/assets/sprites/effects/effect_machinegun_flash.png',
    effect_spread_pattern: '/static/assets/sprites/effects/effect_spread_pattern.png',
    effect_laser_beam: '/static/assets/sprites/effects/bullet_laser.png',
    effect_flame_spiral: '/static/assets/sprites/effects/effect_flame_spiral.png',
    effect_bomb_explosion: '/static/assets/sprites/effects/effect_bomb_explosion.png',
    effect_rapidfire_boost: '/static/assets/sprites/effects/effect_rapidfire_boost.png',
    effect_cure_heal: '/static/assets/sprites/effects/effect_cure_heal.png',
    effect_barrier_shield: '/static/assets/sprites/effects/effect_barrier_shield.png',
    health_bar: '/static/assets/ui/health_bar.png',
    health_bar_bg: '/static/assets/ui/health_bar_bg.png',
    infection_bar: '/static/assets/ui/infection_bar.png',
    infection_bar_bg: '/static/assets/ui/infection_bar_bg.png',
    boss_health_bar: '/static/assets/ui/boss_health_bar.png',
    boss_health_bar_bg: '/static/assets/ui/boss_health_bar_bg.png',
    weapon_frame: '/static/assets/ui/weapon_frame.png',
    blood_particle: '/static/assets/sprites/effects/blood_particle.png',
    glitch_scanline: '/static/assets/sprites/effects/glitch_scanline.png',
    explosion: '/static/assets/sprites/effects/explosion.png',
    shield_idle: '/static/assets/sprites/player/shield_idle.png',
    shield_run: '/static/assets/sprites/player/shield_run.png',
    shield_jump: '/static/assets/sprites/player/shield_jump.png',
    shield_shoot_straight: '/static/assets/sprites/player/shield_shoot_straight.png',
    shield_shoot_up: '/static/assets/sprites/player/shield_shoot_upward.png',
    shield_shoot_down: '/static/assets/sprites/player/shield_shoot_downward.png',
    powerup_idle: '/static/assets/sprites/player/powerup_idle.png',
    powerup_run: '/static/assets/sprites/player/powerup_run.png',
    powerup_jump: '/static/assets/sprites/player/powerup_jump.png',
    powerup_shoot_straight: '/static/assets/sprites/player/powerup_shoot_straight.png',
    powerup_shoot_up: '/static/assets/sprites/player/powerup_shoot_upward.png',
    powerup_shoot_down: '/static/assets/sprites/player/powerup_shoot_downward.png',
    both_idle: '/static/assets/sprites/player/both_idle.png',
    both_run: '/static/assets/sprites/player/both_run.png',
    both_jump: '/static/assets/sprites/player/both_jump.png',
    both_shoot_straight: '/static/assets/sprites/player/both_shoot_straight.png',
    both_shoot_up: '/static/assets/sprites/player/both_shoot_upward.png',
    both_shoot_down: '/static/assets/sprites/player/both_shoot_downward.png',
    stage1: '/static/assets/backgrounds/stage1_city.png',
    stage2: '/static/assets/backgrounds/stage2_lab.png',
    stage3: '/static/assets/backgrounds/stage3_swamp.png',
    stage4: '/static/assets/backgrounds/stage4_factory.png',
    stage5: '/static/assets/backgrounds/stage5_hive.png',
    stage1_streetlamp_flicker: '/static/assets/backgrounds/stage1_streetlamp_flicker.png',
    stage1_rubble_corpses: '/static/assets/backgrounds/stage1_rubble_corpses.png',
    stage1_sewer_entrance: '/static/assets/backgrounds/stage1_sewer_entrance.png',
    stage1_platform_ruins: '/static/assets/backgrounds/stage1_platform_ruins.png',
    stage2_glass_tank_fetus: '/static/assets/backgrounds/stage2_glass_tank_fetus.png',
    stage2_blood_pipeline: '/static/assets/backgrounds/stage2_blood_pipeline.png',
    stage2_broken_light: '/static/assets/backgrounds/stage2_broken_light.png',
    stage2_flesh_door: '/static/assets/backgrounds/stage2_flesh_door.png',
    stage3_eye_tree: '/static/assets/backgrounds/stage3_eye_tree.png',
    stage3_clean_air_vent: '/static/assets/backgrounds/stage3_clean_air_vent.png',
    stage3_quicksand: '/static/assets/backgrounds/stage3_quicksand.png',
    stage3_floating_rock: '/static/assets/backgrounds/stage3_floating_rock.png',
    stage4_meat_conveyor: '/static/assets/backgrounds/stage4_meat_conveyor.png',
    stage4_crusher: '/static/assets/backgrounds/stage4_crusher.png',
    stage4_welding_spark: '/static/assets/backgrounds/stage4_welding_spark.png',
    stage4_skull_door: '/static/assets/backgrounds/stage4_skull_door.png',
    stage5_flesh_wall: '/static/assets/backgrounds/stage5_flesh_wall.png',
    stage5_trapped_face: '/static/assets/backgrounds/stage5_trapped_face.png',
    stage5_blood_stream: '/static/assets/backgrounds/stage5_blood_stream.png',
    stage5_acid_pool: '/static/assets/backgrounds/stage5_acid_pool.png',
    stage5_womb_entrance: '/static/assets/backgrounds/stage5_womb_entrance.png',
    stage1_lane: '/static/assets/backgrounds/stage1_lane.png',
    stage2_lane: '/static/assets/backgrounds/stage2_lane.png',
    stage3_lane: '/static/assets/backgrounds/stage3_lane.png',
    stage4_lane: '/static/assets/backgrounds/stage4_lane.png',
    stage5_lane: '/static/assets/backgrounds/stage5_lane.png',
};

// ==================== LOADING PROGRESS ====================
function updateLoadingProgress(percent, message) {
    const loadingBar = document.getElementById('loading-bar-fill');
    const loadingText = document.getElementById('loading-text');
    if (loadingBar) loadingBar.style.width = percent + '%';
    if (loadingText) loadingText.textContent = message || `ĐANG TẢI... ${Math.round(percent)}%`;
}

let imgsLoaded = 0;
const imgsTotal = Object.keys(imgList).length;

for (const [key, url] of Object.entries(imgList)) {
    const img = new Image();
    img.onload = () => {
        imgsLoaded++;
        const percent = (imgsLoaded / imgsTotal) * 100;
        updateLoadingProgress(percent, `ĐANG TẢI... ${Math.round(percent)}% (${key})`);
        if (imgsLoaded === imgsTotal) {
            updateLoadingProgress(100, 'HOÀN TẤT!');
            setTimeout(() => {
                document.getElementById('loading-screen').style.display = 'none';
                startGame();
            }, 500);
        }
    };
    img.onerror = () => {
        console.warn(`⚠️ Failed to load: ${key}`);
        imgsLoaded++;
        const percent = (imgsLoaded / imgsTotal) * 100;
        updateLoadingProgress(percent, `LỖI TẢI: ${key}`);
        if (imgsLoaded === imgsTotal) {
            updateLoadingProgress(100, 'HOÀN TẤT (có lỗi)');
            setTimeout(() => {
                document.getElementById('loading-screen').style.display = 'none';
                startGame();
            }, 500);
        }
    };
    img.src = url;
    imgs[key] = img;
}

// ==================== WEAPON FUNCTIONS ====================
function fireWeapon() {
    const wpn = WEAPONS[player.currentWeapon] || WEAPONS['M'];
    let damageMultiplier = (powerUpActive && (powerUpFrame === 2 || powerUpFrame === 3)) ? 2 : 1;

    if (player.shootCooldown > 0) return;
    player.shootCooldown = wpn.fireRate;

    // Vị trí nòng súng
    const gunOffsetX = player.facing === 1 ? player.w - 20 : -20;
    const gunOffsetY = player.shootRow === 1 ? 30 : player.shootRow === 2 ? player.h - 40 : player.h / 2;
    const gunX = player.x + gunOffsetX;
    const gunY = player.y + gunOffsetY;

    // Hướng bắn
    let aimX = player.facing;
    let aimY = 0;
    if (player.shootRow === 1) aimY = -0.7;
    else if (player.shootRow === 2) aimY = 0.7;

    const len = Math.sqrt(aimX * aimX + aimY * aimY);
    if (len > 0) { aimX /= len; aimY /= len; }

    const bulletSpeed = 14;
    playGunSound(player.currentWeapon);
    // ========== MACHINE GUN ==========
    if (player.currentWeapon === 'M') {
        projectileEffects.push({
            type: 'bullet', x: gunX, y: gunY,
            vx: aimX * bulletSpeed, vy: aimY * bulletSpeed,
            sprite: 'effect_machinegun_flash', damage: 10 * damageMultiplier,
            life: 3.0, size: 20, totalFrames: 3, frame: 0, frameTimer: 0,
            frameDuration: 0.08, owner: 'player', hit: false, hitTimer: 0
        });
    }
    // ========== SPREAD SHOT ==========
    else if (player.currentWeapon === 'S') {
        for (let i = -2; i <= 2; i++) {
            const angle = i * 0.15;
            const vx = aimX * Math.cos(angle) - aimY * Math.sin(angle);
            const vy = aimX * Math.sin(angle) + aimY * Math.cos(angle);
            projectileEffects.push({
                type: 'spread', x: gunX + i * 12, y: gunY,
                vx: vx * bulletSpeed * 0.9, vy: vy * bulletSpeed * 0.9,
                sprite: 'effect_spread_pattern', damage: 8 * damageMultiplier,
                life: 2.8, size: 20, totalFrames: 3, frame: 0, frameTimer: 0,
                frameDuration: 0.08, owner: 'player', hit: false, hitTimer: 0
            });
        }
    }
    // ========== LASER ==========
    else if (player.currentWeapon === 'L') {
        const laserLength = 700;
        const endX = gunX + aimX * laserLength;
        const endY = gunY + aimY * laserLength;
        projectileEffects.push({
            type: 'laser', x: gunX, y: gunY, endX: endX, endY: endY,
            sprite: 'effect_laser_beam', damage: 25 * damageMultiplier,
            life: 0.6, size: 16, totalFrames: 3, frame: 0, frameTimer: 0,
            frameDuration: 0.12, owner: 'player', isLaser: true, hitEnemies: new Set()
        });
    }
    // ========== FLAME ==========
    else if (player.currentWeapon === 'F') {
        for (let i = 0; i < 8; i++) {
            projectileEffects.push({
                type: 'flame', x: gunX, y: gunY,
                vx: aimX * 8 + (Math.random() - 0.5) * 4,
                vy: aimY * 8 + (Math.random() - 0.5) * 3,
                sprite: 'effect_flame_spiral', damage: 18 * damageMultiplier,
                life: 1.8, size: 20, totalFrames: 4, frame: 0, frameTimer: 0,
                frameDuration: 0.08, owner: 'player', hit: false, hitTimer: 0
            });
        }
    }
    // ========== BOMB (X) ==========
    else if (player.currentWeapon === 'X') {
        // ===== SỬA: Bomb rơi cách player 1 khoảng =====
        const bombDistance = 180; // Khoảng cách bomb rơi phía trước mặt

        // Xác định vị trí rơi (phía trước mặt player)
        let targetX;
        if (player.facing === 1) {
            // Đang nhìn phải
            targetX = player.x + player.w / 2 + bombDistance;
        } else {
            // Đang nhìn trái
            targetX = player.x + player.w / 2 - bombDistance;
        }

        // Giới hạn trong stage
        targetX = Math.max(100, Math.min(stageWidth - 100, targetX));

        const targetY = GROUND_Y - 60;

        projectileEffects.push({
            type: 'bomb', x: targetX, y: 80, targetX: targetX, targetY: targetY,
            vx: 0, vy: 6, sprite: 'effect_bomb_explosion', damage: 60 * damageMultiplier,
            life: 2.0, size: 35, totalFrames: 4, frame: 0, frameTimer: 0,
            frameDuration: 0.12, owner: 'player', hit: false, exploded: false, isFalling: true
        });
        // ==============================================
    }
}

function updateWeaponDisplay() {
    const wpn = WEAPONS[player.currentWeapon];
    const wpnNameSpan = document.getElementById('wpn-name');
    const wpnSymbolSpan = document.getElementById('wpn-symbol');
    if (wpnNameSpan) wpnNameSpan.textContent = wpn ? wpn.name.toUpperCase() : 'MACHINE GUN';
    if (wpnSymbolSpan) wpnSymbolSpan.textContent = player.currentWeapon;
}

// ==================== ITEM FUNCTIONS ====================
function spawnItem(x, y, type) {
    const symbol = type || ITEM_TYPES[Math.floor(Math.random() * ITEM_TYPES.length)];
    items.push({
        x, y, w: 32, h: 32, symbol, name: ITEM_NAMES[symbol] || '?',
        bobTimer: Math.random() * Math.PI * 2, bobAmp: symbol === 'C' ? 12 : 8,
        bobSpd: 3.0, life: 15.0, glowPulse: 0, glowTimer: Math.random() * Math.PI * 2, collected: false,
    });
}

function collectItem(index) {
    const item = items[index];
    item.collected = true;
    if (typeof playItemCollectSound === 'function') playItemCollectSound();

    // Vũ khí - thêm vào kho
    if (['M', 'S', 'L', 'F', 'X'].includes(item.symbol)) {
        if (!player.weapons.includes(item.symbol)) {
            if (player.weapons.length >= 2) player.weapons[player.weaponIndex] = item.symbol;
            else { player.weapons.push(item.symbol); player.weaponIndex = player.weapons.length - 1; }
        } else player.weaponIndex = player.weapons.indexOf(item.symbol);
        player.currentWeapon = player.weapons[player.weaponIndex];
        updateWeaponDisplay();
    }
    // KHIÊN (B) - GIỐNG FILE TEST
    else if (item.symbol === 'B') {
        transitionState = 'shield';
        transitionTimer = 0.4;
        transitionFrame = 0;
        transitionTotalFrames = 4;
        shieldActive = false;

        setTimeout(() => {
            shieldActive = true;
            shieldTimer = 10.0;
            shieldFrame = 2;
            setPlayerAnimCallback(player.anim, player.frame, player.shootRow);
            transitionState = null;
        }, 400);
        setPlayerAnimCallback(player.anim, player.frame, player.shootRow);
    }
    // CỨU CHỮA (C) - GIỐNG FILE TEST
    else if (item.symbol === 'C') {
        player.isInfected = false;
        player.infectionStartTime = null;
        player.hp = Math.min(player.maxHp, player.hp + 30);

        transitionState = 'cure';
        transitionTimer = 0.5;
        transitionFrame = 0;
        transitionTotalFrames = 8;

        setTimeout(() => {
            transitionState = null;
            setPlayerAnimCallback('idle', 0, 0);
        }, 500);
        setPlayerAnimCallback(player.isInfected ? 'idle_infected' : 'idle', 0, 0);
    }
    // TĂNG SỨC MẠNH (R) - GIỐNG FILE TEST
    else if (item.symbol === 'R') {
        transitionState = 'powerup';
        transitionTimer = 0.5;
        transitionFrame = 0;
        transitionTotalFrames = 6;

        setTimeout(() => {
            powerUpActive = true;
            powerUpTimer = 10.0;
            powerUpFrame = 2;
            setPlayerAnimCallback(player.anim, player.frame, player.shootRow);
            transitionState = null;
        }, 500);
        setPlayerAnimCallback(player.anim, player.frame, player.shootRow);
    }

    items.splice(index, 1);
}

function setPlayerAnimCallback(name, sf, sr) {
    setPlayerAnim(player, name, sf, sr, animConfig, shieldActive, powerUpActive, setPlayerAnimCallback);
}

// ==================== GAME CONTROLS ====================
function togglePause() {
    if (isPaused) {
        resume();
    } else {
        pause();
    }
}

function pause() {
    isPaused = true;
    stopBGM();
    const pauseOverlay = document.getElementById('pause-overlay');
    if (pauseOverlay) pauseOverlay.classList.add('active');
    const statusSpan = document.getElementById('status');
    if (statusSpan) {
        statusSpan.textContent = '⏸ TẠM DỪNG';
        statusSpan.style.color = '#ff0';
    }
}

function resume() {
    isPaused = false;
    startBGM(getStageFromURL());
    const pauseOverlay = document.getElementById('pause-overlay');
    if (pauseOverlay) pauseOverlay.classList.remove('active');
    const statusSpan = document.getElementById('status');
    if (statusSpan) {
        statusSpan.textContent = '🎮 ĐANG CHƠI';
        statusSpan.style.color = '#0f0';
    }
}

function quit() {
    window.location.href = '/stage-select';
}

// ==================== INPUT SETUP ====================
function setupInput() {
    document.addEventListener('keydown', e => {
        if (isPaused) {
            if (e.key.toLowerCase() === 'escape') {
                resume();
            }
            return;
        }

        const key = e.key.toLowerCase();
        player.keys[key] = true;

        if (key === '1') switchWeapon('M');
        if (key === '2') switchWeapon('S');
        if (key === '3') switchWeapon('L');
        if (key === '4') switchWeapon('F');
        if (key === '5') switchWeapon('X');

        if (key === 'u') { player.shootRow = 1; player.isShooting = true; setPlayerAnimCallback('shoot', 0, 1); fireWeapon(); }
        if (key === 'n') { player.shootRow = 2; player.isShooting = true; setPlayerAnimCallback('shoot', 0, 2); fireWeapon(); }
        if (key === 'p') spawnItem(player.x + 80, player.y + player.h / 2, null);
        if (key === 'q') {
            if (player.weapons.length > 1) {
                player.weaponIndex = (player.weaponIndex + 1) % player.weapons.length;
                player.currentWeapon = player.weapons[player.weaponIndex];
                updateWeaponDisplay();
            }
        }
        if (key === 'i') {
            if (player.isInfected) { player.isInfected = false; setPlayerAnimCallback('idle', 0, 0); }
            else { player.isInfected = true; setPlayerAnimCallback('infected', 0, 0); }
        }
        if (key === 'escape') { togglePause(); }

        if (key === '6') spawnEnemy('soldier', player.x + 200, LANE_Y.MIDDLE - 48, GROUND_Y, enemies);
        if (key === '7') spawnEnemy('zombie', player.x + 200, LANE_Y.MIDDLE - 48, GROUND_Y, enemies);
        if (key === '8') spawnEnemy('spider', player.x + 200, LANE_Y.MIDDLE - 36, GROUND_Y, enemies);
        if (key === '9') spawnEnemy('whisperer', player.x + 200, LANE_Y.MIDDLE - 60, GROUND_Y, enemies);
        if (key === '0') spawnEnemy('parasite', player.x + 200, LANE_Y.MIDDLE - 24, GROUND_Y, enemies);

        if (key === 'b') {
            if (e.ctrlKey) boss = spawnBoss('boss3', GROUND_Y, boss);
            else if (e.altKey) boss = spawnBoss('boss4', GROUND_Y, boss);
            else if (e.metaKey) boss = spawnBoss('boss5', GROUND_Y, boss);
            else if (e.shiftKey) boss = spawnBoss('boss2', GROUND_Y, boss);
            else boss = spawnBoss('boss1', GROUND_Y, boss);
            if (boss && boss.isFlying) boss.y = 100;
        }

        if (key === 'v' && !e.shiftKey && !e.ctrlKey) spawnItem(player.x + 80, player.y + player.h / 2, 'B');
        if (key === 'c') spawnItem(player.x + 80, player.y + player.h / 2, 'C');
        if (key === 'r') spawnItem(player.x + 80, player.y + player.h / 2, 'R');
        if (key === 'v' && e.shiftKey) {
            spawnItem(player.x + 80, player.y + player.h / 2, 'B');
            spawnItem(player.x + 160, player.y + player.h / 2, 'R');
        }
        if (key === 'v' && e.ctrlKey) {
            spawnItem(player.x + 80, player.y + player.h / 2, 'B');
            spawnItem(player.x + 160, player.y + player.h / 2, 'R');
            spawnItem(player.x + 240, player.y + player.h / 2, 'C');
        }

        e.preventDefault();
    });

    document.addEventListener('keyup', e => {
        if (!isPaused) player.keys[e.key.toLowerCase()] = false;
        e.preventDefault();
    });

    canvas.addEventListener('mousedown', (e) => {
        if (isPaused) return;
        player.isShooting = true;
        const rect = canvas.getBoundingClientRect();
        const cy = (e.clientY - rect.top) * (CANVAS_HEIGHT / rect.height);
        if (cy < player.y + player.h / 2 - 40) player.shootRow = 1;
        else if (cy > player.y + player.h / 2 + 40) player.shootRow = 2;
        else player.shootRow = 0;
        setPlayerAnimCallback('shoot', 0, player.shootRow);
        fireWeapon();
    });
    canvas.addEventListener('mouseup', () => { player.isShooting = false; });
    canvas.addEventListener('contextmenu', e => e.preventDefault());
}

function switchWeapon(symbol) {
    if (player.isInfected) return;
    if (!player.weapons.includes(symbol)) { player.weapons.push(symbol); if (player.weapons.length > 2) player.weapons.shift(); }
    player.weaponIndex = player.weapons.indexOf(symbol);
    player.currentWeapon = symbol;
    updateWeaponDisplay();
}

// ==================== UPDATE ENEMIES - DI CHUYỂN VÀO MÀN HÌNH ====================
function updateEnemies(dt, player) {
    for (let i = 0; i < enemies.length; i++) {
        const e = enemies[i];
        if (!e.alive) {
            e.deathTimer -= dt;
            if (e.deathTimer <= 0) continue;
            // Khi chết, giữ nguyên frame cuối
            if (e.animFrame !== e.totalFrames - 1) {
                e.animFrame = e.totalFrames - 1;
            }
            e.vx = 0;
            continue;
        }

        // Cập nhật animation theo từng loại enemy
        e.animTimer += dt;

        // ========== SOLDIER ==========
        if (e.type === 'soldier') {
            if (e.isAttacking) {
                // Frame 1 (bắn)
                e.animFrame = 1;
            } else {
                // Frame 0 (đứng yên)
                e.animFrame = 0;
            }
        }

        // ========== ZOMBIE ==========
        else if (e.type === 'zombie') {
            if (e.isAttacking) {
                e.animFrame = 1;
            } else {
                e.animFrame = 0;
            }
        }

        // ========== SPIDER ==========
        else if (e.type === 'spider') {
            if (e.isJumping || e.isAttacking) {
                if (e.animTimer >= 0.1) {
                    e.animTimer = 0;
                    e.animFrame = (e.animFrame === 2) ? 3 : 2;
                }
            } else {
                if (e.animTimer >= 0.15) {
                    e.animTimer = 0;
                    e.animFrame = (e.animFrame === 0) ? 1 : 0;
                }
            }
        }

        // ========== WHISPERER ==========
        else if (e.type === 'whisperer') {
            if (e.isAttacking) {
                e.animFrame = 1;
            } else {
                e.animFrame = 0;
            }
        }

        // ========== PARASITE ==========
        else if (e.type === 'parasite') {
            e.animFrame = 0;
        }

        // Xử lý di chuyển và tấn công
        const dx = player.x + player.w / 2 - (e.x + e.w / 2);
        const dy = player.y + player.h / 2 - (e.y + e.h / 2);
        const dist = Math.hypot(dx, dy);

        e.facingRight = dx > 0;

        // ========== PARASITE - Bay đến người chơi ==========
        if (e.type === 'parasite') {
            if (dist > 10 && !e.isAttacking) {
                const angle = Math.atan2(dy, dx);
                e.vx = Math.cos(angle) * e.speed;
                e.vy = Math.sin(angle) * e.speed;
                e.x += e.vx * dt * 60;
                e.y += e.vy * dt * 60;
            }

            e.attackTimer -= dt;
            if (dist < e.attackRange && e.attackTimer <= 0 && player.invincibleTimer <= 0 && !e.isAttacking) {
                player.hp -= e.damage;
                player.invincibleTimer = 0.8;
                if (!player.isInfected) setAnim('hurt', 0, 0);
                e.attackTimer = e.attackCooldown;
                e.isAttacking = true;
                setTimeout(() => { if (e.alive) e.isAttacking = false; }, 300);
            }
        }

        // ========== SOLDIER - Đứng yên bắn đạn ==========
        else if (e.type === 'soldier') {
            e.projectileTimer -= dt;
            if (dist < e.attackRange && e.projectileTimer <= 0 && e.alive && !e.isAttacking) {
                e.projectileTimer = e.projectileCooldown;
                e.isAttacking = true;
                e.animFrame = 1;

                const bulletX = e.x + (e.facingRight ? e.w : 0);
                const bulletY = e.y + e.h / 2;

                const dx = player.x + player.w / 2 - bulletX;
                const dy = player.y + player.h / 2 - bulletY;
                const len = Math.hypot(dx, dy);

                if (len > 0.01) {
                    // CHUẨN HÓA HƯỚNG BẮN
                    const normX = dx / len;
                    const normY = dy / len;

                    projectileEffects.push({
                        type: 'enemy_bullet',
                        x: bulletX, y: bulletY,
                        vx: normX * 12,  // Tăng tốc độ đạn
                        vy: normY * 12,
                        sprite: 'bullet_flame',
                        totalFrames: 1,
                        frame: 0,
                        frameTimer: 0,
                        damage: 12,
                        life: 4.0,  // Tăng thời gian sống
                        maxLife: 4.0,
                        size: 14,
                        owner: 'enemy',
                        hit: false,
                        hitTimer: 0,
                        distanceTraveled: 0,
                        maxDistance: 600  // Tầm bắn tối đa
                    });
                }

                setTimeout(() => {
                    if (e.alive) {
                        e.isAttacking = false;
                        e.animFrame = 0;
                    }
                }, 300);
            }
        }

        // ========== ZOMBIE - Đánh cận chiến ==========
        else if (e.type === 'zombie') {
            if (dist > 20 && !e.isAttacking) {
                e.x += (dx > 0 ? e.speed : -e.speed) * dt * 60;
            }

            if (e.y + e.h < GROUND_Y) {
                e.y += 5 * dt * 60;
                if (e.y + e.h >= GROUND_Y) e.y = GROUND_Y - e.h;
            }

            e.attackTimer -= dt;
            if (dist < e.attackRange && e.attackTimer <= 0 && player.invincibleTimer <= 0 && !e.isAttacking) {
                player.hp -= e.damage;
                player.invincibleTimer = 1.0;
                if (!player.isInfected) setAnim('hurt', 0, 0);
                e.attackTimer = e.attackCooldown;
                e.isAttacking = true;
                e.animFrame = 1;
                setTimeout(() => {
                    if (e.alive) {
                        e.isAttacking = false;
                        e.animFrame = 0;
                    }
                }, 500);
            }
        }

        // ========== SPIDER - Nhảy lên tấn công ==========
        else if (e.type === 'spider') {
            if (!e.isJumping && Math.abs(dx) > 30 && !e.isAttacking && !e.isJumping) {
                e.x += (dx > 0 ? e.speed : -e.speed) * dt * 60;
            }

            if (e.isJumping || e.vy !== 0) {
                e.vy += 0.5;
                e.y += e.vy * dt * 60;
                if (e.y + e.h >= GROUND_Y) {
                    e.y = GROUND_Y - e.h;
                    e.vy = 0;
                    e.isJumping = false;
                    e.isAttacking = false;
                }
            } else if (e.y + e.h < GROUND_Y) {
                e.y += 5 * dt * 60;
                if (e.y + e.h >= GROUND_Y) e.y = GROUND_Y - e.h;
            }

            e.attackTimer -= dt;
            if (dist < e.attackRange && e.attackTimer <= 0 && !e.isJumping && !e.isAttacking) {
                e.attackTimer = e.attackCooldown;
                e.isJumping = true;
                e.isAttacking = true;
                e.vy = -8;
                e.animFrame = 2;

                setTimeout(() => {
                    if (e.alive && e.isJumping && Math.abs(e.x - player.x) < e.w) {
                        player.hp -= e.damage;
                        player.invincibleTimer = 1.0;
                        if (!player.isInfected) setAnim('hurt', 0, 0);
                    }
                }, 400);
            }
        }

        // ========== WHISPERER - Sóng bán nguyệt màu đỏ ==========
        else if (e.type === 'whisperer') {
            e.facingRight = dx > 0;

            // Cập nhật sóng hiện tại
            if (e.soundWave && e.soundWave.active) {
                e.soundWave.life -= dt;

                // SỬA: Xóa sóng khi hết life
                if (e.soundWave.life <= 0) {
                    e.soundWave.active = false;
                    e.isAttacking = false;
                    e.animFrame = 0;

                    // Xóa khỏi enemyAttacks
                    for (let idx = enemyAttacks.length - 1; idx >= 0; idx--) {
                        if (enemyAttacks[idx].owner === 'whisperer' && enemyAttacks[idx] === e.soundWave) {
                            enemyAttacks.splice(idx, 1);
                            break;
                        }
                    }
                    e.soundWave = null;
                } else {
                    // Cập nhật bán kính sóng
                    const elapsed = (Date.now() - e.soundWave.startTime) / 1000;
                    const progress = Math.min(1, elapsed / e.soundWave.duration);
                    e.soundWave.currentRadius = 40 + (e.soundWave.maxRadius - 40) * progress;

                    // KIỂM TRA SÁT THƯƠNG
                    if (!e.soundWave.hasHit && player.invincibleTimer <= 0 && !player.isDead) {
                        const playerCenterX = player.x + player.w / 2;
                        const playerCenterY = player.y + player.h / 2;
                        const dx = playerCenterX - e.soundWave.x;
                        const dy = playerCenterY - e.soundWave.y;
                        const distToCenter = Math.hypot(dx, dy);

                        const isInFront = (e.soundWave.direction === 1 && dx > 0) || (e.soundWave.direction === -1 && dx < 0);

                        if (distToCenter < e.soundWave.currentRadius && isInFront) {
                            player.hp -= e.soundWave.damage;
                            player.invincibleTimer = 0.8;
                            if (typeof playPlayerHurtSound === 'function') playPlayerHurtSound();
                            if (!player.isInfected) setPlayerAnimCallback('hurt', 0, 0);
                            e.soundWave.hasHit = true;

                            // Lây nhiễm
                            if (!player.isInfected) {
                                player.isInfected = true;
                                player.infectionStartTime = Date.now();
                                console.log('🦠 Whisperer lây nhiễm qua sóng bán nguyệt!');
                            }
                        }
                    }
                }
            }

            // Tạo sóng mới
            e.soundWaveCooldown -= dt;
            if (dist < e.attackRange && e.soundWaveCooldown <= 0 && e.alive && !e.isAttacking && (!e.soundWave || !e.soundWave.active)) {
                e.soundWaveCooldown = e.attackCooldown;
                e.isAttacking = true;
                e.animFrame = 1;

                const waveX = e.x + (e.facingRight ? e.w : 0);
                const waveY = e.y + e.h / 2;
                const direction = e.facingRight ? 1 : -1;

                const waveObj = {
                    active: true,
                    x: waveX,
                    y: waveY,
                    direction: direction,
                    currentRadius: 40,
                    maxRadius: 280,
                    damage: 15,
                    life: 0.8,  // SỬA: thời gian sống 0.8 giây
                    startTime: Date.now(),
                    duration: 0.8,
                    hasHit: false,
                    owner: 'whisperer'
                };

                e.soundWave = waveObj;

                // Thêm vào enemyAttacks để render
                enemyAttacks.push({
                    type: 'semicircle_wave',
                    x: waveX,
                    y: waveY,
                    direction: direction,
                    currentRadius: 40,
                    maxRadius: 280,
                    damage: 15,
                    life: 0.8,
                    owner: 'whisperer',
                    hasHit: false,
                    startTime: Date.now(),
                    duration: 0.8
                });

                // SỬA: Tự động reset sau 0.8 giây
                setTimeout(() => {
                    if (e.alive && e.soundWave && e.soundWave.active) {
                        e.soundWave.active = false;
                        e.isAttacking = false;
                        e.animFrame = 0;

                        // Xóa khỏi enemyAttacks
                        for (let idx = enemyAttacks.length - 1; idx >= 0; idx--) {
                            if (enemyAttacks[idx].owner === 'whisperer' && enemyAttacks[idx].startTime === waveObj.startTime) {
                                enemyAttacks.splice(idx, 1);
                                break;
                            }
                        }
                        e.soundWave = null;
                    }
                }, 800);
            }
        }


        // Giới hạn vị trí
        if (e.x < -300) e.x = -300;
        if (e.x > stageWidth + 300) e.x = stageWidth + 300;
        if (e.y < -200) e.y = -200;
        if (e.y > CANVAS_HEIGHT + 200) e.y = CANVAS_HEIGHT + 200;
    }

    // Xóa enemy chết
    for (let i = enemies.length - 1; i >= 0; i--) {
        const e = enemies[i];
        if (!e.alive && e.deathTimer <= 0) {
            spawnItem(e.x + e.w / 2, e.y, null);
            enemies.splice(i, 1);
        }
    }
}

function updateScoreDisplay() {
    const scoreSpan = document.getElementById('score-display');
    if (scoreSpan) {
        scoreSpan.textContent = String(gameScore).padStart(6, '0');
    }
    const enemiesSpan = document.getElementById('enemies-left');
    if (enemiesSpan) {
        const remaining = Math.max(0, enemiesPerStage - enemiesKilled);
        enemiesSpan.textContent = `QUÁI: ${remaining}`;
    }
}

function updateBoss(dt, player) {
    if (!boss || !boss.alive) return;

    // Cập nhật animation
    boss.animTimer += dt;
    if (boss.animTimer >= boss.frameDuration) {
        boss.animTimer = 0;
        if (boss.animFrame === 1 && !boss.isAttacking) {
            boss.animFrame = 0;
        }
    }

    // Di chuyển boss
    boss.attackTimer -= dt;
    boss.x += boss.moveDir * boss.moveSpeed * dt * 60;

    // Giới hạn vị trí boss
    if (boss.x > stageWidth - boss.w - 100) {
        boss.x = stageWidth - boss.w - 100;
        boss.moveDir = -1;
    }
    if (boss.x < 100) {
        boss.x = 100;
        boss.moveDir = 1;
    }

    // Xử lý weak point
    boss.weakPointTimer -= dt;
    if (boss.weakPointTimer <= 0 && !boss.weakPointActive && !boss.isAttacking) {
        boss.weakPointActive = true;
        boss.weakPointTimer = 2.5;
        boss.weakPointX = boss.x + boss.w / 2 - boss.weakPointW / 2;
        boss.weakPointY = boss.y + boss.h / 2 - boss.weakPointH / 2;
        boss.animFrame = 1;
        boss.isAttacking = true;
    } else if (boss.weakPointTimer <= 0 && boss.weakPointActive) {
        boss.weakPointActive = false;
        boss.weakPointTimer = 3.0;
        boss.animFrame = 0;
        boss.isAttacking = false;
    }

    // BOSS TẤN CÔNG
    if (boss.attackTimer <= 0 && !boss.isAttacking && boss.alive) {
        boss.attackTimer = boss.attackCooldown;
        boss.animFrame = 1;
        boss.isAttacking = true;

        // Gọi attack logic
        bossAttackLogic(boss, player);

        // Reset attacking state sau 0.6s
        setTimeout(() => {
            if (boss && boss.alive && boss.isAttacking) {
                boss.animFrame = 0;
                boss.isAttacking = false;
            }
        }, 600);
    }

    // Kiểm tra boss chết
    if (boss.hp <= 0 && !boss.isDead) {
        boss.isDead = true;
        boss.alive = false;
        boss.deathTimer = 1.0;
        boss.animFrame = 2;
        if (boss.isFlying) boss.deathFallTimer = 0.8;
    }
}

function bossAttackLogic(boss, player) {
    const attackType = Math.floor(Math.random() * 4);
    const bossCenterX = boss.x + boss.w / 2;
    const bossCenterY = boss.y + boss.h / 2;
    const playerCenterX = player.x + player.w / 2;
    const playerCenterY = player.y + player.h / 2;

    // BOSS 1 - TRỰC THĂNG
    if (boss.sprite === 'boss1') {
        switch (attackType) {
            case 0: // Bắn đạn đơn về phía player
                bossAttacks.push({
                    type: 'bullet',
                    x: bossCenterX, y: bossCenterY,
                    vx: (playerCenterX - bossCenterX) / 35,
                    vy: (playerCenterY - bossCenterY) / 35,
                    sprite: 'boss1_spore_shot',
                    totalFrames: 1,
                    damage: 15,
                    life: 3.0,
                    size: 25,
                    owner: 'boss'
                });
                break;
            case 1: // Bắn 3 đạn rải
                for (let i = -1; i <= 1; i++) {
                    bossAttacks.push({
                        type: 'bullet',
                        x: bossCenterX, y: bossCenterY,
                        vx: (playerCenterX - bossCenterX) / 40 + i * 2,
                        vy: (playerCenterY - bossCenterY) / 40,
                        sprite: 'boss1_spore_shot',
                        totalFrames: 1,
                        damage: 12,
                        life: 3.0,
                        size: 25,
                        owner: 'boss'
                    });
                }
                break;
            case 2: // Gọi lính
                for (let i = 0; i < 2; i++) {
                    spawnEnemy('soldier', boss.x + Math.random() * boss.w, GROUND_Y - 180, GROUND_Y, enemies);
                }
                break;
            case 3: // Đạn rơi từ trên
                for (let i = 0; i < 5; i++) {
                    bossAttacks.push({
                        type: 'falling',
                        x: player.x + (Math.random() - 0.5) * 300,
                        y: 50,
                        vx: 0,
                        vy: 3 + Math.random() * 3,
                        sprite: 'boss1_corpse_chunk',
                        totalFrames: 1,
                        damage: 12,
                        life: 2.5,
                        size: 25,
                        owner: 'boss'
                    });
                }
                break;
        }
    }
    // BOSS 2 - XE TĂNG NHỆN
    else if (boss.sprite === 'boss2') {
        switch (attackType) {
            case 0: // Bắn đạn thẳng
                bossAttacks.push({
                    type: 'bullet',
                    x: bossCenterX, y: bossCenterY,
                    vx: (playerCenterX - bossCenterX) / 30,
                    vy: (playerCenterY - bossCenterY) / 30,
                    sprite: 'boss2_eye_beam',
                    totalFrames: 1,
                    damage: 18,
                    life: 3.0,
                    size: 25,
                    owner: 'boss'
                });
                break;
            case 1: // Bắn đạn xoay tròn
                for (let i = 0; i < 8; i++) {
                    const angle = (Math.PI * 2 / 8) * i + Date.now() / 1000;
                    bossAttacks.push({
                        type: 'bullet',
                        x: bossCenterX, y: bossCenterY,
                        vx: Math.cos(angle) * 5,
                        vy: Math.sin(angle) * 5,
                        sprite: 'boss2_eye_beam',
                        totalFrames: 1,
                        damage: 12,
                        life: 2.5,
                        size: 25,
                        owner: 'boss'
                    });
                }
                break;
            case 2: // Gọi ký sinh
                for (let i = 0; i < 3; i++) {
                    spawnEnemy('parasite', boss.x + Math.random() * boss.w, GROUND_Y - 100, GROUND_Y, enemies);
                }
                break;
            case 3: // Sóng xung kích
                bossAttacks.push({
                    type: 'soundwave',
                    x: bossCenterX, y: bossCenterY,
                    vx: (playerCenterX - bossCenterX) / 25,
                    vy: (playerCenterY - bossCenterY) / 25,
                    sprite: 'boss2_shockwave',
                    totalFrames: 3,
                    frameDuration: 0.08,
                    damage: 10,
                    life: 2.0,
                    size: 25,
                    owner: 'boss'
                });
                break;
        }
    }
    // BOSS 3 - KHỐI THỊT
    else if (boss.sprite === 'boss3') {
        switch (attackType) {
            case 0: // Bắn đạn axit
                bossAttacks.push({
                    type: 'acid',
                    x: bossCenterX, y: boss.y + boss.h,
                    vx: (playerCenterX - bossCenterX) / 35,
                    vy: 4,
                    sprite: 'boss3_acid_blob',
                    totalFrames: 1,
                    damage: 14,
                    life: 3.0,
                    size: 25,
                    owner: 'boss'
                });
                break;
            case 1: // Bắn 3 đạn
                for (let i = -1; i <= 1; i++) {
                    bossAttacks.push({
                        type: 'acid',
                        x: bossCenterX, y: boss.y + boss.h,
                        vx: (playerCenterX - bossCenterX) / 40 + i * 2.5,
                        vy: 3.5,
                        sprite: 'boss3_acid_blob',
                        totalFrames: 1,
                        damage: 10,
                        life: 3.0,
                        size: 25,
                        owner: 'boss'
                    });
                }
                break;
            case 2: // Vũng độc dưới đất
                bossAttacks.push({
                    type: 'toxic',
                    x: player.x - 80, y: GROUND_Y - 30,
                    vx: 0, vy: 0,
                    sprite: 'boss3_toxic_pool',
                    totalFrames: 1,
                    damage: 8,
                    life: 4.0,
                    size: 80,
                    damageOverTime: true,
                    owner: 'boss'
                });
                break;
            case 3: // Gọi zombie
                for (let i = 0; i < 2; i++) {
                    spawnEnemy('zombie', boss.x + Math.random() * boss.w, GROUND_Y - 180, GROUND_Y, enemies);
                }
                break;
        }
    }
    // BOSS 4 - TAY ĐẬP
    else if (boss.sprite === 'boss4') {
        switch (attackType) {
            case 0: // Nện đất
                bossAttacks.push({
                    type: 'crush',
                    x: player.x - 100, y: GROUND_Y - 40,
                    vx: 0, vy: 0,
                    sprite: 'boss4_crush_zone',
                    totalFrames: 1,
                    damage: 25,
                    life: 0.3,
                    size: 100,
                    owner: 'boss'
                });
                break;
            case 1: // Bắn xương
                for (let i = -2; i <= 2; i++) {
                    bossAttacks.push({
                        type: 'bone',
                        x: bossCenterX, y: bossCenterY,
                        vx: i * 3.5,
                        vy: 2.5,
                        sprite: 'boss4_bone_projectile',
                        totalFrames: 1,
                        damage: 15,
                        life: 2.5,
                        size: 25,
                        owner: 'boss'
                    });
                }
                break;
            case 2: // Máu bắn tung
                for (let i = 0; i < 12; i++) {
                    const angle = Math.random() * Math.PI * 2;
                    bossAttacks.push({
                        type: 'blood',
                        x: bossCenterX, y: bossCenterY,
                        vx: Math.cos(angle) * (3 + Math.random() * 3),
                        vy: Math.sin(angle) * (3 + Math.random() * 3),
                        sprite: 'boss4_blood_spray',
                        totalFrames: 1,
                        damage: 8,
                        life: 1.5,
                        size: 25,
                        owner: 'boss'
                    });
                }
                break;
            case 3: // Nện đôi
                bossAttacks.push({
                    type: 'crush',
                    x: player.x - 150, y: GROUND_Y - 40,
                    vx: 0, vy: 0,
                    sprite: 'boss4_crush_zone',
                    totalFrames: 1,
                    damage: 20,
                    life: 0.3,
                    size: 90,
                    owner: 'boss'
                });
                bossAttacks.push({
                    type: 'crush',
                    x: player.x + 70, y: GROUND_Y - 40,
                    vx: 0, vy: 0,
                    sprite: 'boss4_crush_zone',
                    totalFrames: 1,
                    damage: 20,
                    life: 0.3,
                    size: 90,
                    owner: 'boss'
                });
                break;
        }
    }
    // BOSS 5 - TIM TỔ
    else if (boss.sprite === 'boss5') {
        switch (attackType) {
            case 0: // Bắn đạn tim
                bossAttacks.push({
                    type: 'pulse',
                    x: bossCenterX, y: bossCenterY,
                    vx: (playerCenterX - bossCenterX) / 35,
                    vy: (playerCenterY - bossCenterY) / 35,
                    sprite: 'boss5_blood_pulse',
                    totalFrames: 1,
                    damage: 15,
                    life: 3.0,
                    size: 25,
                    owner: 'boss'
                });
                break;
            case 1: // Bắn 5 đạn rải
                for (let i = -2; i <= 2; i++) {
                    bossAttacks.push({
                        type: 'bullet',
                        x: bossCenterX, y: bossCenterY,
                        vx: (playerCenterX - bossCenterX) / 40 + i * 1.5,
                        vy: (playerCenterY - bossCenterY) / 40,
                        sprite: 'boss5_blood_pulse',
                        totalFrames: 1,
                        damage: 10,
                        life: 3.0,
                        size: 25,
                        owner: 'boss'
                    });
                }
                break;
            case 2: // Bắn liên thanh 3 phát
                for (let i = 0; i < 3; i++) {
                    setTimeout(() => {
                        if (boss && boss.alive) {
                            bossAttacks.push({
                                type: 'bullet',
                                x: bossCenterX, y: bossCenterY,
                                vx: (playerCenterX - bossCenterX) / 35,
                                vy: (playerCenterY - bossCenterY) / 35,
                                sprite: 'boss5_blood_pulse',
                                totalFrames: 1,
                                damage: 12,
                                life: 3.0,
                                size: 25,
                                owner: 'boss'
                            });
                        }
                    }, i * 200);
                }
                break;
            case 3: // Gọi whisperer
                for (let i = 0; i < 2; i++) {
                    spawnEnemy('whisperer', boss.x + Math.random() * boss.w, GROUND_Y - 180, GROUND_Y, enemies);
                }
                break;
        }
    }
}


function updateBossDeath(dt) {
    if (!boss || boss.alive) return;

    boss.deathTimer -= dt;
    if (boss.isFlying && boss.deathFallTimer > 0) {
        boss.deathFallTimer -= dt;
        boss.y += 5 * dt * 60;
        if (boss.y >= GROUND_Y - boss.h) {
            boss.y = GROUND_Y - boss.h;
            boss.deathFallTimer = 0;
        }
    }

    boss.animTimer += dt;
    if (boss.animTimer >= boss.frameDuration && boss.animFrame < 2) {
        boss.animTimer = 0;
        boss.animFrame = 2;
    }

    if (boss.deathTimer <= 0 && boss.deathFallTimer <= 0) {
        stopBossBGM();
        startBGM(getStageFromURL());

        gameScore += 1000;
        updateScoreDisplay();

        // ===== SỬA: Boss rớt nhiều item đặc biệt hơn =====
        // Boss luôn rớt 2-3 item đặc biệt
        const specialDrops = ['C', 'B', 'R'];
        const dropCount = 2 + Math.floor(Math.random() * 2); // 2-3 item

        for (let k = 0; k < dropCount; k++) {
            // Chọn item đặc biệt ngẫu nhiên
            const specialItem = specialDrops[Math.floor(Math.random() * specialDrops.length)];
            const offsetX = (Math.random() - 0.5) * 150;
            const offsetY = (Math.random() - 0.5) * 100;
            spawnItem(boss.x + boss.w / 2 + offsetX, boss.y + boss.h / 2 + offsetY, specialItem);
        }

        // Thêm 1-2 item vũ khí ngẫu nhiên
        const weaponDrops = ['M', 'S', 'L', 'F', 'X'];
        const weaponCount = 1 + Math.floor(Math.random() * 2);
        for (let k = 0; k < weaponCount; k++) {
            const weaponItem = weaponDrops[Math.floor(Math.random() * weaponDrops.length)];
            const offsetX = (Math.random() - 0.5) * 150;
            const offsetY = (Math.random() - 0.5) * 100;
            spawnItem(boss.x + boss.w / 2 + offsetX, boss.y + boss.h / 2 + offsetY, weaponItem);
        }
        // ==================================================

        boss = null;

        const stageId = getStageFromURL();
        if (window.opener && window.opener.GameProgress) {
            window.opener.GameProgress.completeStage(stageId);
        }
        if (window.GameProgress) {
            window.GameProgress.completeStage(stageId);
        }
    }
}

function updateCollisions(dt, player) {
    const ppx = player.x + player.w / 2, ppy = player.y + player.h / 2;

    // ========== XỬ LÝ VA CHẠM ENEMY ATTACKS (SÓNG WHISPERER) ==========
    for (let i = enemyAttacks.length - 1; i >= 0; i--) {
        const a = enemyAttacks[i];

        if (a.type === 'semicircle_wave') {
            // Cập nhật bán kính
            const elapsed = (Date.now() - a.startTime) / 1000;
            const progress = Math.min(1, elapsed / a.duration);
            a.currentRadius = 40 + (a.maxRadius - 40) * progress;

            // Kiểm tra sát thương
            if (!a.hasHit && player.invincibleTimer <= 0 && !player.isDead) {
                const playerCenterX = player.x + player.w / 2;
                const playerCenterY = player.y + player.h / 2;
                const dx = playerCenterX - a.x;
                const dy = playerCenterY - a.y;
                const distToCenter = Math.hypot(dx, dy);

                // Kiểm tra trong bán kính và ở phía trước
                const isInFront = (a.direction === 1 && dx > 0) || (a.direction === -1 && dx < 0);

                if (distToCenter < a.currentRadius && isInFront) {
                    player.hp -= a.damage;
                    player.invincibleTimer = 0.8;
                    if (typeof playPlayerHurtSound === 'function') playPlayerHurtSound();
                    if (!player.isInfected) setPlayerAnimCallback('hurt', 0, 0);
                    a.hasHit = true;

                    // Lây nhiễm
                    if (!player.isInfected) {
                        player.isInfected = true;
                        player.infectionStartTime = Date.now();
                        console.log('🦠 Whisperer lây nhiễm qua sóng bán nguyệt!');
                    }
                }
            }

            // Xóa khi hết life
            if (a.life <= 0) {
                enemyAttacks.splice(i, 1);
                continue;
            }
        }
    }

    // Va chạm với items
    for (let i = items.length - 1; i >= 0; i--) {
        if (items[i].collected) continue;
        const ix = items[i].x, iy = items[i].y + Math.sin(items[i].bobTimer) * items[i].bobAmp;
        if (Math.sqrt((ppx - ix) ** 2 + (ppy - iy) ** 2) <= 45) collectItem(i);
    }

    // Va chạm đạn player với enemy
    for (let i = projectileEffects.length - 1; i >= 0; i--) {
        const a = projectileEffects[i];
        if (a.hit || a.damage === 0) continue;

        if (a.type === 'laser') {
            if (a.frame === 1) {
                for (let j = 0; j < enemies.length; j++) {
                    const enemy = enemies[j];
                    if (!enemy.alive) continue;
                    if (a.hitEnemies.has(j)) continue;

                    const enemyCenter = { x: enemy.x + enemy.w / 2, y: enemy.y + enemy.h / 2 };
                    const lineStart = { x: a.x, y: a.y };
                    const lineEnd = { x: a.endX, y: a.endY };
                    const dist = pointToLineDistance(enemyCenter, lineStart, lineEnd);

                    if (dist < 35) {
                        enemy.hp -= a.damage;
                        enemy.hurtTimer = 0.2;
                        a.hitEnemies.add(j);
                        if (enemy.hp <= 0) {
                            gameScore += enemy.score;
                            enemiesKilled++;
                            updateScoreDisplay();
                            enemy.alive = false;
                            enemy.animFrame = enemy.totalFrames - 1;
                            enemy.deathTimer = 0.6;
                        }
                    }
                }
                if (boss && boss.alive && !a.hitEnemies.has('boss')) {
                    const bossCenter = { x: boss.x + boss.w / 2, y: boss.y + boss.h / 2 };
                    const lineStart = { x: a.x, y: a.y };
                    const lineEnd = { x: a.endX, y: a.endY };
                    const dist = pointToLineDistance(bossCenter, lineStart, lineEnd);
                    if (dist < 70) {
                        boss.hp -= a.damage;
                        boss.hurtFlash = 0.2;
                        a.hitEnemies.add('boss');
                    }
                }
            }
            continue;
        }

        // Đạn thường (bullet, spread, flame)
        for (let j = 0; j < enemies.length; j++) {
            const enemy = enemies[j];
            if (!enemy.alive) continue;

            const enemyCenter = { x: enemy.x + enemy.w / 2, y: enemy.y + enemy.h / 2 };
            const dist = Math.hypot(a.x - enemyCenter.x, a.y - enemyCenter.y);

            if (dist < a.size / 2 + 20) {
                enemy.hp -= a.damage;
                enemy.hurtTimer = 0.15;
                a.hit = true;
                a.hitTimer = 0.15;
                a.damage = 0;
                a.size = 28;

                if (enemy.hp <= 0 && enemy.alive) {
                    gameScore += enemy.score;
                    enemiesKilled++;
                    updateScoreDisplay();
                    enemy.alive = false;
                    enemy.animFrame = enemy.totalFrames - 1;
                    enemy.deathTimer = 0.6;

                    const dropItem = getRandomItemDrop();
                    if (dropItem) {
                        spawnItem(enemy.x + enemy.w / 2, enemy.y + enemy.h / 2, dropItem);
                    }
                    // ================================================
                }
                break;
            }
        }

        // Boss va chạm
        if (boss && boss.alive && !a.hit) {
            const bossCenter = { x: boss.x + boss.w / 2, y: boss.y + boss.h / 2 };
            const dist = Math.hypot(a.x - bossCenter.x, a.y - bossCenter.y);
            if (dist < a.size / 2 + 45) {
                boss.hp -= a.damage;
                boss.hurtFlash = 0.2;
                a.hit = true;
                a.hitTimer = 0.15;
                a.damage = 0;
                a.size = 32;
            }
        }
    }

    // Va chạm với boss attacks
    for (let i = bossAttacks.length - 1; i >= 0; i--) {
        const a = bossAttacks[i];

        // Cập nhật bán kính cho sóng bán nguyệt
        if (a.type === 'semicircle_wave') {
            const elapsed = (Date.now() - a.startTime) / 1000;
            const progress = Math.min(1, elapsed / a.duration);
            a.currentRadius = 40 + (a.maxRadius - 40) * progress;

            // Xóa khi hết life
            if (a.life <= 0) {
                bossAttacks.splice(i, 1);
                continue;
            }
        }

        // Xử lý sát thương thông thường
        if (player.invincibleTimer <= 0 && !player.isDead) {
            let distToPlayer;
            if (a.isLaser && a.frame === 1) {
                distToPlayer = pointToLineDistance(
                    { x: player.x + player.w / 2, y: player.y + player.h / 2 },
                    { x: a.x, y: a.y }, { x: a.endX, y: a.endY }
                );
            } else {
                distToPlayer = Math.hypot(a.x - (player.x + player.w / 2), a.y - (player.y + player.h / 2));
            }
            const hitRadius = a.isLaser ? 25 : (a.size / 2 + 30);
            if (distToPlayer < hitRadius && a.damage > 0) {
                player.hp -= a.damage;
                player.invincibleTimer = 0.8;
                if (!player.isInfected) setPlayerAnimCallback('hurt', 0, 0);
                if (a.type !== 'toxic' && a.type !== 'pulse' && a.type !== 'soundwave') {
                    bossAttacks.splice(i, 1);
                }
            }
        }

        // Xử lý toxic pool damage over time
        if (a.type === 'toxic' && a.damageOverTime && player.invincibleTimer <= 0 && !player.isDead) {
            const distToPlayer = Math.hypot(a.x - (player.x + player.w / 2), a.y - (player.y + player.h / 2));
            if (distToPlayer < a.size / 2 + 20) {
                player.hp -= a.damage * dt * 60;
                player.invincibleTimer = 0.2;
                if (!player.isInfected) setPlayerAnimCallback('hurt', 0, 0);
            }
        }

        // Xóa attack nếu hết life hoặc ra khỏi màn hình
        if (a.life <= 0 || a.x < -100 || a.x > stageWidth + 100 || a.y < -100 || a.y > CANVAS_HEIGHT + 100) {
            if (a.onHit) a.onHit();
            bossAttacks.splice(i, 1);
        }
    }
}

function pointToLineDistance(point, lineStart, lineEnd) {
    const A = point.x - lineStart.x;
    const B = point.y - lineStart.y;
    const C = lineEnd.x - lineStart.x;
    const D = lineEnd.y - lineStart.y;
    const dot = A * C + B * D;
    const len2 = C * C + D * D;
    let param = -1;
    if (len2 !== 0) param = dot / len2;
    let xx, yy;
    if (param < 0) { xx = lineStart.x; yy = lineStart.y; }
    else if (param > 1) { xx = lineEnd.x; yy = lineEnd.y; }
    else { xx = lineStart.x + param * C; yy = lineStart.y + param * D; }
    const dx = point.x - xx;
    const dy = point.y - yy;
    return Math.sqrt(dx * dx + dy * dy);
}

// ==================== UPDATE HUD ELEMENTS ====================
function updateHUD() {
    const hpPercent = (player.hp / player.maxHp) * 100;
    const hpFill = document.getElementById('hp-bar-fill');
    const hpText = document.getElementById('hp-text');
    if (hpFill) hpFill.style.width = Math.max(0, Math.min(100, hpPercent)) + '%';
    if (hpText) hpText.textContent = Math.round(hpPercent) + '%';

    const infectionFill = document.getElementById('infection-bar-fill');
    const infectionText = document.getElementById('infection-text');
    if (infectionFill) infectionFill.style.width = Math.max(0, Math.min(100, infectionLevel)) + '%';
    if (infectionText) infectionText.textContent = Math.round(infectionLevel) + '%';

    const livesSpan = document.getElementById('lives-count');
    if (livesSpan) livesSpan.textContent = 'x' + player.lives;

    const bombSpan = document.getElementById('bomb-count');
    if (bombSpan) bombSpan.textContent = 'x' + player.bombCount;

    const stageSpan = document.getElementById('stage-label');
    if (stageSpan) {
        const stageId = getStageFromURL();
        const stageNames = { 1: 'THÀNH PHỐ', 2: 'CĂN CỨ NGẦM', 3: 'THÁC ĐỘC TỐ', 4: 'XƯỞNG MÁU', 5: 'TÂM ĐỊA NGỤC' };
        stageSpan.textContent = `MÀN ${stageId}: ${stageNames[stageId] || ''}`;
    }

    const statusSpan = document.getElementById('status');
    if (statusSpan) {
        if (player.hp <= 0) statusSpan.textContent = '💀 GAME OVER';
        else if (boss && boss.alive) statusSpan.textContent = '🔥 ĐANG CHIẾN VỚI BOSS';
        else statusSpan.textContent = '🎮 ĐANG CHƠI';
    }

    const warningOverlay = document.getElementById('warning-overlay');
    if (warningOverlay) {
        if ((player.hp < 30 && player.hp > 0) || infectionLevel > 70) {
            warningOverlay.classList.add('active');
        } else {
            warningOverlay.classList.remove('active');
        }
    }

    const bossHud = document.getElementById('boss-hud');
    if (bossHud) {
        if (boss && boss.alive) {
            bossHud.classList.add('active');
            const bossBarFill = document.getElementById('boss-bar-fill');
            if (bossBarFill) {
                const bossPercent = (boss.hp / boss.maxHp) * 100;
                bossBarFill.style.width = Math.max(0, Math.min(100, bossPercent)) + '%';
            }
            const bossPhaseSpan = document.getElementById('boss-phase');
            if (bossPhaseSpan) bossPhaseSpan.textContent = `PHASE ${boss.phase || 1}`;
        } else {
            bossHud.classList.remove('active');
        }
    }
}

// ==================== GAME LOOP ====================
let lastTime = 0;

function gameLoop(ts) {
    requestAnimationFrame(gameLoop);
    if (!lastTime) { lastTime = ts; return; }
    const dt = Math.min((ts - lastTime) / 1000, 0.05);
    lastTime = ts;

    if (!isPaused && !isGameOver && !isVictory) {
        updatePlayer(player, dt, GROUND_Y, enemies, boss, items, spawnItem, setPlayerAnimCallback, fireWeapon, stageWidth);
        updateEnemies(dt, player);
        updateBoss(dt, player);
        updateBossDeath(dt);
        updateCollisions(dt, player);
        checkHazardCollision(player, dt);
        updateEffects(dt, player, enemies, boss, GROUND_Y, imgs, stageWidth);
        updateMapElementsAnimation(dt);

        checkSpawnEnemies(player.x);
        checkBossSpawn(player.x, getStageFromURL());
        checkPortal();

        for (const item of items) {
            item.bobTimer += dt * item.bobSpd;
            item.glowTimer += dt * 3;
            item.life -= dt;
        }
        for (let i = items.length - 1; i >= 0; i--) {
            if (items[i].life <= 0 && !items[i].collected) items.splice(i, 1);
        }

        updateCamera();

        if (player.hp <= 0 && !player.isDead && !isGameOver) {
            // Chỉ gọi animation chết, không set game over ngay
            setPlayerAnimCallback('death', 0, 0);
        }
    }

    renderGame(ctx, player, enemies, boss, items, projectileEffects, bossAttacks, particles, effects, groundEffects, overlays,
        imgs, animConfig, GROUND_Y, infectionLevel, shieldActive, shieldFrame, powerUpActive, powerUpFrame,
        transitionState, transitionFrame, WEAPONS, CANVAS_WIDTH, CANVAS_HEIGHT, camera, mapElements, stageWidth, portal);

    updateHUD();
}


// Hàm lấy dữ liệu cốt truyện theo màn
function getStageStoryData(stageId) {
    const stories = {
        1: {
            title: "MÀN 1: THÀNH PHỐ CHẠNG VẠNG",
            boss: "Trực Thăng Nhiễm Nấm",
            objective: "Tiêu diệt 10 kẻ địch → Đối đầu với boss",
            warning: "CẢNH BÁO: Sương Miasma trong khu vực thấp. Nguy cơ lây nhiễm: THẤP",
            story: [
                "Màn đêm vĩnh cửu bao trùm thành phố.",
                "Xác người bị mạng nấm dính chặt vào tường...",
                "Lính Red Talon đã bị nấm ăn mòn một phần, nhưng chúng vẫn chiến đấu.",
                "",
                "Những bóng đen bất ngờ lao ra từ đống đổ nát.",
                "\"Xác sống\" - những nạn nhân của Miasma - tấn công bất kỳ ai còn sống.",
                "",
                "Bầu trời vang lên tiếng cánh quạt trực thăng...",
                "Một thứ gì đó khổng lồ đang tiến đến từ phía chân trời.",
                "Đó không phải trực thăng bình thường - nó bị nhiễm nấm hoàn toàn."
            ]
        },
        2: {
            title: "MÀN 2: CĂN CỨ NGẦM",
            boss: "Xe Tăng Nhện",
            objective: "Tiêu diệt 10 kẻ địch → Tiêu diệt Xe Tăng Nhện",
            warning: "CẢNH BÁO: Mật độ Miasma trung bình. Nguy cơ lây nhiễm: TRUNG BÌNH",
            story: [
                "Căn cứ ngầm của Red Talon - nơi diễn ra những thí nghiệm kinh hoàng nhất.",
                "Hành lang trơn trượt bởi máu đen và chất nhầy không rõ nguồn gốc.",
                "",
                "Các bồn thủy tinh vỡ tan, bên trong chứa nội tạng người...",
                "và những thứ không còn là người nữa.",
                "",
                "\"Người thì thầm\" - sinh vật không mặt với làn da tái nhợt...",
                "Chúng không tấn công trực tiếp, mà thì thầm vào tai bạn.",
                "Một lời thì thầm cũng đủ để Miasma xâm nhập tâm trí.",
                "",
                "Sâu trong hầm tối, tiếng động cơ gầm rú vọng ra.",
                "Xe Tăng Nhện - vũ khí lai giữa cơ khí và sinh học - đang chờ đợi."
            ]
        },
        3: {
            title: "MÀN 3: THÁC ĐỘC TỐ",
            boss: "Khối Thịt Ký Sinh",
            objective: "Tiêu diệt 10 kẻ địch → Hạ gục Khối Thịt Ký Sinh",
            warning: "CẢNH BÁO: Mật độ Miasma cao! Nguy cơ lây nhiễm: CAO",
            story: [
                "Đầm lầy nấm mốc với sương Miasma dày đặc đến mức không thể nhìn rõ.",
                "Từng bước chân tạo ra tiếng lép nhép trên thảm nấm thối rữa.",
                "",
                "Cây cối ở đây đã mọc đầy MẮT - chúng NHÌN bạn từ mọi phía.",
                "Đôi khi bạn nghe thấy tiếng khóc trẻ con từ gốc cây xa.",
                "",
                "Trung tâm đầm lầy, một khối thịt khổng lồ đang co bóp nhịp nhàng.",
                "Đó là Khối Thịt Ký Sinh - nơi Miasma sinh sôi mạnh nhất."
            ]
        },
        4: {
            title: "MÀN 4: XƯỞNG MÁU",
            boss: "Tay Đập Đôi",
            objective: "Tiêu diệt 12 kẻ địch → Đập tan Tay Đập Đôi",
            warning: "CẢNH BÁO: KHẨN CẤP! Miasma đã ngấm vào máy móc. Nguy cơ lây nhiễm: RẤT CAO",
            story: [
                "Nhà máy chế biến thịt... nhưng nguyên liệu không phải gia súc.",
                "Băng chuyền chở xác người, vẫn còn nguyên quân phục.",
                "",
                "Máy cắt, máy băm, máy ép - tất cả đều vận hành tự động.",
                "",
                "Bức tường rung lên từng hồi. \"TAY ĐẬP ĐÔI\" - hai cánh tay cơ khí khổng lồ.",
                "ĐỪNG ĐỨNG YÊN QUÁ LÂU."
            ]
        },
        5: {
            title: "MÀN 5: TÂM ĐỊA NGỤC RED TALON",
            boss: "Tim Tổ Ong",
            objective: "Tiêu diệt 15 kẻ địch → Phá hủy trái tim của Red Talon",
            warning: "CẢNH BÁO: Miasma bão hòa. Chip phản xạ không thể lọc hết. Nguy cơ lây nhiễm: TỬ VONG",
            story: [
                "Tử cung khổng lồ - trái tim và bộ não của Red Talon.",
                "Bạn đã đi quá sâu. Không còn đường lui.",
                "",
                "Tường thịt co bóp như cơ hoành, mỗi lần thở ra lại phun sương Miasma.",
                "Khuôn mặt người lốm đốm trên vách - họ kêu cứu, nhưng đã hóa thạch từ lâu.",
                "",
                "TIM TỔ ONG - trái tim của cơn ác mộng. Đập cùng nhịp với nỗi sợ của bạn.",
                "Phá hủy nó... hoặc biến thành một phần của nó mãi mãi."
            ]
        }
    };
    return stories[stageId] || stories[1];
}

let isIntroShowing = false;

function showGameIntro(stageId) {
    // Nếu đang hiển thị intro thì không tạo mới
    if (isIntroShowing) return;
    isIntroShowing = true;

    const storyData = getStageStoryData(stageId);

    const modal = document.createElement('div');
    modal.className = 'intro-modal';
    modal.style.cssText = `
        position: fixed; top: 0; left: 0; width: 100%; height: 100%;
        background: rgba(0,0,0,0.95); z-index: 4000;
        display: flex; justify-content: center; align-items: center;
        backdrop-filter: blur(8px); font-family: 'Press Start 2P', monospace;
    `;
    modal.innerHTML = `
        <div style="background: linear-gradient(135deg, #0a0000 0%, #1a0505 100%);
                    border: 3px solid #ff0000; max-width: 700px; width: 90%;
                    padding: 30px; position: relative; box-shadow: 0 0 50px rgba(255,0,0,0.3);">
            <div style="font-size: 14px; color: #ff0000; text-align: center; margin-bottom: 25px;
                        border-bottom: 1px solid #f00; padding-bottom: 12px;">
                ${storyData.title}
            </div>
            <div style="font-size: 10px; line-height: 1.8; color: #ccc; margin: 20px 0;
                        max-height: 400px; overflow-y: auto; padding: 10px;">
                ${storyData.story.map(p => p === '' ? '<br>' : `<p>${p}</p>`).join('')}
                <div style="background: rgba(255,0,0,0.1); border-left: 3px solid #f00; padding: 12px; margin: 15px 0;">
                    <span style="color:#ff8888;">🔴 BOSS: ${storyData.boss}</span>
                </div>
                <div style="background: rgba(0,0,0,0.5); padding: 12px; text-align: center; border: 1px dashed #ff6600;">
                    🎯 MỤC TIÊU: ${storyData.objective}
                </div>
                <div style="background: rgba(255,102,0,0.1); border-left: 3px solid #ff6600; padding: 12px; margin-top: 15px;">
                    <span style="color:#ffaa44;">⚠️ ${storyData.warning}</span>
                </div>
                <div style="margin-top: 20px; text-align: center; color: #ff6666; font-style: italic;">
                    "CHIẾN ĐẤU BẰNG CHÍNH ĐÔI TAY CỦA BẠN"
                </div>
            </div>
            <div style="display: flex; gap: 15px; justify-content: center; margin-top: 20px;">
                <button id="intro-continue-btn" style="padding: 10px 25px; background: #8b0000; color: #fff;
                    border: 1px solid #ff0000; font-family: 'Press Start 2P', monospace; font-size: 10px;
                    cursor: pointer;">▶ VÀO TRẬN</button>
            </div>
            <div style="position: absolute; bottom: 0; left: 0; right: 0; height: 3px;
                        background: linear-gradient(90deg, transparent, #f00, #800, transparent);
                        animation: drip 2s infinite;"></div>
        </div>
    `;

    document.body.appendChild(modal);

    const startBtn = modal.querySelector('#intro-continue-btn');
    startBtn.onclick = () => {
        modal.remove();
        isIntroShowing = false;
        startGameImmediately(stageId);
    };
}

function startGameImmediately(stageId) {
    // Cập nhật số lượng quái cần tiêu diệt theo màn
    enemiesPerStage = 8 + stageId;

    loadMapElements(stageId);
    loadSpawnZones(stageId);

    // Reset trạng thái
    isTransitioning = false;
    stageCompleted = false;
    bossSpawned = false;
    boss = null;
    portal = null;
    enemies = [];
    enemyAttacks = [];
    enemiesKilled = 0;

    // ========== RESET EFFECT BIẾN ==========
    bossAttacks = [];
    projectileEffects = [];
    particles = [];
    effects = [];
    groundEffects = [];
    overlays = [];
    shieldActive = false;
    shieldTimer = 0;
    powerUpActive = false;
    powerUpTimer = 0;
    infectionLevel = 0;

    // Reset vị trí player
    player = createPlayer();
    window.player = player;
    player.x = 200;
    player.y = PLAYER_Y;
    player.hp = player.maxHp;
    player.isDead = false;
    player.isInfected = false;
    player.invincibleTimer = 2.0;

    const warningOverlay = document.getElementById('warning-overlay');
    if (warningOverlay) warningOverlay.classList.remove('active');

    const pauseOverlay = document.getElementById('pause-overlay');
    if (pauseOverlay) pauseOverlay.classList.remove('active');

    const gameoverOverlay = document.getElementById('gameover-overlay');
    if (gameoverOverlay) gameoverOverlay.classList.remove('active');

    const victoryOverlay = document.getElementById('victory-overlay');
    if (victoryOverlay) victoryOverlay.classList.remove('active');

    setupInput();

    updateScoreDisplay();
    updateHUD();

    // ========== KHỞI TẠO GESTURE CONTROLLER ==========
    if (!window.gestureController) {
        console.log('🎮 Initializing gesture controller...');
        window.gestureController = new GestureController({
            frameRate: 10,
            quality: 0.5,
            videoWidth: 320,
            videoHeight: 240,
            onGestureUpdate: (data) => {
                // Gesture data is applied in applyGestureToGlobalPlayer
            },
            onError: (err) => {
                console.warn('Gesture error:', err);
            }
        });
        window.gestureController.init();
    } else if (!window.gestureController.isRunning) {
        // If already initialized but not running, start it
        console.log('🎮 Starting existing gesture controller...');
        window.gestureController.toggle();
    }

    // Hiển thị thông báo gesture đã bật
    const statusSpan = document.getElementById('status');
    if (statusSpan) {
        statusSpan.textContent = '🖐️ GESTURE READY';
        statusSpan.style.color = '#0f0';
        setTimeout(() => {
            if (!isPaused) {
                statusSpan.textContent = '🎮 ĐANG CHƠI';
                statusSpan.style.color = '#0f0';
            }
        }, 2000);
    }

    initAudio();           // Khởi tạo audio
    startBGM(stageId);     // Bắt đầu nhạc nền theo màn

    setTimeout(() => {
        spawnItem(200, GROUND_Y - 100, 'M');
        spawnItem(320, GROUND_Y - 100, 'S');
    }, 1500);

    requestAnimationFrame(gameLoop);
}

function startGame() {
    console.log('🎮 Game started!');
    const stageId = getStageFromURL();

    // Cập nhật số lượng quái cần tiêu diệt theo màn
    enemiesPerStage = 8 + stageId;

    // Kiểm tra xem có flag skip_intro không (đã xem từ stage_select)
    const urlParams = new URLSearchParams(window.location.search);
    const skipIntro = urlParams.get('skip_intro') === 'true';

    // NẾU LÀ MÀN 1 VÀ CHƯA XEM CỐT TRUYỆN MỞ ĐẦU
    if (stageId === 1 && !skipIntro) {
        const hasSeenOpening = localStorage.getItem('opening_seen');
        if (!hasSeenOpening) {
            if (window.opener && window.opener.GameProgress) {
                window.opener.GameProgress.showOpeningStory();
                setTimeout(() => {
                    if (!skipIntro) showGameIntro(stageId);
                }, 100);
            } else if (window.GameProgress) {
                window.GameProgress.showOpeningStory();
                setTimeout(() => {
                    if (!skipIntro) showGameIntro(stageId);
                }, 100);
            } else {
                if (!skipIntro) showGameIntro(stageId);
                else startGameImmediately(stageId);
            }
        } else {
            if (!skipIntro) showGameIntro(stageId);
            else startGameImmediately(stageId);
        }
    }
    // MÀN KHÁC HOẶC CÓ SKIP
    else {
        if (!skipIntro) {
            showGameIntro(stageId);
        } else {
            startGameImmediately(stageId);
        }
    }

    loadMapElements(stageId);
    loadSpawnZones(stageId);

    const warningOverlay = document.getElementById('warning-overlay');
    if (warningOverlay) warningOverlay.classList.remove('active');

    const pauseOverlay = document.getElementById('pause-overlay');
    if (pauseOverlay) pauseOverlay.classList.remove('active');

    const gameoverOverlay = document.getElementById('gameover-overlay');
    if (gameoverOverlay) gameoverOverlay.classList.remove('active');

    const victoryOverlay = document.getElementById('victory-overlay');
    if (victoryOverlay) victoryOverlay.classList.remove('active');

    setupInput();

    updateScoreDisplay();
    updateHUD();

    setTimeout(() => {
        spawnItem(200, LANE_Y.MIDDLE - 48, 'M');
        spawnItem(320, LANE_Y.MIDDLE - 48, 'S');
    }, 1500);

    requestAnimationFrame(gameLoop);
}


window.gameClient = {
    resume: resume,
    pause: pause,
    quit: quit,
    togglePause: togglePause
};