const CANVAS_WIDTH = 1920;
const CANVAS_HEIGHT = 720;

// Kích thước nhân vật
const PLAYER_WIDTH = 120;
const PLAYER_HEIGHT = 175;

// Điều chỉnh lane - đặt ở vị trí thấp hơn, cách viền dưới 150px
const GROUND_Y = CANVAS_HEIGHT - 180;  // 720 - 150 = 570
const PLAYER_Y = GROUND_Y - PLAYER_HEIGHT; // 570 - 175 = 395

// Stage info từ URL
function getStageFromURL() {
    const params = new URLSearchParams(window.location.search);
    const stage = parseInt(params.get('stage'));
    return (stage >= 1 && stage <= 5) ? stage : 1;
}