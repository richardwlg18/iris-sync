# 🏗️ IRIS-SYNC - System Architecture

## Complete Full-Stack Architecture Overview

```
┌─────────────────────────────────────────────────────────────────┐
│                         USER DEVICE                              │
│  ┌───────────────────────────────────────────────────────────┐  │
│  │              WEB BROWSER (Chrome/Firefox/Safari)          │  │
│  │  ┌─────────────────────────────────────────────────────┐  │  │
│  │  │                                                       │  │  │
│  │  │         IRIS-SYNC FRONTEND APPLICATION              │  │  │
│  │  │         (iris-sync-connected.html)                   │  │  │
│  │  │                                                       │  │  │
│  │  │  ┌──────────────┐  ┌──────────────┐                 │  │  │
│  │  │  │   Login/     │  │   Scanner    │                 │  │  │
│  │  │  │   Register   │  │   Screen     │                 │  │  │
│  │  │  └──────────────┘  └──────────────┘                 │  │  │
│  │  │                                                       │  │  │
│  │  │  ┌──────────────┐  ┌──────────────┐                 │  │  │
│  │  │  │   Results    │  │   History    │                 │  │  │
│  │  │  │   Display    │  │   & Profile  │                 │  │  │
│  │  │  └──────────────┘  └──────────────┘                 │  │  │
│  │  │                                                       │  │  │
│  │  │  ┌──────────────┐                                    │  │  │
│  │  │  │   Credits    │                                    │  │  │
│  │  │  │   Store      │                                    │  │  │
│  │  │  └──────────────┘                                    │  │  │
│  │  │                                                       │  │  │
│  │  └───────────────────────────────────────────────────────┘  │  │
│  │                                                               │  │
│  │  ┌─────────────────────────────────────────────────────┐  │  │
│  │  │            BROWSER APIs                              │  │  │
│  │  │  • MediaStream API (Camera Access)                  │  │  │
│  │  │  • Canvas API (Image Capture)                       │  │  │
│  │  │  • LocalStorage (Token & State)                     │  │  │
│  │  │  • Fetch API (HTTP Requests)                        │  │  │
│  │  └─────────────────────────────────────────────────────┘  │  │
│  └───────────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────────┘
                              │
                              │ HTTPS/HTTP
                              │ REST API Calls
                              │ JSON Payloads
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│                      BACKEND SERVER                              │
│  ┌───────────────────────────────────────────────────────────┐  │
│  │              FLASK WEB FRAMEWORK                          │  │
│  │              (Python 3.9+)                                │  │
│  │                                                           │  │
│  │  ┌─────────────────────────────────────────────────┐    │  │
│  │  │           API ENDPOINTS (8 Routes)              │    │  │
│  │  │                                                 │    │  │
│  │  │  POST /auth/register    - User registration    │    │  │
│  │  │  POST /auth/login       - Authentication       │    │  │
│  │  │  POST /scan             - Biometric analysis   │    │  │
│  │  │  GET  /history          - Scan history         │    │  │
│  │  │  POST /credits/purchase - Buy credits          │    │  │
│  │  │  POST /premium/subscribe- Premium sub          │    │  │
│  │  │  GET  /user/profile     - User data            │    │  │
│  │  │  GET  /health           - Health check         │    │  │
│  │  └─────────────────────────────────────────────────┘    │  │
│  │                                                           │  │
│  │  ┌─────────────────────────────────────────────────┐    │  │
│  │  │           MIDDLEWARE & SECURITY                 │    │  │
│  │  │                                                 │    │  │
│  │  │  • JWT Authentication (@token_required)        │    │  │
│  │  │  • CORS Headers (Flask-CORS)                   │    │  │
│  │  │  • Password Hashing (SHA-256)                  │    │  │
│  │  │  • SQL Injection Prevention (Parameterized)    │    │  │
│  │  └─────────────────────────────────────────────────┘    │  │
│  └───────────────────────────────────────────────────────────┘  │
│                                                                   │
│  ┌───────────────────────────────────────────────────────────┐  │
│  │        PUPILOMETRY ANALYSIS ENGINE                        │  │
│  │        (PupilometryAnalyzer Class)                        │  │
│  │                                                           │  │
│  │  ┌─────────────────────────────────────────────────┐    │  │
│  │  │          COMPUTER VISION PIPELINE               │    │  │
│  │  │                                                 │    │  │
│  │  │  1. Image Decode (Base64 → NumPy Array)       │    │  │
│  │  │  2. Face Detection (MediaPipe Face Mesh)       │    │  │
│  │  │  3. Iris Landmark Extraction (474-477, etc)    │    │  │
│  │  │  4. Pupil Diameter Calculation                 │    │  │
│  │  │  5. Light Intensity Measurement                │    │  │
│  │  │  6. Quality Assessment (Laplacian Variance)    │    │  │
│  │  └─────────────────────────────────────────────────┘    │  │
│  │                                                           │  │
│  │  ┌─────────────────────────────────────────────────┐    │  │
│  │  │       BIOMETRIC CALCULATIONS                    │    │  │
│  │  │                                                 │    │  │
│  │  │  • Energy Level (Sympathetic Activation)       │    │  │
│  │  │  • Sexual Power (Hormonal Balance)             │    │  │
│  │  │  • Autonomic State Classification              │    │  │
│  │  │  • Circadian Rhythm Adjustment                 │    │  │
│  │  └─────────────────────────────────────────────────┘    │  │
│  └───────────────────────────────────────────────────────────┘  │
│                                                                   │
│  ┌───────────────────────────────────────────────────────────┐  │
│  │              DATABASE LAYER (SQLite)                      │  │
│  │                                                           │  │
│  │  ┌───────────┐  ┌───────────┐  ┌───────────────┐        │  │
│  │  │   users   │  │   scans   │  │ transactions  │        │  │
│  │  ├───────────┤  ├───────────┤  ├───────────────┤        │  │
│  │  │ id        │  │ id        │  │ id            │        │  │
│  │  │ email     │  │ user_id   │  │ user_id       │        │  │
│  │  │ password  │  │ energy    │  │ type          │        │  │
│  │  │ gender    │  │ power     │  │ amount        │        │  │
│  │  │ credits   │  │ diameter  │  │ credits       │        │  │
│  │  │ premium   │  │ state     │  │ description   │        │  │
│  │  │ created   │  │ created   │  │ created       │        │  │
│  │  └───────────┘  └───────────┘  └───────────────┘        │  │
│  └───────────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────────┘
```

---

## Data Flow Diagrams

### 1. User Registration Flow

```
User → Frontend → Backend → Database
 │         │         │          │
 │ Fill    │ POST    │ Hash     │ Store
 │ Form    │ /auth/  │ Password │ User
 │         │ register│          │
 │         │         │ Generate │
 │         │         │ JWT      │
 │         │ ◄───────┤          │
 │ ◄───────┤ Return  │          │
 │ Store   │ Token   │          │
 │ Token   │         │          │
```

### 2. Biometric Scan Flow

```
User → Camera → Frontend → Backend → CV Engine → Database
 │       │         │          │          │           │
 │ Start │ Capture │ Base64   │ Decode   │ Analyze   │ Store
 │ Scan  │ Frame   │ Encode   │ Image    │ Pupil     │ Results
 │       │         │          │          │           │
 │       │         │          │ ◄────────┤ Return    │
 │       │         │          │ Metrics  │           │
 │       │         │ ◄────────┤          │           │
 │       │ ◄───────┤ Results  │          │           │
 │ ◄─────┤ Display │          │          │           │
```

### 3. Credits Purchase Flow

```
User → Frontend → Backend → Payment → Database
 │         │         │          │          │
 │ Select │ POST    │ Verify   │ Stripe   │ Update
 │ Package│ /credits│ JWT      │ API      │ Balance
 │         │         │ Process  │ (Future) │
 │         │         │          │          │ Add
 │         │         │          │          │ Transaction
 │         │ ◄───────┤          │          │
 │ ◄───────┤ Success │          │          │
 │ Update  │         │          │          │
 │ Display │         │          │          │
```

---

## Technology Stack

### Frontend
```
┌────────────────────────────────────┐
│     HTML5 + CSS3 + JavaScript      │
├────────────────────────────────────┤
│ • Pure Vanilla JS (No frameworks)  │
│ • MediaStream API                  │
│ • Canvas API                       │
│ • Fetch API                        │
│ • LocalStorage                     │
│ • Responsive Design (Flexbox/Grid) │
└────────────────────────────────────┘
```

### Backend
```
┌────────────────────────────────────┐
│      Python 3.9+ Ecosystem         │
├────────────────────────────────────┤
│ Framework:                          │
│   • Flask 3.0.0                    │
│   • Flask-CORS 4.0.0               │
│                                     │
│ Computer Vision:                    │
│   • OpenCV 4.8.1                   │
│   • MediaPipe 0.10.8               │
│   • NumPy 1.24.3                   │
│                                     │
│ Security:                           │
│   • PyJWT 2.8.0                    │
│   • hashlib (stdlib)               │
│                                     │
│ Database:                           │
│   • SQLite 3 (stdlib)              │
│                                     │
│ Production Server:                  │
│   • Gunicorn 21.2.0                │
└────────────────────────────────────┘
```

### DevOps
```
┌────────────────────────────────────┐
│    Deployment & Infrastructure     │
├────────────────────────────────────┤
│ • Docker 24+                       │
│ • Docker Compose 2.0+              │
│ • Nginx (Alpine)                   │
│ • Redis 7 (Optional)               │
│                                     │
│ Scripts:                            │
│ • Bash automation                  │
│ • Python test suite                │
└────────────────────────────────────┘
```

---

## Security Architecture

```
┌─────────────────────────────────────────────────────────┐
│                    SECURITY LAYERS                       │
├─────────────────────────────────────────────────────────┤
│                                                          │
│  Layer 1: Network Security                              │
│  ├─ HTTPS/TLS (Production)                              │
│  ├─ CORS Restrictions                                   │
│  └─ Rate Limiting (Redis-based)                         │
│                                                          │
│  Layer 2: Authentication & Authorization                │
│  ├─ JWT Token (30-day expiry)                           │
│  ├─ Password Hashing (SHA-256)                          │
│  └─ Token Validation Middleware                         │
│                                                          │
│  Layer 3: Input Validation                              │
│  ├─ Parameterized SQL Queries                           │
│  ├─ Input Sanitization                                  │
│  └─ Image Size Limits                                   │
│                                                          │
│  Layer 4: Data Protection                               │
│  ├─ No Raw Images Stored                                │
│  ├─ Numeric Data Only                                   │
│  └─ User Isolation (Row-level)                          │
│                                                          │
│  Layer 5: Privacy Compliance                            │
│  ├─ GDPR Ready                                          │
│  ├─ HIPAA Compliant Design                              │
│  └─ Right to Deletion                                   │
│                                                          │
└─────────────────────────────────────────────────────────┘
```

---

## Database Schema

```sql
CREATE TABLE users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    email TEXT UNIQUE NOT NULL,
    password_hash TEXT NOT NULL,
    gender TEXT NOT NULL,              -- 'male' or 'female'
    credits INTEGER DEFAULT 5,
    is_premium INTEGER DEFAULT 0,      -- Boolean flag
    premium_expires TEXT,              -- ISO datetime
    created_at TEXT DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE scans (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    energy_level INTEGER NOT NULL,     -- 0-100
    sexual_power INTEGER NOT NULL,     -- 0-100
    pupil_diameter REAL NOT NULL,      -- in mm
    light_intensity REAL NOT NULL,     -- 0-255
    autonomic_state TEXT NOT NULL,     -- JSON object
    image_quality TEXT NOT NULL,       -- 'excellent', 'good', 'poor'
    created_at TEXT DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users (id)
);

CREATE TABLE transactions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    type TEXT NOT NULL,                -- 'purchase', 'subscription'
    amount REAL NOT NULL,              -- USD
    credits INTEGER NOT NULL,
    description TEXT,
    created_at TEXT DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users (id)
);

-- Indexes for performance
CREATE INDEX idx_scans_user_date ON scans(user_id, created_at);
CREATE INDEX idx_transactions_user ON transactions(user_id);
```

---

## API Request/Response Examples

### Register User
```javascript
// Request
POST /api/auth/register
Content-Type: application/json

{
  "email": "user@example.com",
  "password": "securePass123",
  "gender": "male"
}

// Response
{
  "message": "User registered successfully",
  "token": "eyJhbGciOiJIUzI1NiIs...",
  "user": {
    "id": 1,
    "email": "user@example.com",
    "gender": "male",
    "credits": 5,
    "is_premium": false
  }
}
```

### Perform Scan
```javascript
// Request
POST /api/scan
Authorization: Bearer eyJhbGciOiJIUzI1NiIs...
Content-Type: application/json

{
  "image": "data:image/jpeg;base64,/9j/4AAQSkZJRg..."
}

// Response
{
  "success": true,
  "results": {
    "pupil_diameter_mm": 4.5,
    "light_intensity": 125.5,
    "energy_level": 85,
    "sexual_power": 78,
    "autonomic_state": {
      "state": "balanced",
      "description": "Autonomic balance - Optimal homeostasis",
      "recommendation": "Perfect state for both work and connection"
    },
    "quality": {
      "image_quality": "excellent",
      "symmetry": 0.03
    }
  },
  "remaining_credits": 4
}
```

---

## Deployment Architecture

### Development
```
┌──────────────┐
│   Developer  │
│   Machine    │
├──────────────┤
│ • Python venv│
│ • SQLite DB  │
│ • Port 5000  │
│ • Port 8080  │
└──────────────┘
```

### Production (Docker)
```
┌─────────────────────────────────────┐
│         Docker Host                 │
│                                     │
│  ┌─────────┐  ┌─────────┐         │
│  │ Nginx   │  │ Backend │         │
│  │ :80/:443│◄─┤ :5000   │         │
│  └─────────┘  └─────────┘         │
│       │             │               │
│       │        ┌─────────┐         │
│       │        │ SQLite  │         │
│       │        │ Volume  │         │
│       │        └─────────┘         │
│       │                             │
│       │        ┌─────────┐         │
│       └────────┤ Redis   │         │
│                │ :6379   │         │
│                └─────────┘         │
└─────────────────────────────────────┘
```

---

## Performance Metrics

### Expected Performance
- **Image Processing:** 1-3 seconds per scan
- **API Response Time:** < 200ms (excluding processing)
- **Concurrent Users:** 100+ (with Gunicorn workers)
- **Database Queries:** < 10ms average
- **Frontend Load Time:** < 1 second

### Scalability Considerations
- Horizontal scaling with load balancer
- Redis for session management
- CDN for static assets
- Database migration to PostgreSQL
- Message queue for async processing

---

## File Structure

```
iris-sync/
├── iris-sync.html              # Original standalone version
├── iris-sync-connected.html    # Backend-integrated version
├── README.md                   # Main documentation
├── QUICK_START.md              # Setup guide
├── docker-compose.yml          # Docker orchestration
├── start.sh                    # Startup script
├── stop.sh                     # Shutdown script
│
└── backend/
    ├── app.py                  # Main Flask application
    ├── requirements.txt        # Python dependencies
    ├── .env.example            # Configuration template
    ├── install.sh              # Installation script
    ├── test_api.py             # Test suite
    ├── Dockerfile              # Container definition
    ├── API_DOCUMENTATION.md    # API reference
    │
    ├── venv/                   # Virtual environment (created)
    ├── iris_sync.db            # SQLite database (created)
    └── logs/                   # Application logs
```

---

## Future Enhancements

### Phase 2 (Mobile Apps)
- iOS native app (Swift/SwiftUI)
- Android native app (Kotlin/Jetpack Compose)
- Push notifications
- Offline mode with sync

### Phase 3 (Advanced Features)
- Real-time partner sync mode
- AI-powered trend predictions
- Wearable device integration
- Health insights dashboard

### Phase 4 (Enterprise)
- Multi-tenant architecture
- Team analytics
- White-label solutions
- API for third-party integration

---

**Architecture designed by Dr. Richard W. Leyva G. - 2025**
