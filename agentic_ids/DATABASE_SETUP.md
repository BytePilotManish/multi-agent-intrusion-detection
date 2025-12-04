# SQLite Database Setup

## Overview
The IDS system now uses SQLite for persistent storage of threats and alerts. This replaces the previous in-memory storage approach.

## Database Location
- **File**: `ids_database.db`
- **Path**: `agentic_ids/ids_database.db`
- **Type**: SQLite 3

## Database Schema

### Threats Table
Stores all detected threats with the following fields:
- `id` (INTEGER PRIMARY KEY)
- `type` (TEXT) - Threat type
- `severity` (INTEGER) - Severity level (1-9)
- `ip` (TEXT) - Source IP address
- `dst_ip` (TEXT) - Destination IP address
- `model_confidence` (REAL) - Model confidence (0.0-1.0)
- `anomaly_confidence` (REAL) - Anomaly detection confidence (0.0-1.0)
- `timestamp` (TEXT) - ISO format timestamp
- `event_type` (TEXT) - Event type (e.g., "THREAT_DETECTED")
- `action` (TEXT) - Action taken (e.g., "BLOCK_IP", "MONITOR")
- `threat_score` (REAL) - Threat score (0.0-10.0)
- `created_at` (TEXT) - Database insertion timestamp

### Alerts Table
Same structure as threats table. Alerts are duplicates of threats for easier querying.

## Indexes
The database includes indexes on:
- `threats.ip` - Fast IP lookups
- `threats.timestamp` - Fast time-based queries
- `threats.severity` - Fast severity filtering
- Same indexes for `alerts` table

## Usage

### Automatic Initialization
The database is automatically initialized when the API server starts. No manual setup required.

### API Endpoints
All existing API endpoints now read from the database:
- `GET /api/threats/latest` - Returns latest threats from database
- `GET /api/alerts` - Returns alerts from database with optional filters

### Data Persistence
- All threats and alerts are automatically saved to the database
- Data persists across server restarts
- Old data can be cleaned up using `db.cleanup_old_data(days=30)`

## Benefits
1. **Persistence**: Data survives server restarts
2. **Performance**: Indexed queries are fast
3. **Scalability**: Can handle large amounts of historical data
4. **Querying**: SQL-based filtering and searching
5. **Backup**: Simple file-based backup (just copy the .db file)

## Migration from In-Memory
The system automatically migrated from in-memory storage. Existing data in memory was not migrated, but all new threats/alerts are saved to the database.

## Maintenance

### View Database
You can use any SQLite browser tool:
- SQLite Browser (DB Browser for SQLite)
- VS Code SQLite extension
- Command line: `sqlite3 ids_database.db`

### Backup
```bash
cp ids_database.db ids_database_backup.db
```

### Cleanup Old Data
The database automatically limits to the last 10,000 records per table. You can manually clean up older data by calling:
```python
from database import get_database
db = get_database()
db.cleanup_old_data(days=30)
```

## File Location
The database file is created in the `agentic_ids/` directory and is excluded from Git (see `.gitignore`).

