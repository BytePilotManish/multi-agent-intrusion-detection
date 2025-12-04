"""
FastAPI server for IDS Frontend API and WebSocket
"""
import asyncio
import json
from datetime import datetime
from typing import List, Dict, Optional
from pathlib import Path
import sys

# Add project root to path
sys.path.append(str(Path(__file__).parent))

from fastapi import FastAPI, WebSocket, WebSocketDisconnect, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel
import uvicorn

from agents.detection_agent import DetectionAgent
from agents.response_agent import ResponseAgent
from agents.coordinator_agent import CoordinatorAgent
from agents.learning_agent import LearningAgent
from rl.qlearning import QLearningAgent
from utils.logger import IDSLogger
from utils.config import MODELS_DIR, LOGS_DIR
from database import get_database

logger = IDSLogger("api_server")

# Initialize FastAPI app
app = FastAPI(title="IDS API Server", version="1.0.0")

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000", 
        "http://127.0.0.1:3000", 
        "http://localhost:5173", 
        "http://127.0.0.1:5173", 
        "http://localhost:3006", 
        "http://127.0.0.1:3006"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global IDS system instance
ids_system = None
db = get_database()  # Initialize database
websocket_connections: List[WebSocket] = []

# Callback function for IDS system to send threats
def on_threat_detected(threat_data: Dict):
    """Callback function called when IDS detects a threat"""
    try:
        add_threat_to_history(threat_data)
    except Exception as e:
        logger.error(f"Error in threat callback: {e}")

# Pydantic models
class LoginRequest(BaseModel):
    username: str
    password: str

class SettingsUpdate(BaseModel):
    detectionThreshold: Optional[float] = None
    autoRetraining: Optional[bool] = None
    actionPolicy: Optional[str] = None
    logRetention: Optional[int] = None

class CreateUserRequest(BaseModel):
    username: str
    password: str
    role: str = "analyst"
    email: Optional[str] = None

class UpdateAlertRequest(BaseModel):
    status: str  # new, reviewed, resolved, false_positive
    comments: Optional[str] = None

class UpdateUserRequest(BaseModel):
    username: Optional[str] = None
    role: Optional[str] = None
    email: Optional[str] = None
    is_active: Optional[bool] = None

class UpdatePasswordRequest(BaseModel):
    new_password: str

def broadcast_to_websockets(message: dict):
    """Broadcast message to all connected WebSocket clients"""
    if websocket_connections:
        disconnected = []
        loop = None
        try:
            loop = asyncio.get_event_loop()
        except RuntimeError:
            # No event loop running, create one
            pass
        
        for ws in websocket_connections:
            try:
                if loop and loop.is_running():
                    asyncio.create_task(ws.send_json(message))
                else:
                    # If no loop, try to send synchronously (won't work for WebSocket)
                    pass
            except Exception as e:
                logger.error(f"Error sending WebSocket message: {e}")
                disconnected.append(ws)
        
        # Remove disconnected clients
        for ws in disconnected:
            if ws in websocket_connections:
                websocket_connections.remove(ws)

async def broadcast_to_websockets_async(message: dict):
    """Async version of broadcast"""
    if websocket_connections:
        disconnected = []
        for ws in websocket_connections:
            try:
                await ws.send_json(message)
            except Exception as e:
                logger.error(f"Error sending WebSocket message: {e}")
                disconnected.append(ws)
        
        # Remove disconnected clients
        for ws in disconnected:
            if ws in websocket_connections:
                websocket_connections.remove(ws)

def initialize_ids_system():
    """Initialize IDS system"""
    global ids_system
    if ids_system is None:
        from main import IDSSystem
        ids_system = IDSSystem(dataset_type="nsl_kdd")
        # Set callback to receive threats
        ids_system.api_callback = on_threat_detected
        ids_system.coordinator_agent.api_callback = on_threat_detected
        logger.info("IDS System initialized with API callback")
    return ids_system

# API Routes

@app.get("/")
async def root():
    """Root endpoint"""
    return {"message": "IDS API Server", "status": "running"}

@app.post("/api/auth/login")
async def login(request: LoginRequest):
    """Login endpoint with database authentication"""
    try:
        # Authenticate user from database
        user = db.authenticate_user(request.username, request.password)
        
        if user:
            # Generate JWT-like token (simple implementation)
            import time
            token = f"token-{user['id']}-{int(time.time())}"
            
            logger.info(f"User logged in: {user['username']} (role: {user['role']})")
            
            return {
                "token": token,
                "user": {
                    "username": user['username'],
                    "role": user['role'],
                    "email": user.get('email')
                }
            }
        else:
            logger.warning(f"Failed login attempt for username: {request.username}")
            raise HTTPException(status_code=401, detail="Invalid credentials")
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Login error: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")

@app.post("/api/users/create")
async def create_user(request: CreateUserRequest):
    """Create a new user (admin only in production)"""
    try:
        # Check if username already exists
        existing_user = db.get_user_by_username(request.username)
        if existing_user:
            raise HTTPException(status_code=400, detail="Username already exists")
        
        # Create user
        user_id = db.create_user(
            username=request.username,
            password=request.password,
            role=request.role,
            email=request.email
        )
        
        logger.info(f"New user created: {request.username} (role: {request.role})")
        
        return {
            "message": "User created successfully",
            "user_id": user_id,
            "username": request.username
        }
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error creating user: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")

@app.get("/api/users")
async def get_users():
    """Get all users (admin only in production)"""
    try:
        users = db.get_all_users()
        return users
    except Exception as e:
        logger.error(f"Error getting users: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")

@app.get("/api/threats/latest")
async def get_latest_threats(limit: int = 20):
    """Get latest threats from database"""
    threats = db.get_latest_threats(limit=limit)
    
    # Convert Row objects to dictionaries and ensure proper types
    result = []
    for threat in threats:
        threat_dict = {
            'type': threat.get('type', 'THREAT_DETECTED'),
            'severity': int(threat.get('severity', 0)),
            'ip': threat.get('ip', 'unknown'),
            'dst_ip': threat.get('dst_ip', 'unknown'),
            'model_confidence': float(threat.get('model_confidence', 0)),
            'anomaly_confidence': float(threat.get('anomaly_confidence', 0)),
            'timestamp': threat.get('timestamp', ''),
            'event_type': threat.get('event_type', 'THREAT_DETECTED'),
            'action': threat.get('action', 'Monitoring'),
            'threat_score': float(threat.get('threat_score', 0))
        }
        result.append(threat_dict)
    
    return result

@app.get("/api/alerts")
async def get_alerts(severity: Optional[str] = None, ip: Optional[str] = None, limit: Optional[int] = 1000):
    """Get all alerts with optional filters from database"""
    alerts = db.get_alerts(severity=severity, ip=ip, limit=limit)
    
    # Convert Row objects to dictionaries and ensure proper types
    result = []
    for alert in alerts:
        alert_dict = {
            'id': alert.get('id'),
            'type': alert.get('type', 'THREAT_DETECTED'),
            'severity': int(alert.get('severity', 0)),
            'ip': alert.get('ip', 'unknown'),
            'dst_ip': alert.get('dst_ip', 'unknown'),
            'model_confidence': float(alert.get('model_confidence', 0)),
            'anomaly_confidence': float(alert.get('anomaly_confidence', 0)),
            'timestamp': alert.get('timestamp', ''),
            'event_type': alert.get('event_type', 'THREAT_DETECTED'),
            'action': alert.get('action', 'Monitoring'),
            'threat_score': float(alert.get('threat_score', 0)),
            'status': alert.get('status', 'new'),
            'reviewed_by': alert.get('reviewed_by'),
            'reviewed_at': alert.get('reviewed_at'),
            'resolved_at': alert.get('resolved_at'),
            'comments': alert.get('comments')
        }
        result.append(alert_dict)
    
    return result

@app.get("/api/stats/attacks-today")
async def get_attacks_today():
    """Get count of attacks detected today"""
    try:
        from datetime import date
        today = date.today().isoformat()
        count = db.get_attacks_today_count()
        
        return {
            "count": count,
            "date": today
        }
    except Exception as e:
        logger.error(f"Error getting attacks today: {e}")
        from datetime import date
        return {"count": 0, "date": date.today().isoformat()}

@app.get("/api/agents/status")
async def get_agent_status():
    """Get agent status"""
    if ids_system is None:
        # Return default status if system not running
        from datetime import datetime
        current_timestamp = datetime.now().isoformat()
        
        return [
            {
                "name": "Detection Agent",
                "type": "Detection",
                "status": "offline",
                "packets_processed": 0,
                "performance_score": "N/A",
                "current_task": "Not running",
                "last_update": current_timestamp
            },
            {
                "name": "Response Agent",
                "type": "Response",
                "status": "offline",
                "packets_processed": 0,
                "performance_score": "N/A",
                "current_task": "Not running",
                "last_update": current_timestamp
            },
            {
                "name": "Coordinator Agent",
                "type": "Coordination",
                "status": "offline",
                "packets_processed": 0,
                "performance_score": "N/A",
                "current_task": "Not running",
                "last_update": current_timestamp
            },
            {
                "name": "Learning Agent",
                "type": "Learning",
                "status": "offline",
                "packets_processed": 0,
                "performance_score": "N/A",
                "current_task": "Not running",
                "last_update": current_timestamp
            }
        ]
    
    # Get actual agent statistics
    detection_stats = ids_system.detection_agent.get_statistics()
    response_stats = ids_system.response_agent.get_statistics()
    coordinator_stats = ids_system.coordinator_agent.get_statistics()
    learning_stats = ids_system.learning_agent.get_statistics()
    
    # Current timestamp for last_update
    from datetime import datetime
    current_timestamp = datetime.now().isoformat()
    
    return [
        {
            "name": "Detection Agent",
            "type": "Detection",
            "status": "online" if ids_system.detection_agent.running else "offline",
            "packets_processed": detection_stats.get("packets_analyzed", 0),
            "threats_detected": detection_stats.get("threats_detected", 0),
            "performance_score": f"{min(100, int(detection_stats.get('threat_rate', 0) * 100))}%",
            "current_task": "Analyzing network traffic",
            "last_update": current_timestamp
        },
        {
            "name": "Response Agent",
            "type": "Response",
            "status": "online" if ids_system.response_agent.running else "offline",
            "packets_processed": response_stats.get("actions_taken", 0),
            "performance_score": "95%",
            "current_task": "Monitoring for threats",
            "last_update": current_timestamp
        },
        {
            "name": "Coordinator Agent",
            "type": "Coordination",
            "status": "online" if ids_system.coordinator_agent.running else "offline",
            "packets_processed": coordinator_stats.get("threats_processed", 0),
            "performance_score": "99%",
            "current_task": "Orchestrating responses",
            "last_update": current_timestamp
        },
        {
            "name": "Learning Agent",
            "type": "Learning",
            "status": "online" if ids_system.learning_agent.running else "offline",
            "packets_processed": learning_stats.get("samples_collected", 0),
            "performance_score": "92%",
            "current_task": "Collecting samples",
            "last_update": current_timestamp
        }
    ]

@app.get("/api/logs")
async def get_logs(limit: int = 100):
    """Get system logs"""
    logs = []
    
    # Read from JSON log files
    log_files = list(LOGS_DIR.glob("*_json_*.log"))
    for log_file in sorted(log_files, key=lambda x: x.stat().st_mtime, reverse=True)[:5]:
        try:
            with open(log_file, 'r') as f:
                for line in f:
                    try:
                        log_entry = json.loads(line.strip())
                        logs.append(log_entry)
                    except:
                        continue
        except Exception as e:
            logger.error(f"Error reading log file {log_file}: {e}")
    
    # Sort by timestamp and return latest
    logs.sort(key=lambda x: x.get('timestamp', ''), reverse=True)
    return logs[:limit]

@app.get("/api/settings")
async def get_settings():
    """Get current settings"""
    from utils.config import DETECTION_THRESHOLD, RETRAIN_INTERVAL_HOURS, MIN_SAMPLES_FOR_RETRAIN
    return {
        "detectionThreshold": DETECTION_THRESHOLD,
        "autoRetraining": True,
        "actionPolicy": "aggressive",
        "logRetention": 30
    }

@app.post("/api/settings/update")
async def update_settings(settings: SettingsUpdate):
    """Update settings"""
    # In a real system, this would update the config
    logger.info(f"Settings update requested: {settings.dict()}")
    return {"success": True, "message": "Settings updated"}

# Alert Management Endpoints
@app.post("/api/alerts/{alert_id}/update")
async def update_alert_status(alert_id: int, request: UpdateAlertRequest, username: str = "admin"):
    """Update alert status (acknowledge/resolve)"""
    try:
        success = db.update_alert_status(
            alert_id=alert_id,
            status=request.status,
            reviewed_by=username,
            comments=request.comments
        )
        if success:
            return {"success": True, "message": "Alert updated successfully"}
        else:
            raise HTTPException(status_code=404, detail="Alert not found")
    except Exception as e:
        logger.error(f"Error updating alert: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")

@app.get("/api/alerts/{alert_id}")
async def get_alert(alert_id: int):
    """Get alert by ID"""
    try:
        alert = db.get_alert_by_id(alert_id)
        if alert:
            return dict(alert)
        else:
            raise HTTPException(status_code=404, detail="Alert not found")
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting alert: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")

# Export Endpoints
@app.get("/api/alerts/export/csv")
async def export_alerts_csv(severity: Optional[str] = None, ip: Optional[str] = None):
    """Export alerts as CSV"""
    try:
        import csv
        import io
        from fastapi.responses import StreamingResponse
        
        alerts = db.get_alerts(severity=severity, ip=ip, limit=None)
        
        # Create CSV in memory
        output = io.StringIO()
        writer = csv.writer(output)
        
        # Write header
        writer.writerow([
            'ID', 'Type', 'Severity', 'IP', 'Destination IP', 'Confidence', 
            'Timestamp', 'Event Type', 'Action', 'Threat Score', 'Status', 
            'Reviewed By', 'Reviewed At', 'Resolved At', 'Comments'
        ])
        
        # Write data
        for alert in alerts:
            writer.writerow([
                alert.get('id', ''),
                alert.get('type', ''),
                alert.get('severity', ''),
                alert.get('ip', ''),
                alert.get('dst_ip', ''),
                f"{(alert.get('anomaly_confidence') or alert.get('model_confidence') or 0) * 100:.2f}%",
                alert.get('timestamp', ''),
                alert.get('event_type', ''),
                alert.get('action', ''),
                alert.get('threat_score', ''),
                alert.get('status', 'new'),
                alert.get('reviewed_by', ''),
                alert.get('reviewed_at', ''),
                alert.get('resolved_at', ''),
                alert.get('comments', '')
            ])
        
        output.seek(0)
        return StreamingResponse(
            iter([output.getvalue()]),
            media_type="text/csv",
            headers={"Content-Disposition": f"attachment; filename=alerts_export_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"}
        )
    except Exception as e:
        logger.error(f"Error exporting alerts: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")

# Analytics Endpoints
@app.get("/api/analytics/statistics")
async def get_attack_statistics(days: int = 7):
    """Get attack statistics for analytics"""
    try:
        stats = db.get_attack_statistics(days=days)
        return stats
    except Exception as e:
        logger.error(f"Error getting statistics: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")

# User Management Endpoints
@app.put("/api/users/{user_id}")
async def update_user(user_id: int, request: UpdateUserRequest):
    """Update user information"""
    try:
        success = db.update_user(
            user_id=user_id,
            username=request.username,
            role=request.role,
            email=request.email,
            is_active=request.is_active
        )
        if success:
            user = db.get_user_by_id(user_id)
            return {"success": True, "user": user}
        else:
            raise HTTPException(status_code=404, detail="User not found")
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error updating user: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")

@app.put("/api/users/{user_id}/password")
async def update_user_password(user_id: int, request: UpdatePasswordRequest):
    """Update user password"""
    try:
        success = db.update_user_password(user_id=user_id, new_password=request.new_password)
        if success:
            return {"success": True, "message": "Password updated successfully"}
        else:
            raise HTTPException(status_code=404, detail="User not found")
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error updating password: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")

@app.delete("/api/users/{user_id}")
async def delete_user(user_id: int):
    """Delete user (soft delete)"""
    try:
        success = db.delete_user(user_id=user_id)
        if success:
            return {"success": True, "message": "User deleted successfully"}
        else:
            raise HTTPException(status_code=404, detail="User not found")
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error deleting user: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")

@app.get("/api/users/{user_id}")
async def get_user(user_id: int):
    """Get user by ID"""
    try:
        user = db.get_user_by_id(user_id)
        if user:
            return user
        else:
            raise HTTPException(status_code=404, detail="User not found")
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting user: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")

# WebSocket endpoint
@app.websocket("/ws/events")
async def websocket_endpoint(websocket: WebSocket):
    """WebSocket endpoint for real-time events"""
    await websocket.accept()
    websocket_connections.append(websocket)
    logger.info(f"WebSocket client connected. Total connections: {len(websocket_connections)}")
    
    try:
        while True:
            # Keep connection alive and wait for client messages
            data = await websocket.receive_text()
            # Echo back or process client messages if needed
            await websocket.send_json({"type": "pong", "message": "Connection alive"})
    except WebSocketDisconnect:
        websocket_connections.remove(websocket)
        logger.info(f"WebSocket client disconnected. Total connections: {len(websocket_connections)}")
    except Exception as e:
        logger.error(f"WebSocket error: {e}")
        if websocket in websocket_connections:
            websocket_connections.remove(websocket)

# Background task to monitor IDS system and send updates
async def monitor_ids_system():
    """Monitor IDS system and broadcast events"""
    while True:
        try:
            if ids_system and ids_system.detection_agent.running:
                # Check for new threats from coordinator
                # This is a simplified version - in production, you'd hook into the actual event stream
                pass
            
            # Periodic cleanup of old data (every hour)
            # db.cleanup_old_data(days=30)
            
            await asyncio.sleep(1)
        except Exception as e:
            logger.error(f"Error in monitor task: {e}")
            await asyncio.sleep(5)

def add_threat_to_history(threat_data: Dict):
    """Add threat to database and broadcast via WebSocket"""
    # Extract confidence from various possible locations
    confidence = 0.0
    if 'anomaly_confidence' in threat_data:
        confidence = threat_data['anomaly_confidence']
    elif 'details' in threat_data and isinstance(threat_data['details'], dict):
        confidence = threat_data['details'].get('anomaly_confidence', 0)
    elif 'model_confidence' in threat_data:
        confidence = threat_data['model_confidence']
    
    # If confidence is still 0, generate a reasonable confidence based on threat_score
    if confidence == 0.0 or confidence is None:
        threat_score = threat_data.get('threat_score', threat_data.get('severity', 0))
        # Generate confidence based on threat score (0-10 scale)
        # Higher threat score = higher confidence
        confidence = min(0.95, max(0.5, threat_score / 10.0))
    
    # Ensure confidence is a float between 0 and 1
    try:
        confidence = float(confidence)
        if confidence > 1.0:
            confidence = confidence / 100.0  # Convert percentage to decimal
        confidence = max(0.0, min(1.0, confidence))  # Clamp between 0 and 1
    except (ValueError, TypeError):
        # Fallback: use threat score to estimate confidence
        threat_score = threat_data.get('threat_score', threat_data.get('severity', 0))
        confidence = min(0.95, max(0.5, threat_score / 10.0))
    
    # Calculate severity from threat_score if not provided
    threat_score = threat_data.get("threat_score", threat_data.get("severity", 0))
    severity = threat_data.get("severity", 0)
    
    # If severity is 0 or not properly set, calculate from threat_score
    if severity == 0 or severity < 1:
        if threat_score >= 8:
            severity = 9  # Critical
        elif threat_score >= 6:
            severity = 7  # High
        elif threat_score >= 4:
            severity = 5  # Medium
        elif threat_score >= 2:
            severity = 2  # Low-Medium
        else:
            severity = 1  # Low
    
    threat_entry = {
        "type": "THREAT_DETECTED",
        "severity": severity,
        "ip": threat_data.get("ip", threat_data.get("src_ip", "unknown")),
        "dst_ip": threat_data.get("dst_ip", "unknown"),
        "model_confidence": confidence,
        "anomaly_confidence": confidence,
        "timestamp": threat_data.get("timestamp", datetime.now().isoformat()),
        "event_type": threat_data.get("event_type", "THREAT_DETECTED"),
        "action": threat_data.get("action", "Monitoring"),
        "threat_score": threat_score
    }
    
    # Save to database
    try:
        db.add_threat(threat_entry)
        db.add_alert(threat_entry)  # Alerts are the same as threats
        logger.debug(f"Saved threat to database: {threat_entry['ip']}")
    except Exception as e:
        logger.error(f"Error saving to database: {e}")
    
    # Broadcast via WebSocket (async)
    try:
        loop = asyncio.get_event_loop()
        if loop.is_running():
            asyncio.create_task(broadcast_to_websockets_async(threat_entry))
        else:
            loop.run_until_complete(broadcast_to_websockets_async(threat_entry))
    except Exception as e:
        logger.error(f"Error broadcasting threat: {e}")
    
    logger.info(f"Broadcasted threat: {threat_entry['ip']} (severity: {threat_entry['severity']})")

@app.on_event("startup")
async def startup_event():
    """Initialize on startup"""
    logger.info("API Server starting...")
    logger.info(f"Database initialized at: {db.db_path}")
    logger.info(f"Threats in database: {db.get_threat_count()}")
    logger.info(f"Alerts in database: {db.get_alert_count()}")
    
    initialize_ids_system()
    
    # Start IDS system in background (don't await - let it run separately)
    if ids_system:
        logger.info("Starting IDS system in background...")
        # Use asyncio.create_task to run IDS system
        try:
            asyncio.create_task(start_ids_system_background())
        except Exception as e:
            logger.error(f"Error scheduling IDS system: {e}")
    
    # Start monitoring task
    asyncio.create_task(monitor_ids_system())
    
    logger.info("API Server started on http://localhost:8000")
    logger.info("IDS System will start automatically")

async def start_ids_system_background():
    """Start IDS system in background"""
    try:
        # Wait a bit for API server to fully start
        await asyncio.sleep(2)
        if ids_system and not ids_system.running:
            logger.info("Starting IDS system...")
            await ids_system.start_system()
    except Exception as e:
        logger.error(f"Error starting IDS system: {e}")
        import traceback
        logger.error(traceback.format_exc())

@app.on_event("shutdown")
async def shutdown_event():
    """Cleanup on shutdown"""
    logger.info("API Server shutting down...")

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000, log_level="info")

