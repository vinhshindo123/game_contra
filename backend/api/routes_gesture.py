"""
Gesture API Routes for CONTRA game.
Endpoints for gesture detection, calibration, and webcam control.
"""

import logging
import time
from flask import Blueprint, request, jsonify

from backend.test_gesture import get_recognizer, release_recognizer

logger = logging.getLogger(__name__)

gesture_bp = Blueprint("gesture", __name__, url_prefix="/api/gesture")


# ==================== WEB CAMERA CONTROL ====================

@gesture_bp.route("/camera/start", methods=["POST"])
def start_camera():
    """
    Start webcam streaming.
    Returns gesture recognition results continuously.
    """
    try:
        data = request.get_json() or {}
        camera_id = data.get("camera_id", 0)
        
        recognizer = get_recognizer()
        success, message = recognizer.start_webcam(camera_id)
        
        return jsonify({
            "success": success,
            "message": message,
            "data": {
                "is_streaming": recognizer.is_streaming,
                "fps": recognizer.fps
            }
        }), 200 if success else 400
        
    except Exception as e:
        logger.error(f"Error starting camera: {e}", exc_info=True)
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500


@gesture_bp.route("/camera/stop", methods=["POST"])
def stop_camera():
    """Stop webcam streaming."""
    try:
        recognizer = get_recognizer()
        success, message = recognizer.stop_webcam()
        
        return jsonify({
            "success": success,
            "message": message,
            "data": {"is_streaming": False}
        }), 200
        
    except Exception as e:
        logger.error(f"Error stopping camera: {e}", exc_info=True)
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500


@gesture_bp.route("/camera/status", methods=["GET"])
def camera_status():
    """Get webcam streaming status."""
    try:
        recognizer = get_recognizer()
        
        return jsonify({
            "success": True,
            "data": {
                "is_streaming": recognizer.is_streaming,
                "fps": recognizer.fps,
                "has_frame": recognizer.current_frame is not None
            }
        }), 200
        
    except Exception as e:
        logger.error(f"Error getting camera status: {e}", exc_info=True)
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500


# ==================== GESTURE RESULT API ====================

@gesture_bp.route("/result/latest", methods=["GET"])
def get_latest_result():
    """Get the latest gesture recognition result."""
    try:
        recognizer = get_recognizer()
        result = recognizer.get_latest_result()
        
        if result:
            return jsonify(result), 200
        else:
            return jsonify({
                "success": True,
                "timestamp": time.time(),
                "fps": recognizer.fps,
                "left_hand": None,
                "right_hand": None
            }), 200
            
    except Exception as e:
        logger.error(f"Error getting latest result: {e}", exc_info=True)
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500


@gesture_bp.route("/process-frame", methods=["POST"])
def process_frame():
    """
    Process a single frame and return gesture recognition result as JSON.
    Nhận frame từ front-end, trả về JSON với thông tin gesture.
    """
    try:
        data = request.get_json() or {}
        image_data = data.get("image", "")
        
        if not image_data:
            return jsonify({
                "success": False,
                "error": "No image data provided",
                "data": None
            }), 400
        
        # Get frame recognizer
        recognizer = get_recognizer()
        
        # Process frame
        result = recognizer.process_base64_frame(image_data)
        
        if result:
            response = recognizer.result_to_dict(result)
            return jsonify(response), 200
        else:
            return jsonify({
                "success": True,
                "timestamp": time.time(),
                "fps": 0,
                "left_hand": None,
                "right_hand": None
            }), 200
            
    except Exception as e:
        logger.error(f"Error processing frame: {e}", exc_info=True)
        return jsonify({
            "success": False,
            "error": str(e),
            "data": None
        }), 500


# ==================== CALIBRATION ====================

@gesture_bp.route("/calibrate", methods=["POST"])
def calibrate():
    """Calibrate gesture detection center position."""
    try:
        data = request.get_json() or {}
        hand_x = data.get("hand_x", 0.5)

        recognizer = get_recognizer()
        if hasattr(recognizer, 'calibration_offset'):
            recognizer.calibration_offset = 0.5 - hand_x

        return jsonify({
            "success": True,
            "message": f"Calibrated at hand_x={hand_x:.3f}",
            "data": {"center_offset": round(0.5 - hand_x, 3)}
        }), 200

    except Exception as e:
        logger.error(f"Error calibrating: {e}", exc_info=True)
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500


@gesture_bp.route("/reset-calibration", methods=["POST"])
def reset_calibration():
    """Reset calibration to default."""
    try:
        recognizer = get_recognizer()
        if hasattr(recognizer, 'calibration_offset'):
            recognizer.calibration_offset = 0.0

        return jsonify({
            "success": True,
            "message": "Calibration reset to default"
        }), 200

    except Exception as e:
        logger.error(f"Error resetting calibration: {e}", exc_info=True)
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500


# ==================== GESTURE CONFIG ====================

@gesture_bp.route("/config", methods=["GET"])
def get_gesture_config():
    """Get gesture detection configuration."""
    try:
        return jsonify({
            "success": True,
            "data": {
                "tilt_threshold": 20,
                "shoot_tilt_threshold": 15,
                "smoothing_factor": 0.6,
                "finger_extended_threshold": 0.12,
                "jump_cooldown": 0.3,
                "max_hands": 2,
                "detection_confidence": 0.5,
                "tracking_confidence": 0.5,
            }
        }), 200

    except Exception as e:
        logger.error(f"Error getting config: {e}", exc_info=True)
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500


# ==================== GESTURE TUTORIAL ====================

@gesture_bp.route("/tutorial", methods=["GET"])
def get_tutorial_info():
    """Get gesture tutorial information."""
    try:
        gestures = [
            {
                "id": 1,
                "name": "Di chuyển trái/phải",
                "hand": "left",
                "gesture": "OPEN_HAND",
                "action": "MOVE_LEFT / MOVE_RIGHT",
                "description": "Xòe bàn tay trái, nghiêng cổ tay sang trái/phải để di chuyển",
                "tilt_range": "> 20 độ"
            },
            {
                "id": 2,
                "name": "Nhảy",
                "hand": "left",
                "gesture": "FIST",
                "action": "JUMP",
                "description": "Nắm chặt bàn tay trái để nhảy",
                "cooldown": "0.3 giây"
            },
            {
                "id": 3,
                "name": "Bắn thẳng",
                "hand": "right",
                "gesture": "FIST",
                "action": "SHOOT_STRAIGHT",
                "description": "Nắm chặt bàn tay phải, giữ cổ tay thẳng để bắn về phía trước",
                "tilt_range": "< 15 độ"
            },
            {
                "id": 4,
                "name": "Bắn lên",
                "hand": "right",
                "gesture": "FIST",
                "action": "SHOOT_UP",
                "description": "Nắm chặt bàn tay phải, nghiêng cổ tay sang trái để bắn chéo lên",
                "tilt_range": "< -15 độ"
            },
            {
                "id": 5,
                "name": "Bắn xuống",
                "hand": "right",
                "gesture": "FIST",
                "action": "SHOOT_DOWN",
                "description": "Nắm chặt bàn tay phải, nghiêng cổ tay sang phải để bắn chéo xuống",
                "tilt_range": "> 15 độ"
            },
            {
                "id": 6,
                "name": "Đổi súng 1",
                "hand": "right",
                "gesture": "FINGERS (1 ngón)",
                "action": "SWITCH_WEAPON_1",
                "description": "Giơ ngón trỏ (số 1) để đổi sang súng Machine Gun"
            },
            {
                "id": 7,
                "name": "Đổi súng 2",
                "hand": "right",
                "gesture": "FINGERS (2 ngón)",
                "action": "SWITCH_WEAPON_2",
                "description": "Giơ hai ngón trỏ và giữa (số 2) để đổi sang súng Spread Shot"
            }
        ]

        return jsonify({
            "success": True,
            "data": {
                "gestures": gestures,
                "tips": [
                    "Đứng cách webcam 1-1.5 mét",
                    "Đảm bảo ánh sáng đồng đều, không ngược sáng",
                    "Giữ tay trong khung hình camera",
                    "Nghiêng cổ tay ít nhất 20 độ để di chuyển",
                    "Nghiêng cổ tay ít nhất 15 độ để bắn chéo",
                    "Đợi 0.3 giây giữa các lần nhảy liên tiếp"
                ]
            }
        }), 200

    except Exception as e:
        logger.error(f"Error getting tutorial: {e}", exc_info=True)
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500


# ==================== STATUS ====================

@gesture_bp.route("/status", methods=["GET"])
def get_status():
    """Get gesture recognizer status."""
    try:
        recognizer = get_recognizer()
        return jsonify({
            "success": True,
            "data": {
                "fps": recognizer.fps,
                "is_streaming": recognizer.is_streaming,
                "is_initialized": True,
                "mode": "frame_based"
            }
        }), 200
    except Exception as e:
        logger.error(f"Error getting status: {e}", exc_info=True)
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500


@gesture_bp.route("/release", methods=["POST"])
def release():
    """Release the frame recognizer resources."""
    try:
        release_recognizer()
        return jsonify({
            "success": True,
            "message": "Frame recognizer released"
        }), 200
    except Exception as e:
        logger.error(f"Error releasing recognizer: {e}", exc_info=True)
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500