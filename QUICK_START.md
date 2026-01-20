# 🚀 QUICK START GUIDE - Iris-Sync Full Stack

## Complete Integration Setup in 5 Minutes

This guide will help you get the complete Iris-Sync application running with frontend and backend integrated.

---

## Prerequisites

- Python 3.9+ installed
- Modern web browser (Chrome, Firefox, Safari, Edge)
- Webcam or smartphone camera
- Terminal/Command Prompt access

---

## Step 1: Backend Setup (2 minutes)

### Option A: Automatic Installation (Recommended)

```bash
cd backend
./install.sh
```

The script will:
- ✅ Create Python virtual environment
- ✅ Install all dependencies
- ✅ Generate secure secret key
- ✅ Initialize database
- ✅ Verify installation

### Option B: Manual Installation

```bash
cd backend

# Create virtual environment
python3 -m venv venv

# Activate (Linux/Mac)
source venv/bin/activate

# Activate (Windows)
venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Copy environment file
cp .env.example .env

# Initialize database
python3 -c "from app import init_db; init_db()"
```

---

## Step 2: Start the Backend (30 seconds)

```bash
# Make sure you're in the backend directory with venv activated
python3 app.py
```

You should see:
```
🚀 Iris-Sync Backend API starting...
📡 Server running on http://localhost:5000
🔬 Pupilometry Analysis Engine: ONLINE
```

**Keep this terminal open!** The backend must be running.

---

## Step 3: Open the Frontend (30 seconds)

### Option A: Direct Browser (Simplest)

1. Open `iris-sync-connected.html` directly in your browser
2. Grant camera permissions when prompted
3. Done!

### Option B: Local Server (Better for testing)

**Using Python:**
```bash
# In the main project directory (not backend)
python3 -m http.server 8080
```

Then open: http://localhost:8080/iris-sync-connected.html

**Using Node.js:**
```bash
npx serve .
```

---

## Step 4: Test the Integration (1 minute)

### Create Your Account

1. Open the app in your browser
2. Click "Create Account"
3. Enter:
   - Email: test@example.com
   - Password: test123
   - Gender: Male or Female
4. Click "Create Account"

### Perform Your First Scan

1. Click "START DEEP SCAN"
2. Allow camera access
3. Position your eye in the center circle
4. Wait 5 seconds for analysis
5. View your results!

---

## Verification Checklist

Run these tests to verify everything works:

### Backend Health Check
```bash
curl http://localhost:5000/api/health
```

Expected response:
```json
{
  "status": "healthy",
  "version": "1.0.0",
  "timestamp": "..."
}
```

### Run Automated Tests
```bash
cd backend
python3 test_api.py
```

You should see: "✨ ALL TESTS PASSED! ✨"

---

## Troubleshooting

### Backend won't start

**Error: "ModuleNotFoundError: No module named 'flask'"**
```bash
# Make sure virtual environment is activated
source venv/bin/activate  # Linux/Mac
venv\Scripts\activate     # Windows

# Reinstall dependencies
pip install -r requirements.txt
```

**Error: "Address already in use"**
```bash
# Port 5000 is taken, kill the process
# Linux/Mac:
lsof -ti:5000 | xargs kill -9

# Or change port in app.py (last line):
app.run(debug=True, host='0.0.0.0', port=5001)
```

### Camera not working

**Error: "Unable to access camera"**
- Grant camera permissions in browser settings
- Check if another app is using the camera
- Try a different browser
- On Mac: System Preferences → Security & Privacy → Camera
- On Windows: Settings → Privacy → Camera

### Connection refused

**Error: "Failed to connect to http://localhost:5000"**
- Make sure backend is running (`python3 app.py`)
- Check if port 5000 is blocked by firewall
- Verify API_BASE_URL in frontend matches backend URL

### CORS errors

**Error: "Access-Control-Allow-Origin"**
- Backend already has CORS enabled via Flask-CORS
- If using different domain, update CORS settings in app.py:
```python
CORS(app, origins=['http://your-frontend-domain.com'])
```

---

## Configuration

### Backend Configuration (.env)

```bash
# Security
SECRET_KEY=your-generated-secret-key

# Database
DATABASE=iris_sync.db

# Server
FLASK_ENV=development
FLASK_DEBUG=True
```

### Frontend Configuration

Edit `iris-sync-connected.html` line ~690:
```javascript
const API_BASE_URL = 'http://localhost:5000/api';
```

For production:
```javascript
const API_BASE_URL = 'https://api.yourdomain.com/api';
```

---

## Default Test Account

After running `test_api.py`, a test account is created:

- **Email:** test_[timestamp]@test.com
- **Password:** test123456
- **Credits:** 15 (5 initial + 10 from test purchase)

---

## What's Included

### Backend API (Flask + Python)
- ✅ 8 RESTful endpoints
- ✅ JWT authentication
- ✅ SQLite database
- ✅ Real pupilometry analysis
- ✅ OpenCV + MediaPipe integration
- ✅ Credit system
- ✅ Scan history
- ✅ User profiles

### Frontend App (HTML/CSS/JS)
- ✅ Complete UI with cosmic theme
- ✅ User authentication (login/register)
- ✅ Real-time camera scanning
- ✅ Biometric results display
- ✅ Credit management
- ✅ Scan history
- ✅ User profile
- ✅ Responsive design

---

## Next Steps

### For Development

1. **Read the API docs:** `backend/API_DOCUMENTATION.md`
2. **Explore the code:** Start with `backend/app.py`
3. **Customize the UI:** Edit `iris-sync-connected.html`
4. **Add features:** Extend the API and frontend

### For Production

1. **Change SECRET_KEY** in `.env`
2. **Set up HTTPS** (Let's Encrypt)
3. **Use production server** (Gunicorn)
4. **Set up domain** and DNS
5. **Configure rate limiting**
6. **Add monitoring** (Sentry, CloudWatch)
7. **Implement payments** (Stripe integration)
8. **Deploy database** (PostgreSQL recommended)

---

## Docker Quick Start (Alternative)

If you prefer Docker:

```bash
# Build and start all services
docker-compose up -d

# Check status
docker-compose ps

# View logs
docker-compose logs -f

# Stop services
docker-compose down
```

Services will be available at:
- Frontend: http://localhost
- Backend: http://localhost:5000

---

## Getting Help

### Documentation
- **Backend API:** `backend/API_DOCUMENTATION.md`
- **Main README:** `README.md`
- **Code comments:** Throughout all files

### Common Issues
- Check terminal for error messages
- Verify all services are running
- Check browser console (F12) for frontend errors
- Ensure camera permissions are granted

### Support Channels
- Email: support@iris-sync.com
- GitHub Issues: (your-repo-url)
- Documentation: https://docs.iris-sync.com

---

## Success Indicators

✅ Backend shows: "Server running on http://localhost:5000"  
✅ Frontend loads without errors  
✅ Can create account and login  
✅ Camera activates when scanning  
✅ Receive scan results with energy/power levels  
✅ Credits decrease after scan  
✅ History shows past scans  

---

## Development Tips

### Hot Reload

**Backend:**
```bash
# Flask auto-reloads when files change (DEBUG=True)
python3 app.py
```

**Frontend:**
```bash
# Use live-server for auto-reload
npm install -g live-server
live-server --port=8080
```

### Database Reset

```bash
cd backend
rm iris_sync.db
python3 -c "from app import init_db; init_db()"
```

### View Database

```bash
cd backend
sqlite3 iris_sync.db
.tables
SELECT * FROM users;
.quit
```

---

## Performance Optimization

### Backend
- Use Redis for caching (included in docker-compose)
- Enable query caching
- Compress responses
- Use connection pooling

### Frontend
- Minify HTML/CSS/JS
- Compress images
- Enable browser caching
- Use CDN for static assets

---

**Ready to go? Start with Step 1!** 🚀

If you encounter any issues, refer to the Troubleshooting section or check the detailed documentation.

Good luck with Iris-Sync! 🌌
