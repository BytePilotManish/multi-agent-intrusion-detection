"""
SQLite database for IDS threat and alert storage
"""
import sqlite3
import json
import hashlib
import secrets
from datetime import datetime
from pathlib import Path
from typing import List, Dict, Optional
from contextlib import contextmanager
from utils.logger import IDSLogger

logger = IDSLogger("database")

# Database file path
DB_PATH = Path(__file__).parent / "ids_database.db"

class IDSDatabase:
    """SQLite database manager for IDS system"""
    
    def __init__(self, db_path: Path = DB_PATH):
        """
        Initialize database connection
        
        Args:
            db_path: Path to SQLite database file
        """
        self.db_path = db_path
        self._init_database()
    
    def _init_database(self):
        """Initialize database tables"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            
            # Users table for authentication
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS users (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    username TEXT UNIQUE NOT NULL,
                    password_hash TEXT NOT NULL,
                    role TEXT NOT NULL DEFAULT 'analyst',
                    email TEXT,
                    created_at TEXT DEFAULT CURRENT_TIMESTAMP,
                    last_login TEXT,
                    is_active INTEGER DEFAULT 1
                )
            """)
            
            # Threats table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS threats (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    type TEXT NOT NULL,
                    severity INTEGER NOT NULL,
                    ip TEXT NOT NULL,
                    dst_ip TEXT,
                    model_confidence REAL NOT NULL,
                    anomaly_confidence REAL NOT NULL,
                    timestamp TEXT NOT NULL,
                    event_type TEXT NOT NULL,
                    action TEXT NOT NULL,
                    threat_score REAL NOT NULL,
                    created_at TEXT DEFAULT CURRENT_TIMESTAMP
                )
            """)
            
            # Alerts table with alert management fields
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS alerts (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    type TEXT NOT NULL,
                    severity INTEGER NOT NULL,
                    ip TEXT NOT NULL,
                    dst_ip TEXT,
                    model_confidence REAL NOT NULL,
                    anomaly_confidence REAL NOT NULL,
                    timestamp TEXT NOT NULL,
                    event_type TEXT NOT NULL,
                    action TEXT NOT NULL,
                    threat_score REAL NOT NULL,
                    status TEXT DEFAULT 'new',
                    reviewed_by TEXT,
                    reviewed_at TEXT,
                    resolved_at TEXT,
                    comments TEXT,
                    created_at TEXT DEFAULT CURRENT_TIMESTAMP
                )
            """)
            
            # Add alert management columns if they don't exist (for existing databases)
            try:
                cursor.execute("ALTER TABLE alerts ADD COLUMN status TEXT DEFAULT 'new'")
            except sqlite3.OperationalError:
                pass  # Column already exists
            try:
                cursor.execute("ALTER TABLE alerts ADD COLUMN reviewed_by TEXT")
            except sqlite3.OperationalError:
                pass
            try:
                cursor.execute("ALTER TABLE alerts ADD COLUMN reviewed_at TEXT")
            except sqlite3.OperationalError:
                pass
            try:
                cursor.execute("ALTER TABLE alerts ADD COLUMN resolved_at TEXT")
            except sqlite3.OperationalError:
                pass
            try:
                cursor.execute("ALTER TABLE alerts ADD COLUMN comments TEXT")
            except sqlite3.OperationalError:
                pass
            
            # Create indexes for faster queries
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_users_username ON users(username)")
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_threats_ip ON threats(ip)")
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_threats_timestamp ON threats(timestamp)")
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_threats_severity ON threats(severity)")
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_alerts_ip ON alerts(ip)")
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_alerts_timestamp ON alerts(timestamp)")
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_alerts_severity ON alerts(severity)")
            
            conn.commit()
            logger.info(f"Database initialized at {self.db_path}")
            
            # Initialize default admin user if not exists
            self._init_default_user()
    
    @contextmanager
    def get_connection(self):
        """Get database connection with context manager"""
        conn = sqlite3.connect(str(self.db_path))
        conn.row_factory = sqlite3.Row  # Enable column access by name
        try:
            yield conn
            conn.commit()
        except Exception as e:
            conn.rollback()
            logger.error(f"Database error: {e}")
            raise
        finally:
            conn.close()
    
    def add_threat(self, threat_data: Dict) -> int:
        """
        Add threat to database
        
        Args:
            threat_data: Threat data dictionary
            
        Returns:
            Inserted threat ID
        """
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO threats (
                    type, severity, ip, dst_ip, model_confidence, anomaly_confidence,
                    timestamp, event_type, action, threat_score
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                threat_data.get('type', 'THREAT_DETECTED'),
                threat_data.get('severity', 0),
                threat_data.get('ip', 'unknown'),
                threat_data.get('dst_ip', 'unknown'),
                threat_data.get('model_confidence', 0),
                threat_data.get('anomaly_confidence', 0),
                threat_data.get('timestamp', datetime.now().isoformat()),
                threat_data.get('event_type', 'THREAT_DETECTED'),
                threat_data.get('action', 'Monitoring'),
                threat_data.get('threat_score', 0)
            ))
            return cursor.lastrowid
    
    def add_alert(self, alert_data: Dict) -> int:
        """
        Add alert to database
        
        Args:
            alert_data: Alert data dictionary
            
        Returns:
            Inserted alert ID
        """
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO alerts (
                    type, severity, ip, dst_ip, model_confidence, anomaly_confidence,
                    timestamp, event_type, action, threat_score
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                alert_data.get('type', 'THREAT_DETECTED'),
                alert_data.get('severity', 0),
                alert_data.get('ip', 'unknown'),
                alert_data.get('dst_ip', 'unknown'),
                alert_data.get('model_confidence', 0),
                alert_data.get('anomaly_confidence', 0),
                alert_data.get('timestamp', datetime.now().isoformat()),
                alert_data.get('event_type', 'THREAT_DETECTED'),
                alert_data.get('action', 'Monitoring'),
                alert_data.get('threat_score', 0)
            ))
            return cursor.lastrowid
    
    def get_latest_threats(self, limit: int = 20) -> List[Dict]:
        """
        Get latest threats
        
        Args:
            limit: Maximum number of threats to return
            
        Returns:
            List of threat dictionaries
        """
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT * FROM threats
                ORDER BY timestamp DESC
                LIMIT ?
            """, (limit,))
            
            rows = cursor.fetchall()
            return [dict(row) for row in rows]
    
    def get_alerts(self, severity: Optional[str] = None, ip: Optional[str] = None, limit: Optional[int] = None) -> List[Dict]:
        """
        Get alerts with optional filters
        
        Args:
            severity: Filter by severity level (low/medium/high/critical)
            ip: Filter by IP address
            limit: Maximum number of alerts to return
            
        Returns:
            List of alert dictionaries
        """
        with self.get_connection() as conn:
            cursor = conn.cursor()
            
            query = "SELECT * FROM alerts WHERE 1=1"
            params = []
            
            if severity:
                severity_map = {"low": (0, 4), "medium": (4, 6), "high": (6, 8), "critical": (8, 10)}
                if severity in severity_map:
                    min_sev, max_sev = severity_map[severity]
                    query += " AND severity >= ? AND severity < ?"
                    params.extend([min_sev, max_sev])
            
            if ip:
                query += " AND ip LIKE ?"
                params.append(f"%{ip}%")
            
            query += " ORDER BY timestamp DESC"
            
            if limit:
                query += " LIMIT ?"
                params.append(limit)
            
            cursor.execute(query, params)
            rows = cursor.fetchall()
            return [dict(row) for row in rows]
    
    def get_threat_count(self) -> int:
        """Get total number of threats"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT COUNT(*) FROM threats")
            return cursor.fetchone()[0]
    
    def get_alert_count(self) -> int:
        """Get total number of alerts"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT COUNT(*) FROM alerts")
            return cursor.fetchone()[0]
    
    def get_attacks_today_count(self) -> int:
        """Get count of attacks detected today"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            today = datetime.now().date().isoformat()
            # SQLite: timestamp is stored as ISO string, so we check if it starts with today's date
            cursor.execute("""
                SELECT COUNT(*) FROM alerts
                WHERE timestamp LIKE ?
            """, (f"{today}%",))
            return cursor.fetchone()[0]
    
    def cleanup_old_data(self, days: int = 30):
        """
        Clean up old data
        
        Args:
            days: Number of days to keep
        """
        cutoff_date = datetime.now().isoformat()
        # This is simplified - in production, use proper date comparison
        
        with self.get_connection() as conn:
            cursor = conn.cursor()
            # For now, just limit to last 10000 records
            cursor.execute("""
                DELETE FROM threats 
                WHERE id NOT IN (
                    SELECT id FROM threats 
                    ORDER BY timestamp DESC 
                    LIMIT 10000
                )
            """)
            cursor.execute("""
                DELETE FROM alerts 
                WHERE id NOT IN (
                    SELECT id FROM alerts 
                    ORDER BY timestamp DESC 
                    LIMIT 10000
                )
            """)
            deleted = cursor.rowcount
            logger.info(f"Cleaned up old data, deleted {deleted} records")
    
    def _init_default_user(self):
        """Initialize default admin user if not exists"""
        try:
            # Check if admin user exists
            admin = self.get_user_by_username("admin")
            if admin is None:
                # Create default admin user (password: admin)
                self.create_user("admin", "admin", role="admin")
                logger.info("Default admin user created (username: admin, password: admin)")
        except Exception as e:
            logger.error(f"Error initializing default user: {e}")
    
    def hash_password(self, password: str) -> str:
        """
        Hash password using SHA-256 with salt
        
        Args:
            password: Plain text password
            
        Returns:
            Hashed password string (salt:hash)
        """
        salt = secrets.token_hex(16)
        password_hash = hashlib.sha256((password + salt).encode()).hexdigest()
        return f"{salt}:{password_hash}"
    
    def verify_password(self, password: str, password_hash: str) -> bool:
        """
        Verify password against hash
        
        Args:
            password: Plain text password
            password_hash: Stored password hash (salt:hash format)
            
        Returns:
            True if password matches, False otherwise
        """
        try:
            salt, stored_hash = password_hash.split(":", 1)
            computed_hash = hashlib.sha256((password + salt).encode()).hexdigest()
            return computed_hash == stored_hash
        except Exception:
            return False
    
    def create_user(self, username: str, password: str, role: str = "analyst", email: Optional[str] = None) -> int:
        """
        Create a new user
        
        Args:
            username: Username
            password: Plain text password
            role: User role (admin, analyst, viewer)
            email: Optional email address
            
        Returns:
            User ID
        """
        with self.get_connection() as conn:
            cursor = conn.cursor()
            password_hash = self.hash_password(password)
            cursor.execute("""
                INSERT INTO users (username, password_hash, role, email, is_active)
                VALUES (?, ?, ?, ?, 1)
            """, (username, password_hash, role, email))
            logger.info(f"User created: {username} (role: {role})")
            return cursor.lastrowid
    
    def get_user_by_username(self, username: str) -> Optional[Dict]:
        """
        Get user by username
        
        Args:
            username: Username
            
        Returns:
            User dictionary or None if not found
        """
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT id, username, password_hash, role, email, created_at, last_login, is_active
                FROM users
                WHERE username = ? AND is_active = 1
            """, (username,))
            row = cursor.fetchone()
            if row:
                return dict(row)
            return None
    
    def authenticate_user(self, username: str, password: str) -> Optional[Dict]:
        """
        Authenticate user with username and password
        
        Args:
            username: Username
            password: Plain text password
            
        Returns:
            User dictionary (without password) if authenticated, None otherwise
        """
        user = self.get_user_by_username(username)
        if user and self.verify_password(password, user['password_hash']):
            # Update last login
            self.update_last_login(user['id'])
            # Return user without password hash
            user_dict = {
                'id': user['id'],
                'username': user['username'],
                'role': user['role'],
                'email': user.get('email'),
                'last_login': user.get('last_login')
            }
            return user_dict
        return None
    
    def update_last_login(self, user_id: int):
        """Update user's last login timestamp"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                UPDATE users
                SET last_login = ?
                WHERE id = ?
            """, (datetime.now().isoformat(), user_id))
    
    def get_all_users(self) -> List[Dict]:
        """Get all active users (without password hashes)"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT id, username, role, email, created_at, last_login, is_active
                FROM users
                WHERE is_active = 1
                ORDER BY username
            """)
            rows = cursor.fetchall()
            return [dict(row) for row in rows]
    
    def update_alert_status(self, alert_id: int, status: str, reviewed_by: Optional[str] = None, comments: Optional[str] = None) -> bool:
        """
        Update alert status (acknowledge/resolve)
        
        Args:
            alert_id: Alert ID
            status: New status (new, reviewed, resolved, false_positive)
            reviewed_by: Username who reviewed/resolved
            comments: Optional comments
            
        Returns:
            True if updated successfully
        """
        with self.get_connection() as conn:
            cursor = conn.cursor()
            now = datetime.now().isoformat()
            
            if status == 'reviewed':
                cursor.execute("""
                    UPDATE alerts
                    SET status = ?, reviewed_by = ?, reviewed_at = ?, comments = COALESCE(?, comments)
                    WHERE id = ?
                """, (status, reviewed_by, now, comments, alert_id))
            elif status in ['resolved', 'false_positive']:
                cursor.execute("""
                    UPDATE alerts
                    SET status = ?, reviewed_by = ?, resolved_at = ?, comments = COALESCE(?, comments)
                    WHERE id = ?
                """, (status, reviewed_by, now, comments, alert_id))
            else:
                cursor.execute("""
                    UPDATE alerts
                    SET status = ?, comments = COALESCE(?, comments)
                    WHERE id = ?
                """, (status, comments, alert_id))
            
            return cursor.rowcount > 0
    
    def get_alert_by_id(self, alert_id: int) -> Optional[Dict]:
        """Get alert by ID"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM alerts WHERE id = ?", (alert_id,))
            row = cursor.fetchone()
            if row:
                return dict(row)
            return None
    
    def get_attack_statistics(self, days: int = 7) -> Dict:
        """
        Get attack statistics for analytics
        
        Args:
            days: Number of days to analyze
            
        Returns:
            Dictionary with statistics
        """
        with self.get_connection() as conn:
            cursor = conn.cursor()
            from datetime import timedelta
            cutoff_date = (datetime.now().replace(hour=0, minute=0, second=0, microsecond=0) - 
                          timedelta(days=days)).isoformat()
            
            # Attack types distribution
            cursor.execute("""
                SELECT type, COUNT(*) as count
                FROM alerts
                WHERE timestamp >= ?
                GROUP BY type
                ORDER BY count DESC
            """, (cutoff_date,))
            attack_types = [{"type": row[0], "count": row[1]} for row in cursor.fetchall()]
            
            # Severity distribution
            cursor.execute("""
                SELECT 
                    CASE 
                        WHEN severity < 4 THEN 'Low'
                        WHEN severity < 6 THEN 'Medium'
                        WHEN severity < 8 THEN 'High'
                        ELSE 'Critical'
                    END as severity_level,
                    COUNT(*) as count
                FROM alerts
                WHERE timestamp >= ?
                GROUP BY severity_level
            """, (cutoff_date,))
            severity_dist = [{"severity": row[0], "count": row[1]} for row in cursor.fetchall()]
            
            # Daily attack count (SQLite compatible)
            cursor.execute("""
                SELECT substr(timestamp, 1, 10) as date, COUNT(*) as count
                FROM alerts
                WHERE timestamp >= ?
                GROUP BY substr(timestamp, 1, 10)
                ORDER BY date
            """, (cutoff_date,))
            daily_attacks = [{"date": row[0], "count": row[1]} for row in cursor.fetchall()]
            
            # Top attacking IPs
            cursor.execute("""
                SELECT ip, COUNT(*) as count
                FROM alerts
                WHERE timestamp >= ?
                GROUP BY ip
                ORDER BY count DESC
                LIMIT 10
            """, (cutoff_date,))
            top_ips = [{"ip": row[0], "count": row[1]} for row in cursor.fetchall()]
            
            return {
                "attack_types": attack_types,
                "severity_distribution": severity_dist,
                "daily_attacks": daily_attacks,
                "top_ips": top_ips
            }
    
    def update_user(self, user_id: int, username: Optional[str] = None, role: Optional[str] = None, 
                   email: Optional[str] = None, is_active: Optional[bool] = None) -> bool:
        """Update user information"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            updates = []
            params = []
            
            if username is not None:
                updates.append("username = ?")
                params.append(username)
            if role is not None:
                updates.append("role = ?")
                params.append(role)
            if email is not None:
                updates.append("email = ?")
                params.append(email)
            if is_active is not None:
                updates.append("is_active = ?")
                params.append(1 if is_active else 0)
            
            if not updates:
                return False
            
            params.append(user_id)
            query = f"UPDATE users SET {', '.join(updates)} WHERE id = ?"
            cursor.execute(query, params)
            return cursor.rowcount > 0
    
    def update_user_password(self, user_id: int, new_password: str) -> bool:
        """Update user password"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            password_hash = self.hash_password(new_password)
            cursor.execute("""
                UPDATE users
                SET password_hash = ?
                WHERE id = ?
            """, (password_hash, user_id))
            return cursor.rowcount > 0
    
    def delete_user(self, user_id: int) -> bool:
        """Soft delete user (set is_active = 0)"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                UPDATE users
                SET is_active = 0
                WHERE id = ?
            """, (user_id,))
            return cursor.rowcount > 0
    
    def get_user_by_id(self, user_id: int) -> Optional[Dict]:
        """Get user by ID"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT id, username, role, email, created_at, last_login, is_active
                FROM users
                WHERE id = ?
            """, (user_id,))
            row = cursor.fetchone()
            if row:
                return dict(row)
            return None

# Global database instance
_db_instance = None

def get_database() -> IDSDatabase:
    """Get or create database instance"""
    global _db_instance
    if _db_instance is None:
        _db_instance = IDSDatabase()
    return _db_instance

