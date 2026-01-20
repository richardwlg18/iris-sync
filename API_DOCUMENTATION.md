# IRIS-SYNC API Documentation

## Base URL
```
Development: http://localhost:5000/api
Production: https://api.iris-sync.com/api
```

## Authentication
All protected endpoints require a JWT token in the Authorization header:
```
Authorization: Bearer <your-jwt-token>
```

---

## Endpoints

### 1. Health Check
**GET** `/health`

Check if the API is running.

**Response:**
```json
{
  "status": "healthy",
  "version": "1.0.0",
  "timestamp": "2025-01-16T10:30:00"
}
```

---

### 2. Register User
**POST** `/auth/register`

Create a new user account.

**Request Body:**
```json
{
  "email": "user@example.com",
  "password": "securePassword123",
  "gender": "male"  // or "female"
}
```

**Response:**
```json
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

**Status Codes:**
- `201` Created
- `400` Missing required fields
- `400` Email already registered

---

### 3. Login
**POST** `/auth/login`

Authenticate and get a token.

**Request Body:**
```json
{
  "email": "user@example.com",
  "password": "securePassword123"
}
```

**Response:**
```json
{
  "message": "Login successful",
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

**Status Codes:**
- `200` OK
- `400` Missing credentials
- `401` Invalid credentials

---

### 4. Perform Scan
**POST** `/scan` 🔒

Analyze a pupil image and get biometric results.

**Headers:**
```
Authorization: Bearer <token>
Content-Type: application/json
```

**Request Body:**
```json
{
  "image": "data:image/jpeg;base64,/9j/4AAQSkZJRg..."
}
```

**Response:**
```json
{
  "success": true,
  "results": {
    "pupil_diameter_mm": 4.5,
    "pupil_diameter_pixels": 33.75,
    "light_intensity": 125.5,
    "energy_level": 85,
    "sexual_power": 78,
    "autonomic_state": {
      "state": "balanced",
      "description": "Autonomic balance - Optimal homeostasis",
      "recommendation": "Perfect state for both work and connection"
    },
    "quality": {
      "left_eye_detected": true,
      "right_eye_detected": true,
      "symmetry": 0.03,
      "image_quality": "excellent"
    },
    "timestamp": "2025-01-16T10:30:00"
  },
  "remaining_credits": 4
}
```

**Status Codes:**
- `200` OK
- `400` No image provided / Analysis failed
- `401` Unauthorized
- `402` Insufficient credits

---

### 5. Get Scan History
**GET** `/history` 🔒

Retrieve past scans (last 10 for free users, all for premium).

**Response:**
```json
{
  "success": true,
  "history": [
    {
      "energy_level": 85,
      "sexual_power": 78,
      "pupil_diameter": 4.5,
      "autonomic_state": {
        "state": "balanced",
        "description": "...",
        "recommendation": "..."
      },
      "quality": "excellent",
      "date": "2025-01-16T10:30:00"
    }
  ],
  "is_premium": false
}
```

---

### 6. Purchase Credits
**POST** `/credits/purchase` 🔒

Buy credit packages.

**Request Body:**
```json
{
  "package": "popular"  // basic, popular, best, ultimate
}
```

**Available Packages:**
- `basic`: 10 credits for $4.99
- `popular`: 25 credits for $9.99
- `best`: 50 credits for $16.99
- `ultimate`: 100 credits for $29.99

**Response:**
```json
{
  "success": true,
  "message": "Successfully purchased 25 credits",
  "credits": 30
}
```

---

### 7. Subscribe to Premium
**POST** `/premium/subscribe` 🔒

Activate premium subscription.

**Response:**
```json
{
  "success": true,
  "message": "Premium subscription activated",
  "expires": "2025-02-16T10:30:00"
}
```

**Premium Benefits:**
- Unlimited scans
- 90-day history
- Sync Mode (partner compatibility)
- Priority support

---

### 8. Get User Profile
**GET** `/user/profile` 🔒

Get user profile and statistics.

**Response:**
```json
{
  "user": {
    "id": 1,
    "email": "user@example.com",
    "gender": "male",
    "credits": 25,
    "is_premium": false,
    "premium_expires": null,
    "created_at": "2025-01-01T00:00:00"
  },
  "statistics": {
    "total_scans": 15,
    "average_energy": 78.5,
    "average_power": 72.3
  }
}
```

---

## Error Responses

All errors follow this format:

```json
{
  "error": "Error message description"
}
```

**Common Status Codes:**
- `400` Bad Request - Invalid input
- `401` Unauthorized - Missing or invalid token
- `402` Payment Required - Insufficient credits
- `404` Not Found - Resource doesn't exist
- `500` Internal Server Error - Server issue

---

## Image Format

Images must be sent as base64-encoded strings with data URI format:

```javascript
const canvas = document.createElement('canvas');
const ctx = canvas.getContext('2d');
// ... draw video frame to canvas
const imageData = canvas.toDataURL('image/jpeg', 0.9);

// Send to API
fetch('/api/scan', {
  method: 'POST',
  headers: {
    'Authorization': `Bearer ${token}`,
    'Content-Type': 'application/json'
  },
  body: JSON.stringify({ image: imageData })
});
```

---

## Rate Limiting

- **Free users**: 30 scans per hour
- **Premium users**: Unlimited

Rate limit headers:
```
X-RateLimit-Limit: 30
X-RateLimit-Remaining: 25
X-RateLimit-Reset: 1642348800
```

---

## Pupilometry Science

### Energy Level Calculation
Based on:
1. **Pupil diameter** (4-6mm optimal)
2. **Light response** (faster = higher arousal)
3. **Sympathetic activation** (larger pupils = more energy)

**Formula:**
```python
if diameter >= 4 and diameter <= 6:
    base_score = 100
energy = base_score * light_factor * arousal_factor
```

### Sexual Power Calculation
Based on:
1. **Hormonal balance** (reflected in pupil size)
2. **Autonomic tone** (parasympathetic vs sympathetic)
3. **Circadian rhythm** (morning/evening peaks)

**Research References:**
- Sympathetic activation correlates with testosterone
- Pupil reactivity indicates hormonal balance
- Autonomic state reflects sexual receptivity

---

## Testing

### Using cURL

**Register:**
```bash
curl -X POST http://localhost:5000/api/auth/register \
  -H "Content-Type: application/json" \
  -d '{"email":"test@test.com","password":"test123","gender":"male"}'
```

**Login:**
```bash
curl -X POST http://localhost:5000/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email":"test@test.com","password":"test123"}'
```

**Get Profile:**
```bash
curl http://localhost:5000/api/user/profile \
  -H "Authorization: Bearer YOUR_TOKEN_HERE"
```

---

## Production Deployment

### Using Gunicorn

```bash
gunicorn -w 4 -b 0.0.0.0:5000 app:app
```

### Using Docker

```dockerfile
FROM python:3.9-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
CMD ["gunicorn", "-w", "4", "-b", "0.0.0.0:5000", "app:app"]
```

---

## Security Best Practices

1. **Always use HTTPS in production**
2. **Change SECRET_KEY** in production
3. **Implement rate limiting** (use Flask-Limiter)
4. **Validate all inputs** server-side
5. **Use strong passwords** (enforce complexity)
6. **Rotate JWT tokens** regularly
7. **Sanitize database queries** (already using parameterized queries)

---

## Support

For issues or questions:
- Email: support@iris-sync.com
- Documentation: https://docs.iris-sync.com
- GitHub: https://github.com/iris-sync/api

---

**Developed by Dr. Richard W. Leyva G. - 2025**
