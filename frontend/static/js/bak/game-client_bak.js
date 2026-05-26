/**
 * CONTRA: HỒNG THỦY KÝ SINH - Main Client
 */

// ==================== GAME CLIENT ====================
class GameClient {
    constructor() {
        this.canvas = document.getElementById('gc');
        this.ctx = this.canvas.getContext('2d');
        this.ctx.imageSmoothingEnabled = false;

        this.gameState = new GameState();
        this.spriteManager = new SpriteManager();
        this.renderEngine = new RenderEngine(this.canvas, this.ctx, this.gameState, this.spriteManager);
        this.hudManager = new HUDManager(this.gameState);

        this.socket = null;
        this.connected = false;
        this.mouseX = VW / 2;
        this.mouseY = VH / 2;
        this.mouseDown = false;

        this.lastTime = 0;
        this.fps = 0;
        this.frames = 0;
        this.fpsTimer = 0;

        this.inputSendTimer = 0;
        this.loadingComplete = false;
        this.gameStarted = false;
        this.introActive = false;

        // Bind methods
        this.loop = this.loop.bind(this);
    }

    // ==================== INITIALIZATION ====================
    init() {
        console.log('🚀 GameClient.init() called');

        this.resize();
        window.addEventListener('resize', () => this.resize());
        this.setupInput();

        // Show loading screen immediately
        const loadingScreen = document.getElementById('loading-screen');
        if (loadingScreen) {
            loadingScreen.style.display = 'flex';
            loadingScreen.style.opacity = '1';
        }

        // Update status
        this.hudManager.updateStatus('📦 ĐANG TẢI...', '#ff0');

        // Setup sprite loading callbacks
        const self = this;
        this.spriteManager.onProgress = (loaded, total, key) => {
            const percent = Math.round((loaded / total) * 100);
            self.hudManager.updateLoadingProgress(percent, 'ĐANG TẢI... ' + percent + '%');
        };

        this.spriteManager.onComplete = () => {
            console.log('✅ ALL SPRITES LOADED!');
            self.hudManager.updateLoadingProgress(100, 'HOÀN TẤT!');
            self.loadingComplete = true;

            // Connect to server (or go offline)
            self.connectServer();

            // Wait then hide loading
            setTimeout(() => {
                self.hideLoadingScreen();
            }, 800);
        };

        window.G.gameState = this.gameState;
        window.G.player = this.gameState.player;
        window.G.enemies = this.gameState.enemies;
        window.G.bullets = this.gameState.bullets;
        window.G.items = this.gameState.items;
        window.G.boss = this.gameState.boss;
        window.G.camera = this.gameState.camera;
        window.G.stage = this.gameState.stage;

        // Start loading images
        console.log('📦 Starting sprite loading...');
        this.spriteManager.loadAll();
    }

    resize() {
        const canvas = this.canvas;
        const container = canvas.parentElement;

        // Tính toán tỷ lệ
        const targetAspect = VW / VH;
        const windowAspect = window.innerWidth / window.innerHeight;

        let displayWidth, displayHeight;

        if (windowAspect > targetAspect) {
            // Cửa sổ rộng hơn -> fit theo chiều cao
            displayHeight = window.innerHeight;
            displayWidth = displayHeight * targetAspect;
        } else {
            // Cửa sổ cao hơn -> fit theo chiều rộng
            displayWidth = window.innerWidth;
            displayHeight = displayWidth / targetAspect;
        }

        canvas.style.width = displayWidth + 'px';
        canvas.style.height = displayHeight + 'px';
        canvas.style.position = 'absolute';
        canvas.style.top = '50%';
        canvas.style.left = '50%';
        canvas.style.transform = 'translate(-50%, -50%)';
        canvas.width = window.innerWidth;
canvas.height = window.innerHeight;
    }

    // ==================== LOADING ====================
    hideLoadingScreen() {
        console.log('🔄 Hiding loading screen...');
        const loadingScreen = document.getElementById('loading-screen');

        if (!loadingScreen) {
            console.warn('⚠️ Loading screen not found, starting game');
            this.startGame();
            return;
        }

        loadingScreen.style.opacity = '0';
        loadingScreen.style.transition = 'opacity 0.5s ease';

        const self = this;
        setTimeout(() => {
            loadingScreen.style.display = 'none';
            console.log('✅ Loading screen hidden');
            self.startGame();
        }, 500);
    }

    // ==================== GAME START ====================
    startGame() {
        if (this.gameStarted) return;
        console.log('🎮 Starting game sequence...');

        // Reset game state completely
        this.gameState = new GameState();
        this.renderEngine.G = this.gameState;
        this.hudManager.G = this.gameState;
        this.hudManager.hideAllOverlays();

        // Show stage intro then start loop
        const self = this;
        this.showStageIntro(() => {
            self.gameStarted = true;
            console.log('🎮 Game loop started!');
            self.lastTime = performance.now();
            requestAnimationFrame(self.loop);
            self.hudManager.updateStatus('🎮 ĐANG CHƠI', '#0f0');
        });
    }

    // ==================== STAGE INTRO ====================
    showStageIntro(callback) {
        var self = this;
        const stageId = this.getStageFromURL();
        const introTexts = STAGE_INTROS[stageId] || STAGE_INTROS[1];
        const introBar = document.getElementById('intro-bar');
        const textEl = document.getElementById('intro-bar-text');
        const hintEl = document.getElementById('intro-bar-hint');

        // Skip intro if elements missing or no texts
        if (!introBar || !textEl || !introTexts || introTexts.length === 0) {
            console.warn('⚠️ Intro skipped - missing elements');
            callback();
            return;
        }

        console.log('📖 Showing stage intro for stage', stageId);
        this.introActive = true;
        introBar.style.display = 'flex';
        textEl.textContent = '';
        if (hintEl) hintEl.textContent = '';

        var lineIndex = 0;
        var charIndex = 0;
        var isTyping = false;
        var introComplete = false;

        // Create start button
        const startBtn = document.createElement('button');
        startBtn.innerHTML = '<span style="font-size:16px;margin-right:8px;">▶</span> BẮT ĐẦU';
        startBtn.style.cssText = `
            padding: 12px 35px; margin-top: 15px;
            font-family: 'Press Start 2P', monospace; font-size: 11px;
            background: linear-gradient(180deg, #cc0000, #660000);
            color: #fff; border: 2px solid #ff4444;
            cursor: pointer; text-shadow: 0 0 5px #ff0000;
            transition: all 0.3s; letter-spacing: 2px;
        `;

        function updateHint(msg) {
            if (hintEl) hintEl.textContent = msg;
        }

        function typeLine() {
            if (lineIndex >= introTexts.length) {
                textEl.innerHTML = '';
                textEl.appendChild(startBtn);
                updateHint('🔥 Sẵn sàng chiến đấu! 🔥');
                isTyping = false;
                introComplete = true;
                return;
            }

            isTyping = true;
            charIndex = 0;
            textEl.textContent = '';
            updateHint('(Nhấn ENTER/SPACE để bỏ qua)');
            typeNextChar();
        }

        function typeNextChar() {
            if (!isTyping) return;

            var currentLine = introTexts[lineIndex];
            if (!currentLine) {
                lineIndex++;
                typeLine();
                return;
            }

            if (charIndex < currentLine.length) {
                textEl.textContent += currentLine[charIndex];
                charIndex++;
                var delay = 25;
                var char = currentLine[charIndex - 1];
                if (char === '.' || char === '!' || char === '?') delay = 150;
                else if (char === ',' || char === ';') delay = 80;
                setTimeout(typeNextChar, delay);
            } else {
                isTyping = false;
                updateHint('Nhấn ENTER/SPACE/CLICK (' + (lineIndex + 1) + '/' + introTexts.length + ')');
            }
        }

        function nextLine() {
            if (isTyping) {
                isTyping = false;
                textEl.textContent = introTexts[lineIndex] || '';
                updateHint('Nhấn ENTER/SPACE/CLICK (' + (lineIndex + 1) + '/' + introTexts.length + ')');
                return;
            }

            if (introComplete) {
                finishIntro();
                return;
            }

            lineIndex++;

            if (lineIndex >= introTexts.length) {
                textEl.innerHTML = '';
                textEl.appendChild(startBtn);
                updateHint('🔥 Sẵn sàng chiến đấu! 🔥');
                introComplete = true;
                return;
            }

            typeLine();
        }

        function finishIntro() {
            if (introComplete && !isTyping) {
                cleanup();
                callback();
            }
        }

        function skipHandler(e) {
            if (e.key === 'Enter' || e.key === ' ') {
                e.preventDefault();
                if (introComplete && !isTyping) {
                    finishIntro();
                } else {
                    nextLine();
                }
            }
            if (e.key === 'Escape') {
                e.preventDefault();
                cleanup();
                callback();
            }
        }

        function clickHandler(e) {
            if (e.target === startBtn) return;
            if (introComplete && !isTyping) {
                finishIntro();
            } else {
                nextLine();
            }
        }

        function cleanup() {
            document.removeEventListener('keydown', skipHandler);
            document.removeEventListener('click', clickHandler);
            introBar.style.display = 'none';
            self.introActive = false;
        }

        startBtn.addEventListener('click', function (e) {
            e.stopPropagation();
            finishIntro();
        });

        document.addEventListener('keydown', skipHandler);
        document.addEventListener('click', clickHandler);

        // Start typing
        typeLine();
    }

    getStageFromURL() {
        const params = new URLSearchParams(window.location.search);
        const stage = parseInt(params.get('stage'));
        return (stage >= 1 && stage <= 5) ? stage : 1;
    }

    // ==================== INPUT ====================
    setupInput() {
        const self = this;

        document.addEventListener('keydown', function (e) {
            if (self.introActive) return;

            const key = e.key.toLowerCase();
            if (!self.gameState || !self.gameState.player) return;
            self.gameState.player.keys[key] = true;

            if (key === 'q') self.gameState.switchWeapon();
            if (key === '1') self.gameState.giveWeapon('M');
            if (key === '2') self.gameState.giveWeapon('S');
            if (key === '3') self.gameState.giveWeapon('L');
            if (key === '4') self.gameState.giveWeapon('F');
            if (key === '5') self.gameState.giveWeapon('X');
            if (key === '6') self.gameState.giveWeapon('R');

            if (key === 'j') {
                self.gameState.player.isShooting = true;
                self.gameState.player.shootRow = 0;
                self.gameState.setPlayerAnim('shoot');
                self.gameState.fireWeapon();
            }
            if (key === 'u') {
                self.gameState.player.shootRow = 1;
                self.gameState.setPlayerAnim('shoot');
                self.gameState.fireWeapon();
            }
            if (key === 'n') {
                self.gameState.player.shootRow = 2;
                self.gameState.setPlayerAnim('shoot');
                self.gameState.fireWeapon();
            }

            if (key === 'escape') self.togglePause();

            e.preventDefault();
        });

        document.addEventListener('keyup', function (e) {
            if (self.introActive) return;
            const key = e.key.toLowerCase();
            if (self.gameState && self.gameState.player) {
                self.gameState.player.keys[key] = false;
            }
            if (key === 'j' && self.gameState && self.gameState.player) {
                self.gameState.player.isShooting = false;
            }
            e.preventDefault();
        });

        // Mouse
        this.canvas.addEventListener('mousemove', function (e) {
            const rect = self.canvas.getBoundingClientRect();
            self.mouseX = (e.clientX - rect.left) * (VW / rect.width);
            self.mouseY = (e.clientY - rect.top) * (VH / rect.height);
            if (window.G) {
                window.G.mouseX = self.mouseX;
                window.G.mouseY = self.mouseY;
            }
        });

        this.canvas.addEventListener('mousedown', function (e) {
            if (self.introActive) return;
            self.mouseDown = true;
            if (window.G) window.G.mouseDown = true;

            if (!self.gameState || !self.gameState.player) return;
            const p = self.gameState.player;
            const rect = self.canvas.getBoundingClientRect();
            const canvasY = (e.clientY - rect.top) * (VH / rect.height);

            if (canvasY < p.y + p.h / 2 - 20) self.gameState.player.shootRow = 1;
            else if (canvasY > p.y + p.h / 2 + 20) self.gameState.player.shootRow = 2;
            else self.gameState.player.shootRow = 0;

            self.gameState.setPlayerAnim('shoot');
            self.gameState.fireWeapon();
        });

        this.canvas.addEventListener('mouseup', function () {
            self.mouseDown = false;
            if (window.G) window.G.mouseDown = false;
        });

        this.canvas.addEventListener('contextmenu', function (e) { e.preventDefault(); });
    }

    // ==================== NETWORKING ====================
    connectServer() {
        if (typeof io === 'undefined') {
            console.warn('⚠️ Socket.IO not loaded, running in offline mode');
            this.connected = true;
            if (window.G) window.G.connected = true;
            this.hudManager.updateStatus('🎮 OFFLINE MODE', '#ff0');
            return;
        }

        const self = this;
        this.socket = io(window.location.origin, { transports: ['websocket', 'polling'] });

        this.socket.on('connect', () => {
            console.log('✅ Connected to server');
            self.connected = true;
            if (window.G) window.G.connected = true;
            self.hudManager.updateStatus('🎮 ONLINE', '#0f0');

            // Auto-start game when connected
            const stageId = self.getStageFromURL();
            setTimeout(() => {
                self.socket.emit('start_game', { difficulty: 'NORMAL', stage_id: stageId });
            }, 500);
        });

        this.socket.on('disconnect', () => {
            console.log('❌ Disconnected from server');
            self.connected = false;
            if (window.G) window.G.connected = false;
            self.hudManager.updateStatus('❌ OFFLINE', '#f00');
        });

        // **CRITICAL**: Handle game_state updates from server
        this.socket.on('game_state', (data) => {
            if (!data || !self.gameState) return;

            // Normalize and merge player data
            if (data.player) {
                const serverPlayer = data.player;
                const p = self.gameState.player;

                // Update position
                if (serverPlayer.x !== undefined) p.x = serverPlayer.x;
                if (serverPlayer.y !== undefined) p.y = serverPlayer.y;
                if (serverPlayer.vx !== undefined) p.vx = serverPlayer.vx;
                if (serverPlayer.vy !== undefined) p.vy = serverPlayer.vy;

                // Update state
                if (serverPlayer.health !== undefined) p.hp = serverPlayer.health;
                if (serverPlayer.is_grounded !== undefined) p.onGround = serverPlayer.is_grounded;

                // Normalize facing: "RIGHT" -> 1, "LEFT" -> -1
                if (serverPlayer.facing) {
                    p.facing = serverPlayer.facing === "LEFT" ? -1 : 1;
                }

                // Update animation
                if (serverPlayer.animation) {
                    p.anim = serverPlayer.animation;
                    if (!p.animState || p.animState.spriteKey !== `player_${serverPlayer.animation}`) {
                        p.animState = new AnimationState(`player_${serverPlayer.animation}`);
                    }
                }
                if (serverPlayer.animation_frame !== undefined) {
                    p.animState.currentFrame = serverPlayer.animation_frame;
                }

                // Infection
                if (serverPlayer.infection !== undefined) {
                    p.infection = serverPlayer.infection;
                    p.isInfected = serverPlayer.infection_stage && serverPlayer.infection_stage !== "CLEAN";
                }

                // Weapons
                if (serverPlayer.current_weapon) {
                    p.currentWeapon = serverPlayer.current_weapon;
                }
                if (serverPlayer.weapons) {
                    p.weapons = serverPlayer.weapons;
                }
                if (serverPlayer.bombs !== undefined) {
                    p.bombCount = serverPlayer.bombs;
                }

                // Invincibility
                if (serverPlayer.is_invincible !== undefined) {
                    p.invincibleTimer = serverPlayer.is_invincible ? 0.5 : 0;
                }
            }

            if (data.enemies) self.gameState.enemies = data.enemies;
            if (data.bullets) self.gameState.bullets = data.bullets;
            if (data.items) self.gameState.items = data.items;
            if (data.boss) {
                if (data.boss.is_alive) {
                    self.gameState.boss = data.boss;
                } else {
                    self.gameState.boss = null;
                }
            }
            if (data.camera) self.gameState.camera = { ...self.gameState.camera, ...data.camera };
            if (data.stage) self.gameState.stage = { ...self.gameState.stage, ...data.stage };
            if (data.effects) self.gameState.effects = { ...self.gameState.effects, ...data.effects };
            if (data.hud) {
                self.gameState.hud = { ...self.gameState.hud, ...data.hud };
                self.hudManager.update();
            }
        });

        this.socket.on('game_started', (data) => {
            console.log('🎮 Game started, stage:', data.stage);
            self.hudManager.updateStatus('🎮 MÀN ' + (data.stage || 1), '#ff0');
            if (data.game_state) {
                if (data.game_state.player) self.gameState.player = data.game_state.player;
                if (data.game_state.enemies) self.gameState.enemies = data.game_state.enemies;
                if (data.game_state.boss) self.gameState.boss = data.game_state.boss;
                if (data.game_state.hud) self.gameState.hud = data.game_state.hud;
            }
        });

        this.socket.on('game_paused', () => {
            self.pause();
        });

        this.socket.on('game_resumed', () => {
            self.resume();
        });

        this.socket.on('game_over', (data) => {
            console.log('☠️ Game over');
            self.hudManager.showGameOver(data);
        });
    }

    sendInput() {
        if (!this.connected || !this.socket) return;
        this.inputSendTimer++;
        if (this.inputSendTimer % 2 !== 0) return;
        this.socket.emit('player_action', {
            action: 'input',
            params: {
                keys: Object.keys(this.gameState.player.keys).filter(k => this.gameState.player.keys[k]),
                mouseX: Math.round(this.mouseX),
                mouseY: Math.round(this.mouseY),
                mouseDown: this.mouseDown,
            }
        });
    }

    // ==================== GAME CONTROLS ====================
    togglePause() {
        if (this.gameState.paused) {
            this.resume();
        } else {
            this.pause();
        }
    }

    pause() {
        this.gameState.paused = true;
        this.hudManager.showPause();
    }

    resume() {
        this.gameState.paused = false;
        this.hudManager.hidePause();
        this.lastTime = performance.now();
    }

    restart() {
        console.log('🔄 Restarting game...');
        this.hudManager.hideAllOverlays();
        this.gameState = new GameState();
        this.renderEngine.G = this.gameState;
        this.hudManager.G = this.gameState;
        this.gameStarted = false;
        this.startGame();
    }

    quit() {
        window.location.href = '/menu';
    }

    // ==================== GAME LOOP ====================
    update(dt) {
        this.sendInput();
        if (!this.connected) {
            this.gameState.update(dt);
        }
        this.hudManager.update();

        if (this.gameState.gameOver) {
            this.hudManager.showGameOver(this.gameState.hud.score, this.gameState.currentStageId);
        }
        if (this.gameState.victory) {
            this.hudManager.showVictory(this.gameState.hud.score);
        }
    }

    loop(ts) {
        var self = window.gameClient || this;
        requestAnimationFrame(self.loop);

        if (!self.lastTime) {
            self.lastTime = ts;
            return;
        }

        var dt = Math.min((ts - self.lastTime) / 1000, 0.05);
        self.lastTime = ts;

        // FPS counter
        self.frames++;
        self.fpsTimer += dt;
        if (self.fpsTimer >= 1) {
            self.fps = Math.round(self.frames / self.fpsTimer);
            self.frames = 0;
            self.fpsTimer = 0;
            if (window.G) window.G.fps = self.fps;
        }

        // Always render even if paused
        if (self.renderEngine && self.renderEngine.render) {
            self.renderEngine.render();
        }

        // Update if not paused
        if (!self.gameState.paused && !self.gameState.gameOver && !self.gameState.victory) {
            self.update(dt);
        }
    }
}

window.addEventListener('resize', () => this.resize());

// ==================== GLOBAL STATE ====================
window.G = {
    socket: null,
    connected: false,
    canvas: null,
    ctx: null,
    mouseX: VW / 2,
    mouseY: VH / 2,
    mouseDown: false,
    fps: 0,
};

// ==================== INITIALIZATION ====================
window.gameClient = null;

window.addEventListener('load', function () {
    console.log('🟢 Window loaded');
    console.log('   CONTRA: HỒNG THỦY KÝ SINH');
    console.log('   Version 2.0 - Kinh Dị Sinh Tồn');

    window.gameClient = new GameClient();
    window.gameClient.init();

    window.GAME = {
        resume: function () { window.gameClient.resume(); },
        restart: function () { window.gameClient.restart(); },
        quit: function () { window.gameClient.quit(); },
        pause: function () { window.gameClient.pause(); },
        getState: function () { return window.gameClient.gameState; },
        getClient: function () { return window.gameClient; },
    };

    window.G.canvas = window.gameClient.canvas;
    window.G.ctx = window.gameClient.ctx;

    console.log('✅ Game client ready');
});