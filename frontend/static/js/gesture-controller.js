/**
 * CONTRA: HỒNG THỦY KÝ SINH - Gesture Controller
 * Handles webcam capture, frame sending to backend, and receiving gesture commands
 */

class GestureController {
    constructor(options = {}) {
        this.videoElement = null;
        this.canvasElement = null;
        this.stream = null;
        this.isRunning = false;
        this.socket = null;
        this.animationId = null;
        this.frameInterval = null;
        this.isConnected = false;

        // Configuration
        this.frameRate = options.frameRate || 10;
        this.quality = options.quality || 0.5;
        this.videoWidth = options.videoWidth || 320;
        this.videoHeight = options.videoHeight || 240;

        // Callbacks
        this.onGestureUpdate = options.onGestureUpdate || null;
        this.onStatusChange = options.onStatusChange || null;
        this.onError = options.onError || null;

        // Current gesture state
        this.currentGesture = {
            left_hand: null,
            right_hand: null,
            timestamp: 0
        };

        // Debug logging
        this.debugMode = options.debugMode || true;
        this.lastLogTime = 0;
        this.logInterval = 1000; // Log every 1 second

        // UI elements
        this.uiElements = null;
        this.isUIVisible = true;

        // Bind methods
        this.initSocket = this.initSocket.bind(this);
        this.startCamera = this.startCamera.bind(this);
        this.stopCamera = this.stopCamera.bind(this);
        this.captureAndSendFrame = this.captureAndSendFrame.bind(this);
        this.handleGestureData = this.handleGestureData.bind(this);
    }

    /**
     * Create UI elements for gesture control
     */
    createUI() {
        if (this.uiElements) return this.uiElements;

        const container = document.createElement('div');
        container.id = 'gesture-controller-ui';
        container.style.cssText = `
            position: fixed;
            bottom: 20px;
            right: 20px;
            width: 300px;
            background: rgba(0,0,0,0.95);
            border: 2px solid #ff0000;
            border-radius: 8px;
            z-index: 3000;
            font-family: 'Press Start 2P', monospace;
            font-size: 8px;
            backdrop-filter: blur(4px);
            overflow: hidden;
            transition: all 0.3s ease;
        `;

        container.innerHTML = `
            <div style="padding: 8px; background: #8b0000; color: #fff; text-align: center; font-size: 9px; cursor: pointer;" id="gesture-header">
                🖐️ GESTURE CONTROL <span style="float: right;">▼</span>
            </div>
            <div id="gesture-content" style="padding: 8px;">
                <div id="gesture-video-container" style="position: relative; background: #000; border-radius: 4px; overflow: hidden;">
                    <video id="gesture-video" autoplay playsinline muted style="width: 100%; height: auto; transform: scaleX(-1);"></video>
                    <canvas id="gesture-canvas" style="position: absolute; top: 0; left: 0; width: 100%; height: 100%; pointer-events: none;"></canvas>
                </div>
                <div style="display: flex; gap: 8px; margin: 8px 0;">
                    <button id="gesture-toggle-btn" style="flex:1; background: #2a2a2a; color: #0f0; border: 1px solid #0f0; padding: 6px; font-family: monospace; cursor: pointer; font-size: 8px;">⏹ STOP</button>
                    <button id="gesture-calibrate-btn" style="flex:1; background: #2a2a2a; color: #ff0; border: 1px solid #ff0; padding: 6px; font-family: monospace; cursor: pointer; font-size: 8px;">🎯 CALIBRATE</button>
                </div>
                <div id="gesture-status" style="color: #0f0; text-align: center; padding: 4px; background: #0a0a0a; border-radius: 4px; margin-bottom: 4px; font-size: 7px;">
                    🟢 CONNECTED
                </div>
                <div id="gesture-log" style="color: #ffaa00; font-size: 7px; text-align: center; background: #0a0a0a; border-radius: 4px; margin-bottom: 4px; padding: 4px; max-height: 80px; overflow-y: auto;">
                    📝 Gesture log will appear here...
                </div>
                <div id="gesture-info" style="color: #ccc; font-size: 7px; text-align: center; line-height: 1.5;">
                    🖐️ LEFT: ---<br>
                    ✋ RIGHT: ---
                </div>
            </div>
        `;

        document.body.appendChild(container);

        // Toggle collapse
        const header = document.getElementById('gesture-header');
        const content = document.getElementById('gesture-content');
        header.onclick = () => {
            this.isUIVisible = !this.isUIVisible;
            content.style.display = this.isUIVisible ? 'block' : 'none';
            header.innerHTML = this.isUIVisible ? '🖐️ GESTURE CONTROL <span style="float: right;">▼</span>' : '🖐️ GESTURE CONTROL <span style="float: right;">▲</span>';
        };

        const video = document.getElementById('gesture-video');
        const canvas = document.getElementById('gesture-canvas');
        const toggleBtn = document.getElementById('gesture-toggle-btn');
        const calibrateBtn = document.getElementById('gesture-calibrate-btn');
        const statusSpan = document.getElementById('gesture-status');
        const logDiv = document.getElementById('gesture-log');
        const infoSpan = document.getElementById('gesture-info');

        this.uiElements = {
            container,
            video,
            canvas,
            toggleBtn,
            calibrateBtn,
            statusSpan,
            logDiv,
            infoSpan
        };

        return this.uiElements;
    }

    /**
     * Add log message to UI
     */
    addLogMessage(message, type = 'info') {
        if (!this.uiElements?.logDiv) return;

        const colors = {
            info: '#88ccff',
            success: '#88ff88',
            warning: '#ffaa44',
            error: '#ff6666',
            gesture: '#ff88ff',
            action: '#ffaa88'
        };

        const color = colors[type] || colors.info;
        const timestamp = new Date().toLocaleTimeString();
        const logEntry = document.createElement('div');
        logEntry.style.color = color;
        logEntry.style.marginBottom = '2px';
        logEntry.style.borderLeft = `2px solid ${color}`;
        logEntry.style.paddingLeft = '4px';
        logEntry.innerHTML = `[${timestamp}] ${message}`;

        this.uiElements.logDiv.appendChild(logEntry);

        // Keep only last 20 messages
        while (this.uiElements.logDiv.children.length > 20) {
            this.uiElements.logDiv.removeChild(this.uiElements.logDiv.firstChild);
        }

        // Auto scroll to bottom
        this.uiElements.logDiv.scrollTop = this.uiElements.logDiv.scrollHeight;

        // Also log to console
        console.log(`[Gesture] ${message}`);
    }

    /**
     * Initialize Socket.IO connection
     */
    initSocket() {
        if (this.socket && this.socket.connected) {
            return;
        }

        this.addLogMessage('Initializing Socket.IO connection...', 'info');
        const serverUrl = window.location.origin;
        this.socket = io(serverUrl, {
            transports: ['websocket', 'polling'],
            reconnection: true,
            reconnectionAttempts: 10,
            reconnectionDelay: 1000,
            timeout: 10000
        });

        this.socket.on('connect', () => {
            this.addLogMessage('✅ Connected to gesture server', 'success');
            this.isConnected = true;
            this.updateStatus('🟢 CONNECTED', '#0f0');
        });

        this.socket.on('disconnect', () => {
            this.addLogMessage('❌ Disconnected from server', 'error');
            this.isConnected = false;
            this.updateStatus('⚫ DISCONNECTED', '#f00');
        });

        this.socket.on('connect_error', (err) => {
            this.addLogMessage(`Connection error: ${err.message}`, 'error');
            this.updateStatus('🔴 CONNECTION ERROR', '#f00');
        });

        this.socket.on('gesture_response', this.handleGestureData);
        this.socket.on('gesture_update', this.handleGestureData);
        this.socket.on('gesture_data', this.handleGestureData);
    }

    /**
     * Handle gesture data from server
     */
    handleGestureData(data) {
        if (!data) return;

        // Handle different response formats
        let gestureData = data;
        if (data.success === false) {
            this.addLogMessage(`Error: ${data.error}`, 'error');
            return;
        }

        // Extract hand data
        const leftHand = data.left_hand || null;
        const rightHand = data.right_hand || null;

        this.currentGesture = {
            left_hand: leftHand,
            right_hand: rightHand,
            timestamp: data.timestamp || Date.now()
        };

        // Detailed gesture logging
        const now = Date.now();
        if (this.debugMode && (now - this.lastLogTime) >= this.logInterval) {
            this.lastLogTime = now;
            this.logDetailedGesture(leftHand, rightHand, data);
        }

        // Update UI
        this.updateGestureDisplay(data);
        this.updateInfoDisplay(leftHand, rightHand);

        // Callback for game integration
        if (this.onGestureUpdate) {
            this.onGestureUpdate(data);
        }

        // Apply gesture to global player controls
        this.applyGestureToGlobalPlayer(data);

        if (this.debugMode && data.left_hand && data.left_hand.detected) {
            const action = data.left_hand.action;
            if (action === 'MOVE_LEFT' || action === 'MOVE_RIGHT') {
                const speed = Math.abs(data.left_hand.action_value || 0);
                console.log(`🔍 Gesture detected: ${action}, speed: ${Math.round(speed * 100)}%`);
            }
        }
        // Thêm vào cuối hàm handleGestureData, trước dấu đóng ngoặc:
        if (this.debugMode && data.left_hand && data.left_hand.detected) {
            const action = data.left_hand.action;
            const tilt = data.left_hand.tilt_angle;
            if (action === 'MOVE_LEFT' || action === 'MOVE_RIGHT') {
                console.log(`🔍 Gesture: ${action}, tilt: ${tilt}°, speed: ${Math.abs(data.left_hand.action_value || 0)}`);
            } else if (tilt && Math.abs(tilt) > 20) {
                console.log(`🔍 Gesture tilt: ${tilt}°, moving ${tilt < 0 ? 'LEFT' : 'RIGHT'}`);
            }
        }
    }

    /**
     * Log detailed gesture information
     */
    logDetailedGesture(leftHand, rightHand, data) {
        // Log left hand gesture
        if (leftHand && leftHand.detected) {
            let gestureIcon = '';
            let actionText = '';

            switch (leftHand.gesture) {
                case 'FIST':
                    gestureIcon = '✊';
                    if (leftHand.action === 'JUMP') {
                        actionText = 'JUMPING!';
                        this.addLogMessage(`🖐️ LEFT HAND: ${gestureIcon} FIST - ${actionText}`, 'action');
                    } else if (leftHand.action === 'JUMP_COOLDOWN') {
                        actionText = 'JUMP COOLDOWN';
                        this.addLogMessage(`🖐️ LEFT HAND: ${gestureIcon} FIST - ${actionText}`, 'warning');
                    } else {
                        actionText = 'FIST (no action)';
                        this.addLogMessage(`🖐️ LEFT HAND: ${gestureIcon} ${leftHand.gesture}`, 'gesture');
                    }
                    break;
                case 'OPEN_HAND':
                    gestureIcon = '✋';
                    if (leftHand.action === 'MOVE_LEFT') {
                        actionText = `MOVING LEFT (speed: ${Math.round((leftHand.action_value || 0) * 100)}%)`;
                        this.addLogMessage(`🖐️ LEFT HAND: ${gestureIcon} OPEN - ${actionText}`, 'action');
                    } else if (leftHand.action === 'MOVE_RIGHT') {
                        actionText = `MOVING RIGHT (speed: ${Math.round((leftHand.action_value || 0) * 100)}%)`;
                        this.addLogMessage(`🖐️ LEFT HAND: ${gestureIcon} OPEN - ${actionText}`, 'action');
                    } else {
                        actionText = 'OPEN HAND (idle)';
                        this.addLogMessage(`🖐️ LEFT HAND: ${gestureIcon} OPEN - tilt: ${leftHand.tilt_angle}°`, 'gesture');
                    }
                    break;
                default:
                    this.addLogMessage(`🖐️ LEFT HAND: ${leftHand.gesture} - tilt: ${leftHand.tilt_angle}°`, 'info');
            }
        } else {
            // No left hand detected - only log once
            if (this.lastLeftHandState !== false) {
                this.addLogMessage(`🖐️ LEFT HAND: Not detected`, 'warning');
                this.lastLeftHandState = false;
            }
        }

        // Log right hand gesture
        if (rightHand && rightHand.detected) {
            let gestureIcon = '';
            let actionText = '';

            switch (rightHand.gesture) {
                case 'FIST':
                    gestureIcon = '✊';
                    if (rightHand.action === 'SHOOT_STRAIGHT') {
                        actionText = 'SHOOTING STRAIGHT!';
                        this.addLogMessage(`✋ RIGHT HAND: ${gestureIcon} FIST - ${actionText}`, 'action');
                    } else if (rightHand.action === 'SHOOT_UP') {
                        actionText = `SHOOTING UP! (angle: ${Math.round(rightHand.action_value || 0)}°)`;
                        this.addLogMessage(`✋ RIGHT HAND: ${gestureIcon} FIST - ${actionText}`, 'action');
                    } else if (rightHand.action === 'SHOOT_DOWN') {
                        actionText = `SHOOTING DOWN! (angle: ${Math.round(rightHand.action_value || 0)}°)`;
                        this.addLogMessage(`✋ RIGHT HAND: ${gestureIcon} FIST - ${actionText}`, 'action');
                    } else {
                        actionText = 'FIST (ready to shoot)';
                        this.addLogMessage(`✋ RIGHT HAND: ${gestureIcon} ${rightHand.gesture} - tilt: ${rightHand.tilt_angle}°`, 'gesture');
                    }
                    break;
                case 'FINGERS':
                    gestureIcon = '✌️';
                    if (rightHand.action === 'SWITCH_WEAPON_1') {
                        actionText = 'SWITCH TO WEAPON 1!';
                        this.addLogMessage(`✋ RIGHT HAND: ${gestureIcon} 1 FINGER - ${actionText}`, 'action');
                    } else if (rightHand.action === 'SWITCH_WEAPON_2') {
                        actionText = 'SWITCH TO WEAPON 2!';
                        this.addLogMessage(`✋ RIGHT HAND: ${gestureIcon} 2 FINGERS - ${actionText}`, 'action');
                    } else {
                        this.addLogMessage(`✋ RIGHT HAND: ${gestureIcon} ${rightHand.gesture}`, 'gesture');
                    }
                    break;
                default:
                    this.addLogMessage(`✋ RIGHT HAND: ${rightHand.gesture} - tilt: ${rightHand.tilt_angle}°`, 'info');
            }
        } else {
            // No right hand detected - only log once
            if (this.lastRightHandState !== false) {
                this.addLogMessage(`✋ RIGHT HAND: Not detected`, 'warning');
                this.lastRightHandState = false;
            }
        }

        // Log FPS if available
        if (data.fps && data.fps > 0) {
            // Only log FPS occasionally
            if (!this.lastFpsLog || (Date().now - this.lastFpsLog) >= 5000) {
                this.addLogMessage(`📊 Recognition FPS: ${data.fps}`, 'info');
                this.lastFpsLog = Date().now;
            }
        }
    }

    /**
     * Apply gesture commands to global player object
     */
    applyGestureToGlobalPlayer(data) {
        console.log('🎮 applyGestureToGlobalPlayer called with:', {
            left_hand: data.left_hand,
            right_hand: data.right_hand,
            timestamp: data.timestamp
        });

        if (typeof window === 'undefined') return;
        if (!window.player) {
            console.warn('⚠️ Player object not found, will retry...');
            setTimeout(() => this.applyGestureToGlobalPlayer(data), 100);
            return;
        }

        const player = window.player;

        // ==================== LEFT HAND: Movement ====================
        let moveDir = 0;
        let moveApplied = false;

        if (data.left_hand && data.left_hand.detected) {
            const gesture = data.left_hand.gesture;
            const tiltAngle = data.left_hand.tilt_angle || 0;
            const action = data.left_hand.action || 'IDLE';

            // Movement từ OPEN_HAND
            if (gesture === 'OPEN_HAND') {
                if (tiltAngle < -20) {
                    moveDir = -Math.min(1.0, Math.abs(tiltAngle + 20) / 70);
                    moveApplied = true;
                    console.log(`⬅️ Moving LEFT with speed: ${Math.abs(moveDir)}`);
                } else if (tiltAngle > 20) {
                    moveDir = Math.min(1.0, (tiltAngle - 20) / 70);
                    moveApplied = true;
                    console.log(`➡️ Moving RIGHT with speed: ${Math.abs(moveDir)}`);
                }
            }

            // Xử lý action từ server
            if (action === 'MOVE_LEFT') {
                moveDir = -1;
                moveApplied = true;
            } else if (action === 'MOVE_RIGHT') {
                moveDir = 1;
                moveApplied = true;
            }

            // ========== XỬ LÝ NHẢY - SỬA LẠI ==========
            // KHÔNG CẦN DELAY, SET TRỰC TIẾP
            if (gesture === 'FIST') {
                // Khi phát hiện gesture FIST và action là JUMP hoặc JUMP_COOLDOWN
                if (action === 'JUMP') {
                    // Kiểm tra điều kiện nhảy
                    if (player.onGround && !player.isDead) {
                        player.isJumpingFromGesture = true;
                        console.log('🦘 JUMP triggered from gesture! (IMMEDIATE)');
                    } else {
                        console.log('⚠️ Cannot jump: onGround=', player.onGround, 'isDead=', player.isDead);
                    }
                } else if (action === 'JUMP_COOLDOWN') {
                    console.log('⏱️ Jump on cooldown, waiting...');
                }
            }
        }

        player.gestureMoveDir = moveDir;
        player.gestureMoveActive = moveApplied;

        // ==================== RIGHT HAND: Shooting & Weapon Switch ====================
        // THÊM PHẦN NÀY VÀO!

        if (data.right_hand && data.right_hand.detected) {
            const gesture = data.right_hand.gesture;
            const tiltAngle = data.right_hand.tilt_angle || 0;
            const action = data.right_hand.action || 'IDLE';

            console.log(`✋ Right hand detected: gesture=${gesture}, tilt=${tiltAngle}, action=${action}`);

            // XỬ LÝ BẮN (FIST)
            if (gesture === 'FIST') {
                // Lưu góc bắn từ gesture
                player.gestureShootAngle = tiltAngle;

                // Xác định hướng bắn dựa trên action từ server
                if (action === 'SHOOT_STRAIGHT') {
                    player.gestureShootRow = 0;
                    player.isShooting = true;
                    console.log('💥 SHOOT STRAIGHT!');
                } else if (action === 'SHOOT_UP') {
                    player.gestureShootRow = 1;
                    player.isShooting = true;
                    console.log(`💥 SHOOT UP! angle: ${tiltAngle}°`);
                } else if (action === 'SHOOT_DOWN') {
                    player.gestureShootRow = 2;
                    player.isShooting = true;
                    console.log(`💥 SHOOT DOWN! angle: ${tiltAngle}°`);
                } else {
                    // Fallback: dùng tilt angle để xác định hướng bắn
                    if (tiltAngle < -15) {
                        player.gestureShootRow = 1; // Up
                        player.isShooting = true;
                    } else if (tiltAngle > 15) {
                        player.gestureShootRow = 2; // Down
                        player.isShooting = true;
                    } else if (Math.abs(tiltAngle) <= 15) {
                        player.gestureShootRow = 0; // Straight
                        player.isShooting = true;
                    }
                }
            }
            // XỬ LÝ CHUYỂN ĐỔI VŨ KHÍ (FINGERS)
            else if (gesture === 'FINGERS') {
                if (action === 'SWITCH_WEAPON_1') {
                    if (!this.lastSwitchTime || Date.now() - this.lastSwitchTime > 300) {
                        this.lastSwitchTime = Date.now();
                        if (player.weapons && player.weapons.length > 0) {
                            // Chuyển đến vũ khí có ký tự 'M' (Machine Gun)
                            const weaponIndex = player.weapons.indexOf('M');
                            if (weaponIndex !== -1) {
                                player.weaponIndex = weaponIndex;
                                player.currentWeapon = 'M';
                            } else {
                                player.weaponIndex = 0;
                                player.currentWeapon = player.weapons[0];
                            }
                            if (window.updateWeaponDisplay) window.updateWeaponDisplay();
                            console.log('🔫 Switched to Weapon 1 (Machine Gun)');
                        }
                    }
                    player.isShooting = false;
                }
                else if (action === 'SWITCH_WEAPON_2') {
                    if (!this.lastSwitchTime || Date.now() - this.lastSwitchTime > 300) {
                        this.lastSwitchTime = Date.now();
                        if (player.weapons && player.weapons.length > 1) {
                            // Chuyển đến vũ khí có ký tự 'S' (Spread Shot)
                            const weaponIndex = player.weapons.indexOf('S');
                            if (weaponIndex !== -1) {
                                player.weaponIndex = weaponIndex;
                                player.currentWeapon = 'S';
                            } else if (player.weapons.length >= 2) {
                                player.weaponIndex = 1;
                                player.currentWeapon = player.weapons[1];
                            }
                            if (window.updateWeaponDisplay) window.updateWeaponDisplay();
                            console.log('💢 Switched to Weapon 2 (Spread Shot)');
                        }
                    }
                    player.isShooting = false;
                }
            }
            else {
                // Không có gesture bắn, tắt shooting
                player.isShooting = false;
            }
        } else {
            // Không có tay phải, tắt shooting
            if (player) player.isShooting = false;
        }

        console.log('🎮 Updated player state:', {
            gestureMoveDir: player.gestureMoveDir,
            gestureMoveActive: player.gestureMoveActive,
            gestureShootRow: player.gestureShootRow,
            gestureShootAngle: player.gestureShootAngle,
            isShooting: player.isShooting
        });
    }

    /**
     * Update gesture info display
     */
    updateInfoDisplay(leftHand, rightHand) {
        if (!this.uiElements?.infoSpan) return;

        const getGestureIcon = (gesture, action) => {
            if (gesture === 'FIST') {
                if (action === 'JUMP') return '✊ JUMP';
                if (action?.startsWith('SHOOT')) return '💥 FIRE';
                return '✊ FIST';
            }
            if (gesture === 'OPEN_HAND') return '✋ OPEN';
            if (gesture === 'FINGERS') {
                if (action === 'SWITCH_WEAPON_1') return '☝️ W1';
                if (action === 'SWITCH_WEAPON_2') return '✌️ W2';
                return '👉 FINGERS';
            }
            return gesture || '---';
        };

        const getDetailText = (hand) => {
            if (!hand) return '';
            if (hand.action_value && hand.action_value > 0) {
                if (hand.action === 'MOVE_LEFT' || hand.action === 'MOVE_RIGHT') {
                    return ` ${Math.round(hand.action_value * 100)}%`;
                }
                if (hand.action === 'SHOOT_UP' || hand.action === 'SHOOT_DOWN') {
                    return ` ${Math.round(hand.action_value)}°`;
                }
            }
            if (hand.action_detail) {
                return ` (${hand.action_detail})`;
            }
            return '';
        };

        const leftText = leftHand ? getGestureIcon(leftHand.gesture, leftHand.action) + getDetailText(leftHand) : '---';
        const rightText = rightHand ? getGestureIcon(rightHand.gesture, rightHand.action) + getDetailText(rightHand) : '---';

        this.uiElements.infoSpan.innerHTML = `
            🖐️ LEFT: ${leftText}<br>
            ✋ RIGHT: ${rightText}
        `;
    }

    updateInfoDetail(hand, action, value) {
        // Optional: update detail display
    }

    /**
     * Update status display
     */
    updateStatus(text, color) {
        if (this.uiElements?.statusSpan) {
            this.uiElements.statusSpan.textContent = text;
            this.uiElements.statusSpan.style.color = color || '#ff6666';
        }

        if (this.onStatusChange) {
            this.onStatusChange(text);
        }
    }

    /**
     * Update gesture display on UI canvas
     */
    updateGestureDisplay(data) {
        if (!this.uiElements?.canvas) return;

        const canvas = this.uiElements.canvas;
        const ctx = canvas.getContext('2d');

        // Match canvas size to video
        if (this.uiElements.video && this.uiElements.video.videoWidth) {
            canvas.width = this.uiElements.video.videoWidth;
            canvas.height = this.uiElements.video.videoHeight;
        } else {
            canvas.width = this.videoWidth;
            canvas.height = this.videoHeight;
        }

        ctx.clearRect(0, 0, canvas.width, canvas.height);

        // Draw hand indicators
        if (data.left_hand && data.left_hand.detected) {
            ctx.beginPath();
            ctx.arc(40, canvas.height - 40, 20, 0, 2 * Math.PI);
            ctx.fillStyle = 'rgba(0, 255, 0, 0.4)';
            ctx.fill();
            ctx.strokeStyle = '#0f0';
            ctx.lineWidth = 2;
            ctx.stroke();
            ctx.fillStyle = '#0f0';
            ctx.font = 'bold 14px monospace';
            ctx.fillText('L', 33, canvas.height - 34);

            // Show gesture text
            ctx.fillStyle = '#0f0';
            ctx.font = '8px monospace';
            let gestureText = data.left_hand.gesture || '';
            if (data.left_hand.action === 'JUMP') gestureText = 'JUMP!';
            else if (data.left_hand.action === 'MOVE_LEFT') gestureText = '← MOVE';
            else if (data.left_hand.action === 'MOVE_RIGHT') gestureText = 'MOVE →';
            ctx.fillText(gestureText, 10, 20);
        }

        if (data.right_hand && data.right_hand.detected) {
            ctx.beginPath();
            ctx.arc(canvas.width - 40, canvas.height - 40, 20, 0, 2 * Math.PI);
            ctx.fillStyle = 'rgba(255, 0, 0, 0.4)';
            ctx.fill();
            ctx.strokeStyle = '#f00';
            ctx.lineWidth = 2;
            ctx.stroke();
            ctx.fillStyle = '#f00';
            ctx.font = 'bold 14px monospace';
            ctx.fillText('R', canvas.width - 47, canvas.height - 34);

            // Show gesture text
            ctx.fillStyle = '#f00';
            ctx.font = '8px monospace';
            let gestureText = data.right_hand.gesture || '';
            if (data.right_hand.action === 'SHOOT_STRAIGHT') gestureText = 'FIRE →';
            else if (data.right_hand.action === 'SHOOT_UP') gestureText = 'FIRE ↑';
            else if (data.right_hand.action === 'SHOOT_DOWN') gestureText = 'FIRE ↓';
            else if (data.right_hand.action === 'SWITCH_WEAPON_1') gestureText = 'W1';
            else if (data.right_hand.action === 'SWITCH_WEAPON_2') gestureText = 'W2';
            ctx.fillText(gestureText, canvas.width - 80, 20);

            // Draw tilt angle line
            const tilt = data.right_hand.tilt_angle || 0;
            const angleRad = tilt * Math.PI / 180;
            const lineLen = 35;
            const startX = canvas.width - 40;
            const startY = canvas.height - 40;
            const endX = startX + Math.cos(angleRad) * lineLen;
            const endY = startY + Math.sin(angleRad) * lineLen;

            ctx.beginPath();
            ctx.moveTo(startX, startY);
            ctx.lineTo(endX, endY);
            ctx.strokeStyle = '#ff0';
            ctx.lineWidth = 2;
            ctx.stroke();
        }
    }

    /**
     * Start webcam and begin gesture detection
     */
    async startCamera() {
        try {
            this.createUI();
            this.addLogMessage('Requesting camera access...', 'info');
            this.updateStatus('📷 STARTING...', '#ff0');

            // Request camera access
            this.stream = await navigator.mediaDevices.getUserMedia({
                video: {
                    width: { ideal: this.videoWidth },
                    height: { ideal: this.videoHeight },
                    frameRate: { ideal: this.frameRate }
                }
            });

            if (this.uiElements.video) {
                this.uiElements.video.srcObject = this.stream;
                await this.uiElements.video.play();
            }

            this.isRunning = true;
            this.addLogMessage('✅ Camera started successfully', 'success');
            this.updateStatus('🟢 READY', '#0f0');

            // Start sending frames
            this.startFrameCapture();

            // Update UI button
            if (this.uiElements.toggleBtn) {
                this.uiElements.toggleBtn.textContent = '⏹ STOP';
                this.uiElements.toggleBtn.style.borderColor = '#f00';
                this.uiElements.toggleBtn.style.color = '#f00';
            }

        } catch (err) {
            this.addLogMessage(`Camera error: ${err.message}`, 'error');
            this.updateStatus('📷 CAMERA ERROR', '#f00');
            if (this.onError) {
                this.onError('Could not access webcam: ' + err.message);
            }
        }
    }

    /**
     * Stop webcam and gesture detection
     */
    stopCamera() {
        this.addLogMessage('Stopping camera...', 'info');

        // Stop frame capture
        if (this.frameInterval) {
            clearInterval(this.frameInterval);
            this.frameInterval = null;
        }

        if (this.animationId) {
            cancelAnimationFrame(this.animationId);
            this.animationId = null;
        }

        // Stop video stream
        if (this.stream) {
            this.stream.getTracks().forEach(track => track.stop());
            this.stream = null;
        }

        if (this.uiElements?.video) {
            this.uiElements.video.srcObject = null;
        }

        this.isRunning = false;
        this.updateStatus('⚫ OFF', '#666');
        this.addLogMessage('Camera stopped', 'warning');

        // Clear canvas
        if (this.uiElements?.canvas) {
            const ctx = this.uiElements.canvas.getContext('2d');
            ctx.clearRect(0, 0, this.uiElements.canvas.width, this.uiElements.canvas.height);
        }

        // Update UI button
        if (this.uiElements?.toggleBtn) {
            this.uiElements.toggleBtn.textContent = '▶ START';
            this.uiElements.toggleBtn.style.borderColor = '#0f0';
            this.uiElements.toggleBtn.style.color = '#0f0';
        }

        // Clear gesture move flag
        if (window.player && window.player.keys) {
            window.player.keys['gesture_move'] = false;
            window.player.gestureMoveDir = 0;
        }
    }

    /**
     * Start periodic frame capture and sending
     */
    startFrameCapture() {
        if (this.frameInterval) {
            clearInterval(this.frameInterval);
        }

        // Capture and send at specified frame rate
        this.frameInterval = setInterval(() => {
            if (this.isRunning && this.socket && this.socket.connected) {
                this.captureAndSendFrame();
            }
        }, 1000 / this.frameRate);

        this.addLogMessage(`Frame capture started at ${this.frameRate} FPS`, 'info');
    }

    /**
     * Capture current video frame and send to server
     */
    captureAndSendFrame() {
        if (!this.uiElements?.video || !this.uiElements.video.videoWidth) {
            return;
        }

        // Create offscreen canvas to capture frame
        const captureCanvas = document.createElement('canvas');
        captureCanvas.width = this.uiElements.video.videoWidth;
        captureCanvas.height = this.uiElements.video.videoHeight;

        const ctx = captureCanvas.getContext('2d');
        // Flip horizontally for mirror effect
        ctx.scale(-1, 1);
        ctx.drawImage(this.uiElements.video, -captureCanvas.width, 0, captureCanvas.width, captureCanvas.height);

        // Convert to JPEG
        const imageData = captureCanvas.toDataURL('image/jpeg', this.quality);

        // Send to server via Socket.IO
        this.socket.emit('gesture_frame', {
            image: imageData,
            timestamp: Date.now()
        });
    }

    /**
     * Calibrate gesture detection
     */
    async calibrate() {
        if (!this.socket || !this.socket.connected) {
            this.addLogMessage('Cannot calibrate: Not connected to server', 'error');
            this.updateStatus('🔴 NOT CONNECTED', '#f00');
            return;
        }

        this.addLogMessage('Calibrating gesture detection...', 'info');
        this.updateStatus('🎯 CALIBRATING...', '#ff0');

        // Get current hand position from last gesture
        const handX = this.currentGesture.left_hand?.tilt_angle ? 0.5 : 0.5;

        try {
            const response = await fetch('/api/gesture/calibrate', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ hand_x: handX })
            });

            const result = await response.json();

            if (result.success) {
                this.addLogMessage('✅ Calibration successful!', 'success');
                this.updateStatus('✅ CALIBRATED', '#0f0');
                setTimeout(() => {
                    if (this.isRunning) this.updateStatus('🟢 READY', '#0f0');
                    else this.updateStatus('⚫ OFF', '#666');
                }, 1500);
            } else {
                this.addLogMessage(`Calibration failed: ${result.error || 'Unknown error'}`, 'error');
                this.updateStatus('❌ CAL FAILED', '#f00');
            }
        } catch (err) {
            this.addLogMessage(`Calibration error: ${err.message}`, 'error');
            this.updateStatus('⚠️ CAL ERROR', '#f00');
        }
    }

    /**
     * Toggle gesture control on/off
     */
    toggle() {
        if (this.isRunning) {
            this.stopCamera();
        } else {
            if (!this.socket || !this.socket.connected) {
                this.initSocket();
                // Wait for socket connection then start camera
                if (this.socket && !this.socket.connected) {
                    this.socket.once('connect', () => {
                        this.startCamera();
                    });
                    this.updateStatus('🟡 CONNECTING...', '#ff0');
                } else {
                    this.startCamera();
                }
            } else {
                this.startCamera();
            }
        }
    }

    /**
     * Initialize the gesture controller
     */
    async init() {
        this.createUI();
        this.addLogMessage('Gesture controller initializing...', 'info');
        this.initSocket();

        // Setup button events
        if (this.uiElements.toggleBtn) {
            this.uiElements.toggleBtn.onclick = () => this.toggle();
        }

        if (this.uiElements.calibrateBtn) {
            this.uiElements.calibrateBtn.onclick = () => this.calibrate();
        }

        this.addLogMessage('Gesture controller ready! Starting in 1 second...', 'success');

        // Auto-start after a short delay
        setTimeout(() => {
            this.toggle();
        }, 1000);
    }

    /**
     * Clean up resources
     */
    destroy() {
        this.stopCamera();

        if (this.socket) {
            this.socket.disconnect();
            this.socket = null;
        }

        if (this.uiElements?.container) {
            this.uiElements.container.remove();
        }

        this.addLogMessage('Gesture controller destroyed', 'info');
    }
}

// Export for use in other files
if (typeof module !== 'undefined' && module.exports) {
    module.exports = GestureController;
}

// Auto-initialize when DOM is ready
if (typeof document !== 'undefined') {
    document.addEventListener('DOMContentLoaded', () => {
        // ĐỢI GAME KHỞI TẠO XONG (tăng thời gian chờ)
        const checkInterval = setInterval(() => {
            if (typeof window !== 'undefined' && window.player) {
                clearInterval(checkInterval);
                console.log('🎮 Game detected, initializing gesture controller...');
                window.gestureController = new GestureController({
                    frameRate: 10,
                    quality: 0.5,
                    videoWidth: 320,
                    videoHeight: 240,
                    debugMode: true,
                    onGestureUpdate: (data) => {
                        // Gesture data is applied in applyGestureToGlobalPlayer
                    },
                    onError: (err) => {
                        console.warn('Gesture error:', err);
                    }
                });
                window.gestureController.init();
            }
        }, 100); // Giảm interval xuống 100ms để phản hồi nhanh hơn

        // Timeout after 10 seconds (tăng lên)
        setTimeout(() => clearInterval(checkInterval), 10000);
    });
}