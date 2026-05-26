/**
 * Menu Controller for CONTRA: HỒNG THỤY KÝ SINH
 * Main menu navigation, intro cutscene, parallax, UI interactions
 */

// ==================== STATE ====================
let menuState = {
    selectedIndex: 0,
    menuItems: [],
    isTransitioning: false,
    introComplete: false,
};

// ==================== INTRO CUTSCENE DATA ====================
const INTRO_TEXTS = [
    "Năm 2148...",
    "Trái Đất bị tổ chức khủng bố ngoài hành tinh RED TALON xâm lược.",
    "Chúng không dùng vũ khí hủy diệt hàng loạt...",
    "...mà sử dụng một loại NẤM KÝ SINH mang tên MIASMA.",
    "Thứ nấm này biến con người và môi trường thành VŨ KHÍ SỐNG.",
    "Các thành phố trở thành tổ hợp kinh dị nhầy nhụa THỊT và THÉP.",
    "",
    "Để đối phó, Liên minh Phòng thủ Trái Đất tạo ra ZANE và NOVA...",
    "...hai siêu chiến binh được cấy ghép CHIP PHẢN XẠ THẦN KINH.",
    "Công nghệ này đọc chính xác cử chỉ tay của họ...",
    "...biến đôi bàn tay trần thành VŨ KHÍ CHẾT NGƯỜI.",
    "",
    "Nhưng có một cái giá khủng khiếp...",
    "Chip Phản Xạ càng hoạt động mạnh...",
    "...Miasma càng dễ xâm nhập qua chính những cử chỉ tay.",
    "Gây ra ảo giác và biến dạng cơ thể.",
    "",
    "Cuộc chiến giờ đây là CUỘC CHIẾN KÉP:",
    "Chống lại kẻ thù bên ngoài...",
    "...và SỰ THA HÓA BÊN TRONG.",
    "",
    '"Chiến đấu bằng chính đôi tay của bạn."',
    '"Đừng để nó biến bạn thành chúng."',
];

// ==================== INITIALIZATION ====================
function initMainMenu() {
    console.log('[Menu] Initializing...');
    
    // Kiểm tra xem có intro cutscene không (chỉ trên index.html)
    const cutscene = document.getElementById('intro-cutscene');
    const mainMenu = document.getElementById('main-menu');
    
    if (cutscene && mainMenu) {
        // Có intro → chạy cutscene trước
        mainMenu.style.display = 'none';
        playIntroCutscene(INTRO_TEXTS, () => {
            cutscene.style.display = 'none';
            mainMenu.style.display = 'block';
            initMenuItems();
        });
    } else {
        // Không có intro → hiện menu luôn
        initMenuItems();
    }
    
    // Start effects
    startParallaxEffect();
    startMenuGlitchEffect();
    
    console.log('[Menu] Ready');
}

function initMenuItems() {
    menuState.menuItems = document.querySelectorAll('.menu-item');
    menuState.selectedIndex = 0;
    highlightMenuItem(0);
    
    menuState.menuItems.forEach((item, index) => {
        item.addEventListener('mouseenter', () => {
            menuState.selectedIndex = index;
            highlightMenuItem(index);
        });
        item.addEventListener('click', (e) => {
            // Nếu là thẻ <a> thì để mặc định
            if (item.tagName === 'A') return;
            e.preventDefault();
            handleMenuAction(item.dataset.action);
        });
    });
    
    document.addEventListener('keydown', handleMenuKeyboard);
    checkContinueAvailability();
}

// ==================== INTRO CUTSCENE ====================
function playIntroCutscene(texts, callback) {
    const textEl = document.getElementById('cutscene-text');
    if (!textEl) { callback(); return; }
    
    let lineIndex = 0;
    let charIndex = 0;
    let currentText = '';
    
    // Skip handler
    function skipIntro(e) {
        if (e.key === 'Enter' || e.key === ' ' || e.type === 'click') {
            document.removeEventListener('keydown', skipIntro);
            document.removeEventListener('click', skipIntro);
            callback();
        }
    }
    document.addEventListener('keydown', skipIntro);
    document.addEventListener('click', skipIntro);
    
    function typeNextChar() {
        if (lineIndex >= texts.length) {
            // Xong cutscene
            setTimeout(() => {
                document.removeEventListener('keydown', skipIntro);
                document.removeEventListener('click', skipIntro);
                callback();
            }, 1500);
            return;
        }
        
        if (charIndex < texts[lineIndex].length) {
            currentText += texts[lineIndex][charIndex];
            textEl.textContent = currentText;
            charIndex++;
            setTimeout(typeNextChar, 40);
        } else {
            // Hết dòng → đợi rồi xuống dòng
            currentText += '\n';
            textEl.textContent = currentText;
            lineIndex++;
            charIndex = 0;
            setTimeout(typeNextChar, 500);
        }
    }
    
    setTimeout(typeNextChar, 500);
}

// ==================== LOADING SCREEN ====================
function showLoadingScreen(duration, callback) {
    const loadingScreen = document.getElementById('loading-screen');
    const loadingBar = document.getElementById('loading-bar-fill');
    const loadingText = document.getElementById('loading-text');
    
    if (!loadingScreen || !loadingBar) { callback(); return; }
    
    loadingScreen.style.display = 'flex';
    let progress = 0;
    
    const interval = setInterval(() => {
        progress += Math.random() * 15;
        if (progress >= 100) {
            progress = 100;
            clearInterval(interval);
            if (loadingText) loadingText.textContent = 'HOÀN TẤT!';
            setTimeout(() => {
                loadingScreen.style.display = 'none';
                callback();
            }, 500);
        }
        loadingBar.style.width = Math.min(100, progress) + '%';
        if (loadingText) loadingText.textContent = 'ĐANG TẢI... ' + Math.round(progress) + '%';
    }, 200);
}

// ==================== MENU HIGHLIGHT ====================
function highlightMenuItem(index) {
    menuState.menuItems.forEach((item, i) => {
        if (i === index) {
            item.style.borderColor = '#ff0000';
            item.style.color = '#ffffff';
            item.style.transform = 'scale(1.05)';
            const he = item.querySelector('.menu-hover-effect');
            if (he) he.style.width = '100%';
        } else {
            item.style.borderColor = '#440000';
            item.style.color = '#cccccc';
            item.style.transform = 'scale(1)';
            const he = item.querySelector('.menu-hover-effect');
            if (he) he.style.width = '0';
        }
    });
}

// ==================== KEYBOARD NAVIGATION ====================
function handleMenuKeyboard(e) {
    switch (e.key) {
        case 'ArrowUp': case 'w':
            e.preventDefault();
            menuState.selectedIndex = (menuState.selectedIndex - 1 + menuState.menuItems.length) % menuState.menuItems.length;
            highlightMenuItem(menuState.selectedIndex);
            break;
        case 'ArrowDown': case 's':
            e.preventDefault();
            menuState.selectedIndex = (menuState.selectedIndex + 1) % menuState.menuItems.length;
            highlightMenuItem(menuState.selectedIndex);
            break;
        case 'Enter': case ' ':
            e.preventDefault();
            const item = menuState.menuItems[menuState.selectedIndex];
            if (item) {
                if (item.tagName === 'A') {
                    window.location.href = item.href;
                } else {
                    handleMenuAction(item.dataset.action);
                }
            }
            break;
    }
}

// ==================== MENU ACTIONS ====================
function handleMenuAction(action) {
    if (menuState.isTransitioning) return;
    console.log('[Menu] Action:', action);
    
    switch (action) {
        case 'start-game': startNewGame(); break;
        case 'continue-game': continueGame(); break;
        case 'stage-select': navigateTo('/stage-select'); break;
        case 'leaderboard': navigateTo('/leaderboard'); break;
        case 'settings': navigateTo('/settings'); break;
        case 'credits': navigateTo('/credits'); break;
        default: console.warn('[Menu] Unknown:', action);
    }
}

function navigateTo(url) {
    menuState.isTransitioning = true;
    const mainMenu = document.getElementById('main-menu');
    if (mainMenu) {
        mainMenu.style.opacity = '0';
        mainMenu.style.transition = 'opacity 0.5s ease';
    }
    setTimeout(() => { window.location.href = url; }, 500);
}

function startNewGame() {
    menuState.isTransitioning = true;
    if (needsCalibration()) { showCalibrationModal(); return; }
    
    const logo = document.getElementById('game-logo');
    if (logo) {
        logo.style.transform = 'scale(1.5)';
        logo.style.filter = 'drop-shadow(0 0 50px rgba(255,0,0,0.9))';
        logo.style.transition = 'all 0.8s ease-in';
    }
    document.body.style.backgroundColor = '#ff0000';
    setTimeout(() => { document.body.style.backgroundColor = '#000'; }, 200);
    setTimeout(() => { window.location.href = '/game'; }, 800);
}

function continueGame() {
    menuState.isTransitioning = true;
    if (!localStorage.getItem('contra_save')) {
        alert('Không tìm thấy dữ liệu lưu. Hãy bắt đầu game mới!');
        menuState.isTransitioning = false;
        return;
    }
    window.location.href = '/game?continue=1';
}

function checkContinueAvailability() {
    const hasSave = localStorage.getItem('contra_save');
    const btn = document.getElementById('btn-continue');
    if (btn && hasSave) btn.style.display = 'flex';
}

// ==================== CALIBRATION ====================
function needsCalibration() { return !localStorage.getItem('contra_calibrated'); }
function showCalibrationModal() {
    const modal = document.getElementById('calibration-modal');
    if (!modal) return;
    modal.style.display = 'flex';
    startCalibrationCamera();
}
function startCalibrationCamera() {
    const video = document.getElementById('calibration-video');
    if (!video) return;
    navigator.mediaDevices.getUserMedia({ video: { width: 480, height: 360 } })
        .then(stream => { video.srcObject = stream; video.play(); startCalibrationCountdown(); })
        .catch(() => { closeCalibration(); });
}
function startCalibrationCountdown() {
    const timerEl = document.getElementById('calibration-timer');
    let countdown = 3;
    const interval = setInterval(() => {
        countdown--;
        timerEl.textContent = countdown;
        if (countdown <= 0) {
            clearInterval(interval);
            timerEl.textContent = '✓'; timerEl.style.color = '#0f0';
            localStorage.setItem('contra_calibrated', 'true');
            setTimeout(closeCalibration, 1000);
        }
    }, 1000);
}
function closeCalibration() {
    const modal = document.getElementById('calibration-modal');
    if (modal) modal.style.display = 'none';
    const video = document.getElementById('calibration-video');
    if (video && video.srcObject) video.srcObject.getTracks().forEach(t => t.stop());
    menuState.isTransitioning = false;
}

// ==================== PARALLAX ====================
function startParallaxEffect() {
    document.addEventListener('mousemove', (e) => {
        const x = (e.clientX / window.innerWidth - 0.5) * 20;
        const y = (e.clientY / window.innerHeight - 0.5) * 10;
        const layers = document.querySelectorAll('.parallax-layer');
        if (layers.length >= 3) {
            layers[0].style.transform = `translate(${x*0.3}px, ${y*0.2}px)`;
            layers[1].style.transform = `translate(${x*0.6}px, ${y*0.4}px)`;
            layers[2].style.transform = `translate(${x*1.0}px, ${y*0.6}px)`;
        }
    });
}

// ==================== MENU GLITCH ====================
function startMenuGlitchEffect() {
    setInterval(() => {
        if (Math.random() < 0.12) {
            const glitch = document.getElementById('glitch-overlay');
            if (glitch) { glitch.style.opacity = '0.3'; setTimeout(() => glitch.style.opacity = '0', 150); }
            const logo = document.getElementById('game-logo');
            if (logo && Math.random() < 0.5) {
                logo.style.transform = `translate(${(Math.random()-0.5)*10}px, ${(Math.random()-0.5)*5}px)`;
                setTimeout(() => logo.style.transform = '', 100);
            }
        }
    }, 4000);
}

// ==================== SAVE/LOAD ====================
function saveGameState(state) {
    localStorage.setItem('contra_save', JSON.stringify({...state, savedAt: Date.now()}));
    const btn = document.getElementById('btn-continue');
    if (btn) btn.style.display = 'flex';
}
function loadGameState() {
    const save = localStorage.getItem('contra_save');
    return save ? JSON.parse(save) : null;
}

// ==================== EXPORT ====================
window.menu = { init: initMainMenu, navigateTo, saveGameState, loadGameState, showLoadingScreen };