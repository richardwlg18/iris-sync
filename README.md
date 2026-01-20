# 🌌 IRIS-SYNC: Advanced Biometric Analysis System

<div align="center">

![Version](https://img.shields.io/badge/version-1.0.0-blue.svg)
![Python](https://img.shields.io/badge/python-3.9+-green.svg)
![License](https://img.shields.io/badge/license-Proprietary-red.svg)

**Decode Your Inner Cosmos Through Advanced Pupilometry**

[Features](#features) • [Installation](#installation) • [Usage](#usage) • [API](#api-documentation) • [Science](#the-science)

</div>

---

## 🎯 What is Iris-Sync?

Iris-Sync is a groundbreaking biometric application that uses smartphone camera technology to scan the human pupil and decode the autonomic nervous system in real-time. Based on scientific pupilometry research, the app reveals two critical biological indicators:

- **⚡ Energy Level**: Cognitive capacity and focus potential for work or sports
- **💙 Sexual Power**: Biological libido and receptivity (indicated by gender-specific color bars)

## ✨ Features

### 🔬 Core Technology
- Real-time pupil detection using MediaPipe Face Mesh
- Advanced computer vision with OpenCV
- AI-powered autonomic nervous system analysis
- 5-second scanning protocol with light pulse measurement
- Local processing for complete privacy

### 💎 User Experience
- Cosmic futuristic interface design
- Animated starfield and particle effects
- Gender-specific biometric profiles
- Real-time visual feedback during scanning
- Personalized biological insights

### 💰 Monetization System
- **Bio-Photonic Credits**: 1 credit per deep scan
- **Credit Packages**:
  - 10 credits - $4.99
  - 25 credits - $9.99 (Popular)
  - 50 credits - $16.99 (Best Deal)
  - 100 credits - $29.99 (Ultimate)
- **Premium Subscription** ($9.99/month):
  - Unlimited scans
  - Sync Mode (partner compatibility)
  - 90-day history tracking
  - Priority support

### 🔐 Privacy & Ethics
- ✅ No eye photos stored
- ✅ Only numerical health data saved
- ✅ All processing done locally
- ✅ Full transparency about algorithms
- ✅ GDPR/HIPAA compliant design

---

## 🚀 Installation

### Prerequisites

- Python 3.9 or higher
- Webcam or smartphone camera
- Modern web browser (Chrome, Firefox, Safari, Edge)

### Backend Setup

```bash
# Navigate to backend directory
cd backend

# Run the installation script
chmod +x install.sh
./install.sh

# Or install manually:
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
python3 app.py
```

The backend will start on `http://localhost:5000`

### Frontend Setup

Simply open `iris-sync.html` in a modern web browser. For production:

```bash
# Serve with any static file server
python3 -m http.server 8080

# Or use Node.js
npx serve .

# Or use PHP
php -S localhost:8080
```

---

## 📖 Usage

### Quick Start

1. **Open the App**: Launch `iris-sync.html` in your browser
2. **Select Gender**: Choose male or female profile
3. **Grant Camera Access**: Allow camera permissions
4. **Start Scan**: Press "START DEEP SCAN"
5. **Position Eye**: Center your eye in the circle
6. **View Results**: Get instant biometric analysis

### Understanding Your Results

#### Energy Level (⚡)
- **80-100%**: Peak cognitive state - perfect for complex tasks
- **60-79%**: Good focus capacity - suitable for most activities
- **Below 60%**: Lower energy - consider rest or lighter tasks

#### Sexual Power (💙💗)
- **80-100%**: High biological vitality - optimal hormonal balance
- **60-79%**: Moderate receptivity - balanced autonomic state
- **Below 60%**: Reduced vitality - may benefit from relaxation

#### Autonomic States
- **Sympathetic Dominant**: High alert, energized, ready for action
- **Balanced**: Optimal homeostasis, perfect for work and connection
- **Parasympathetic Dominant**: Relaxed, recovering, good for rest

---

## 🔬 The Science

### Pupilometry Research

Iris-Sync is based on decades of pupilometry research:

1. **Autonomic Nervous System**: Pupil size is controlled by the balance between sympathetic (dilates) and parasympathetic (constricts) nervous systems

2. **Cognitive Load**: Mental effort causes measurable pupil dilation (discovered by Hess & Polt, 1964)

3. **Hormonal Correlation**: Research shows testosterone levels correlate with baseline pupil diameter

4. **Emotional State**: Pupillary response varies with arousal, interest, and emotional valence

### Our Algorithm

```python
# Simplified version of our analysis
def calculate_energy_level(pupil_diameter_mm, light_intensity):
    # Optimal diameter for peak energy: 4-6mm
    if 4 <= pupil_diameter_mm <= 6:
        base_score = 100
    else:
        base_score = adjusted_for_deviation(pupil_diameter_mm)
    
    # Light response factor
    light_factor = 1 - (light_intensity / 255 * 0.3)
    
    energy = base_score * light_factor
    return clamp(energy, 0, 100)
```

### References

- Beatty, J. (1982). *Task-evoked pupillary responses, processing load, and the structure of processing resources*
- Laeng, B., et al. (2012). *Pupillometry: A Window to the Preconscious?*
- Bradley, M. M., et al. (2008). *The pupil as a measure of emotional arousal and autonomic activation*

---

## 📡 API Documentation

### Base URL
```
http://localhost:5000/api
```

### Key Endpoints

#### Authentication
```http
POST /auth/register
POST /auth/login
```

#### Scanning
```http
POST /scan              # Perform biometric scan
GET  /history          # Get scan history
```

#### Credits & Subscription
```http
POST /credits/purchase   # Buy credit packages
POST /premium/subscribe  # Activate premium
```

#### User Management
```http
GET  /user/profile      # Get user profile & stats
```

Full API documentation: [API_DOCUMENTATION.md](backend/API_DOCUMENTATION.md)

---

## 🏗️ Architecture

```
iris-sync/
├── iris-sync.html          # Frontend application
├── backend/
│   ├── app.py             # Flask API server
│   ├── requirements.txt   # Python dependencies
│   ├── install.sh         # Installation script
│   ├── .env.example       # Configuration template
│   └── API_DOCUMENTATION.md
└── README.md              # This file
```

### Tech Stack

**Frontend:**
- Pure HTML5/CSS3/JavaScript
- MediaStream API for camera access
- Canvas API for image processing
- LocalStorage for state persistence
- Responsive design (mobile-first)

**Backend:**
- Python 3.9+
- Flask (web framework)
- OpenCV (computer vision)
- MediaPipe (face mesh detection)
- SQLite (database)
- JWT (authentication)
- NumPy (numerical computing)

---

## 🔧 Configuration

### Environment Variables

Create a `.env` file in the backend directory:

```bash
SECRET_KEY=your-secure-secret-key
DATABASE=iris_sync.db
FLASK_ENV=development

# Stripe Integration (for payments)
STRIPE_PUBLIC_KEY=pk_test_...
STRIPE_SECRET_KEY=sk_test_...

# SMTP (for emails)
SMTP_SERVER=smtp.gmail.com
SMTP_USERNAME=your-email@gmail.com
SMTP_PASSWORD=your-app-password
```

---

## 🚀 Deployment

### Production Checklist

- [ ] Change `SECRET_KEY` in `.env`
- [ ] Set `FLASK_ENV=production`
- [ ] Enable HTTPS/SSL
- [ ] Configure CORS properly
- [ ] Set up database backups
- [ ] Implement rate limiting
- [ ] Add monitoring/logging
- [ ] Configure CDN for static files
- [ ] Set up Stripe webhooks
- [ ] Implement email notifications

### Docker Deployment

```dockerfile
FROM python:3.9-slim
WORKDIR /app
COPY backend/requirements.txt .
RUN pip install -r requirements.txt
COPY backend/ .
CMD ["gunicorn", "-w", "4", "-b", "0.0.0.0:5000", "app:app"]
```

```bash
docker build -t iris-sync-backend .
docker run -p 5000:5000 iris-sync-backend
```

---

## 📊 Business Model

### Revenue Streams

1. **Credit Sales**: Users purchase bio-photonic credits
   - Average: $0.40-0.50 per credit
   - Conversion rate target: 15-20%

2. **Premium Subscriptions**: $9.99/month recurring
   - Unlimited scans
   - Advanced features
   - LTV target: $120-150

3. **B2B Licensing**: Enterprise wellness programs
   - Custom pricing
   - White-label options

### Market Opportunity

- **TAM**: 2B smartphone users globally
- **SAM**: 500M health-conscious consumers
- **SOM**: 5M users Year 1 target
- **Revenue Projection**: $15-25M ARR by Year 3

---

## 🛣️ Roadmap

### Phase 1: Core Product (Q1 2025) ✅
- [x] Pupilometry algorithm
- [x] Backend API
- [x] Frontend application
- [x] Credit system
- [ ] Payment integration (Stripe)

### Phase 2: Mobile Apps (Q2 2025)
- [ ] iOS native app (Swift)
- [ ] Android native app (Kotlin)
- [ ] Push notifications
- [ ] Offline mode

### Phase 3: Advanced Features (Q3 2025)
- [ ] Sync Mode (partner compatibility)
- [ ] Long-term trend analysis
- [ ] AI-powered recommendations
- [ ] Integration with wearables

### Phase 4: Enterprise (Q4 2025)
- [ ] Corporate wellness dashboard
- [ ] Team analytics
- [ ] API for third-party integration
- [ ] White-label solutions

---

## 🤝 Contributing

This is currently a proprietary project. For collaboration inquiries:
- Email: richard@iris-sync.com
- Website: https://iris-sync.com

---

## 📄 License

Copyright © 2025 Dr. Richard W. Leyva G.  
All rights reserved.

This software is proprietary and confidential. Unauthorized copying, modification, distribution, or use of this software, via any medium, is strictly prohibited.

---

## 🙏 Acknowledgments

- MediaPipe team at Google for face mesh technology
- OpenCV community for computer vision tools
- Pupilometry researchers worldwide
- Beta testers and early adopters

---

## 📞 Support

- 📧 Email: support@iris-sync.com
- 🌐 Website: https://iris-sync.com
- 📚 Documentation: https://docs.iris-sync.com
- 💬 Discord: https://discord.gg/iris-sync

---

<div align="center">

**Made with 🧬 by Dr. Richard W. Leyva G.**

*Decode your inner cosmos*

</div>
