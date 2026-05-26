"""
WebSocket Handlers for CONTRA game.
Real-time communication between frontend and backend via Socket.IO.
"""

import logging
import time
from typing import Optional

from flask_socketio import SocketIO, emit, join_room, leave_room
from flask import request

from backend.test_gesture import get_recognizer, release_recognizer

logger = logging.getLogger(__name__)

# Global instances
_socketio: Optional[SocketIO] = None


def register_socket_handlers(socketio: SocketIO) -> None:
    global _socketio
    _socketio = socketio
    logger.info("Socket.IO handlers registered")


# ==================== CONNECTION ====================

def on_connect():
    logger.info(f"Client connected: {request.sid}")
    join_room("gesture")
    emit("connected", {
        "success": True,
        "message": "Connected to gesture recognition service",
        "timestamp": time.time()
    })


def on_disconnect():
    logger.info(f"Client disconnected: {request.sid}")
    leave_room("gesture")


# ==================== WEB CAMERA CONTROL ====================

def on_start_camera(data: dict):
    """Start webcam streaming."""
    try:
        camera_id = data.get('camera_id', 0)
        recognizer = get_recognizer()
        success, message = recognizer.start_webcam(camera_id)
        
        emit('camera_status', {
            'success': success,
            'message': message,
            'is_streaming': recognizer.is_streaming
        }, room=request.sid)
        
        # If success, start sending frame updates
        if success:
            _start_frame_stream(request.sid)
            
    except Exception as e:
        logger.error(f"Start camera error: {e}")
        emit('camera_status', {
            'success': False,
            'error': str(e)
        }, room=request.sid)


def on_stop_camera():
    """Stop webcam streaming."""
    try:
        recognizer = get_recognizer()
        success, message = recognizer.stop_webcam()
        
        emit('camera_status', {
            'success': success,
            'message': message,
            'is_streaming': False
        }, room=request.sid)
        
    except Exception as e:
        logger.error(f"Stop camera error: {e}")
        emit('camera_status', {
            'success': False,
            'error': str(e)
        }, room=request.sid)


def _start_frame_stream(sid: str):
    """Helper to start streaming frames to client."""
    recognizer = get_recognizer()
    
    def stream_frames():
        while recognizer.is_streaming:
            try:
                # Get latest gesture result
                result = recognizer.get_latest_result()
                if result:
                    emit('gesture_update', result, room=sid)
                
                # Small delay
                import time
                time.sleep(0.033)  # ~30 FPS
                
            except Exception as e:
                logger.error(f"Frame stream error: {e}")
                break
    
    # Start streaming in background
    if _socketio:
        _socketio.start_background_task(stream_frames)


# ==================== GESTURE FRAME PROCESSING ====================

def handle_gesture_frame(data: dict):
    """
    Handle incoming video frame from client for gesture detection.
    Process frame and return gesture result via WebSocket.
    """
    if not _socketio:
        return
    
    try:
        image_data = data.get('image', '')
        timestamp = data.get('timestamp', time.time())
        
        if not image_data:
            emit('gesture_response', {
                'success': False,
                'error': 'No image data',
                'timestamp': timestamp
            }, room=request.sid)
            return
        
        # Get frame recognizer
        recognizer = get_recognizer()
        
        # Process frame
        result = recognizer.process_base64_frame(image_data)
        
        if result:
            response = recognizer.result_to_dict(result)
            response['timestamp'] = timestamp
            
            # Send response back to client
            emit('gesture_response', response, room=request.sid)
        else:
            emit('gesture_response', {
                'success': False,
                'error': 'Failed to process frame',
                'timestamp': timestamp
            }, room=request.sid)
            
    except Exception as e:
        logger.error(f"Gesture frame error: {e}", exc_info=True)
        emit('gesture_response', {
            'success': False,
            'error': str(e),
            'timestamp': time.time()
        }, room=request.sid)


# ==================== GESTURE CONTROL ====================

def on_calibrate(data: dict):
    """Calibrate gesture detection center position."""
    try:
        hand_x = data.get('hand_x', 0.5)
        recognizer = get_recognizer()
        
        if hasattr(recognizer, 'calibration_offset'):
            recognizer.calibration_offset = 0.5 - hand_x
        
        emit('calibration_result', {
            'success': True,
            'message': f'Calibrated at hand_x={hand_x:.3f}',
            'center_offset': round(0.5 - hand_x, 3)
        }, room=request.sid)
        
    except Exception as e:
        logger.error(f"Calibration error: {e}")
        emit('calibration_result', {
            'success': False,
            'error': str(e)
        }, room=request.sid)


def on_reset_calibration():
    """Reset calibration to default."""
    try:
        recognizer = get_recognizer()
        if hasattr(recognizer, 'calibration_offset'):
            recognizer.calibration_offset = 0.0
        
        emit('calibration_result', {
            'success': True,
            'message': 'Calibration reset to default'
        }, room=request.sid)
        
    except Exception as e:
        logger.error(f"Reset calibration error: {e}")
        emit('calibration_result', {
            'success': False,
            'error': str(e)
        }, room=request.sid)


def on_get_status():
    """Get gesture recognition status."""
    try:
        recognizer = get_recognizer()
        emit('status_response', {
            'success': True,
            'data': {
                'fps': recognizer.fps,
                'is_streaming': recognizer.is_streaming,
                'is_initialized': True,
                'mode': 'frame_based'
            }
        }, room=request.sid)
    except Exception as e:
        logger.error(f"Status error: {e}")
        emit('status_response', {
            'success': False,
            'error': str(e)
        }, room=request.sid)


# ==================== REGISTER ALL HANDLERS ====================

def init_socket_events(socketio: SocketIO) -> None:
    register_socket_handlers(socketio)
    
    # Connection events
    socketio.on_event("connect", on_connect)
    socketio.on_event("disconnect", on_disconnect)
    
    # Camera control events
    socketio.on_event("start_camera", on_start_camera)
    socketio.on_event("stop_camera", on_stop_camera)
    
    # Gesture events
    socketio.on_event("gesture_frame", handle_gesture_frame)
    
    # Calibration events
    socketio.on_event("calibrate", on_calibrate)
    socketio.on_event("reset_calibration", on_reset_calibration)
    
    # Status events
    socketio.on_event("get_gesture_status", on_get_status)
    
    logger.info("All Socket.IO events registered")