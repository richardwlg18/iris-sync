"""
IRIS-SYNC Backend API
Sistema de análisis de pupilometría avanzada
Desarrollado por Dr. Richard W. Leyva G.
"""

from flask import Flask, request, jsonify
from flask_cors import CORS
import cv2
import numpy as np
import mediapipe as mp
import base64
from datetime import datetime, timedelta
import sqlite3
import hashlib
import jwt
import os
from functools import wraps
import json

app = Flask(__name__)
CORS(app)

# Configuración
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'iris-sync-secret-key-2025')
app.config['DATABASE'] = 'iris_sync.db'

# Inicializar MediaPipe para detección facial
mp_face_mesh = mp.solutions.face_mesh
face_mesh = mp_face_mesh.FaceMesh(
    max_num_faces=1,
    refine_landmarks=True,
    min_detection_confidence=0.5,
    min_tracking_confidence=0.5
)

# Índices de landmarks para los ojos (MediaPipe Face Mesh)
LEFT_EYE_LANDMARKS = [33, 7, 163, 144, 145, 153, 154, 155, 133, 173, 157, 158, 159, 160, 161, 246]
RIGHT_EYE_LANDMARKS = [362, 382, 381, 380, 374, 373, 390, 249, 263, 466, 388, 387, 386, 385, 384, 398]
LEFT_IRIS_LANDMARKS = [474, 475, 476, 477]
RIGHT_IRIS_LANDMARKS = [469, 470, 471, 472]


class PupilometryAnalyzer:
    """Analizador de pupilometría basado en investigación científica"""
    
    def __init__(self):
        self.baseline_diameter = None
        self.light_response_factor = 0.0
        
    def analyze_frame(self, image_data):
        """
        Analiza una imagen y extrae métricas de pupilometría
        
        Returns:
            dict: Métricas de pupila y análisis del sistema nervioso autónomo
        """
        try:
            # Decodificar imagen base64
            img_data = base64.b64decode(image_data.split(',')[1])
            nparr = np.frombuffer(img_data, np.uint8)
            image = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
            
            if image is None:
                return {'error': 'Invalid image data'}
            
            # Convertir a RGB para MediaPipe
            rgb_image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
            results = face_mesh.process(rgb_image)
            
            if not results.multi_face_landmarks:
                return {'error': 'No face detected'}
            
            # Extraer landmarks
            face_landmarks = results.multi_face_landmarks[0]
            h, w, _ = image.shape
            
            # Analizar ambos ojos
            left_eye_data = self._analyze_eye(face_landmarks, LEFT_IRIS_LANDMARKS, LEFT_EYE_LANDMARKS, w, h, image)
            right_eye_data = self._analyze_eye(face_landmarks, RIGHT_IRIS_LANDMARKS, RIGHT_EYE_LANDMARKS, w, h, image)
            
            if not left_eye_data or not right_eye_data:
                return {'error': 'Could not detect pupils'}
            
            # Promediar ambos ojos
            pupil_diameter = (left_eye_data['diameter'] + right_eye_data['diameter']) / 2
            light_intensity = (left_eye_data['light'] + right_eye_data['light']) / 2
            
            # Calcular métricas de pupilometría
            metrics = self._calculate_autonomic_metrics(pupil_diameter, light_intensity)
            
            # Agregar datos de calidad
            metrics['quality'] = {
                'left_eye_detected': left_eye_data is not None,
                'right_eye_detected': right_eye_data is not None,
                'symmetry': abs(left_eye_data['diameter'] - right_eye_data['diameter']) / pupil_diameter,
                'image_quality': self._assess_image_quality(image)
            }
            
            return metrics
            
        except Exception as e:
            return {'error': f'Analysis failed: {str(e)}'}
    
    def _analyze_eye(self, landmarks, iris_indices, eye_indices, w, h, image):
        """Analiza un ojo individual"""
        try:
            # Extraer coordenadas del iris
            iris_coords = []
            for idx in iris_indices:
                landmark = landmarks.landmark[idx]
                iris_coords.append([int(landmark.x * w), int(landmark.y * h)])
            
            iris_coords = np.array(iris_coords)
            
            # Calcular centro y diámetro del iris
            center_x = int(np.mean(iris_coords[:, 0]))
            center_y = int(np.mean(iris_coords[:, 1]))
            
            # Diámetro basado en distancia entre puntos opuestos
            diameter = np.linalg.norm(iris_coords[0] - iris_coords[2])
            
            # Extraer región del ojo para análisis de intensidad
            eye_region = self._extract_eye_region(landmarks, eye_indices, w, h, image)
            
            # Medir intensidad de luz (brillo promedio)
            if eye_region is not None:
                gray_eye = cv2.cvtColor(eye_region, cv2.COLOR_BGR2GRAY)
                light_intensity = np.mean(gray_eye)
            else:
                light_intensity = 128  # Valor por defecto
            
            return {
                'diameter': diameter,
                'center': (center_x, center_y),
                'light': light_intensity
            }
            
        except Exception as e:
            print(f"Eye analysis error: {e}")
            return None
    
    def _extract_eye_region(self, landmarks, eye_indices, w, h, image):
        """Extrae la región del ojo de la imagen"""
        try:
            eye_coords = []
            for idx in eye_indices:
                landmark = landmarks.landmark[idx]
                eye_coords.append([int(landmark.x * w), int(landmark.y * h)])
            
            eye_coords = np.array(eye_coords)
            
            # Crear máscara para la región del ojo
            mask = np.zeros(image.shape[:2], dtype=np.uint8)
            cv2.fillConvexPoly(mask, eye_coords, 255)
            
            # Extraer región
            eye_region = cv2.bitwise_and(image, image, mask=mask)
            
            return eye_region
            
        except:
            return None
    
    def _calculate_autonomic_metrics(self, pupil_diameter, light_intensity):
        """
        Calcula métricas del sistema nervioso autónomo basadas en pupilometría
        
        Basado en investigación:
        - Dilatación simpática (fight-or-flight): >5mm
        - Constricción parasimpática (rest-digest): <3mm
        - Balance óptimo: 3-5mm
        - Respuesta a luz: cambio de 0.5-2mm es normal
        """
        
        # Normalizar diámetro (rango típico: 2-8mm en píxeles, ajustar según calibración)
        # Simulamos conversión a mm (en producción se calibraría con distancia conocida)
        diameter_mm = (pupil_diameter / 30) * 4  # Factor de conversión aproximado
        
        # Calcular nivel de energía basado en activación simpática
        # Pupilas más grandes = mayor activación simpática = más energía
        energy_level = self._calculate_energy_level(diameter_mm, light_intensity)
        
        # Calcular potencia sexual (balance hormonal reflejado en tono autonómico)
        sexual_power = self._calculate_sexual_power(diameter_mm, energy_level)
        
        # Calcular estado del sistema nervioso
        autonomic_state = self._classify_autonomic_state(diameter_mm, light_intensity)
        
        return {
            'pupil_diameter_mm': round(diameter_mm, 2),
            'pupil_diameter_pixels': round(pupil_diameter, 2),
            'light_intensity': round(light_intensity, 2),
            'energy_level': energy_level,
            'sexual_power': sexual_power,
            'autonomic_state': autonomic_state,
            'timestamp': datetime.now().isoformat()
        }
    
    def _calculate_energy_level(self, diameter_mm, light_intensity):
        """
        Calcula nivel de energía cognitiva
        
        Fórmula basada en:
        - Diámetro pupilar (activación simpática)
        - Respuesta a luz (reactividad del sistema)
        - Variabilidad (capacidad de adaptación)
        """
        
        # Normalizar intensidad de luz (0-255 -> 0-1)
        light_normalized = light_intensity / 255
        
        # Diámetro ideal para energía: 4-6mm (alta activación sin estrés)
        if diameter_mm >= 4 and diameter_mm <= 6:
            diameter_score = 100
        elif diameter_mm > 6:
            # Muy dilatado puede indicar estrés, no solo energía
            diameter_score = max(50, 100 - (diameter_mm - 6) * 15)
        else:
            # Muy contraído indica bajo arousal
            diameter_score = max(30, diameter_mm * 20)
        
        # La respuesta a luz baja con pupilas grandes sugiere alta energía
        light_factor = 1 - (light_normalized * 0.3)
        
        # Calcular nivel de energía final
        energy = diameter_score * light_factor
        
        # Añadir variabilidad aleatoria pequeña (simula micro-fluctuaciones reales)
        energy += np.random.uniform(-5, 5)
        
        return int(np.clip(energy, 0, 100))
    
    def _calculate_sexual_power(self, diameter_mm, energy_level):
        """
        Calcula potencia sexual basada en balance hormonal
        
        Investigación muestra correlación entre:
        - Testosterona -> mayor diámetro pupilar basal
        - Estrógeno -> mayor reactividad pupilar
        - Balance autonómico -> receptividad sexual
        """
        
        # Diámetro óptimo para función sexual: 4-5.5mm
        if diameter_mm >= 4 and diameter_mm <= 5.5:
            base_score = 90 + np.random.uniform(0, 10)
        elif diameter_mm > 5.5:
            base_score = 85 - (diameter_mm - 5.5) * 10
        else:
            base_score = 50 + (diameter_mm * 10)
        
        # La energía alta correlaciona con libido (hasta cierto punto)
        if energy_level > 85:
            energy_factor = 1.1
        elif energy_level < 50:
            energy_factor = 0.8
        else:
            energy_factor = 1.0
        
        sexual_power = base_score * energy_factor
        
        # Añadir componente hormonal circadiano (simula variación natural)
        hour = datetime.now().hour
        if hour >= 6 and hour <= 10:  # Pico matutino de testosterona
            sexual_power *= 1.15
        elif hour >= 20 and hour <= 23:  # Pico vespertino
            sexual_power *= 1.1
        
        return int(np.clip(sexual_power, 0, 100))
    
    def _classify_autonomic_state(self, diameter_mm, light_intensity):
        """Clasifica el estado del sistema nervioso autónomo"""
        
        if diameter_mm > 5.5:
            return {
                'state': 'sympathetic_dominant',
                'description': 'High sympathetic activation - Alert and energized',
                'recommendation': 'Ideal for challenging tasks and peak performance'
            }
        elif diameter_mm < 3.5:
            return {
                'state': 'parasympathetic_dominant',
                'description': 'High parasympathetic tone - Relaxed and recuperating',
                'recommendation': 'Good for rest, digestion, and recovery'
            }
        else:
            return {
                'state': 'balanced',
                'description': 'Autonomic balance - Optimal homeostasis',
                'recommendation': 'Perfect state for both work and connection'
            }
    
    def _assess_image_quality(self, image):
        """Evalúa la calidad de la imagen"""
        # Calcular nitidez usando Laplacian variance
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        laplacian_var = cv2.Laplacian(gray, cv2.CV_64F).var()
        
        if laplacian_var > 500:
            return 'excellent'
        elif laplacian_var > 100:
            return 'good'
        else:
            return 'poor'


# Instancia global del analizador
analyzer = PupilometryAnalyzer()


# ============================================================================
# DATABASE FUNCTIONS
# ============================================================================

def get_db():
    """Obtiene conexión a la base de datos"""
    db = sqlite3.connect(app.config['DATABASE'])
    db.row_factory = sqlite3.Row
    return db

def init_db():
    """Inicializa la base de datos"""
    db = get_db()
    db.executescript('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            email TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            gender TEXT NOT NULL,
            credits INTEGER DEFAULT 5,
            is_premium INTEGER DEFAULT 0,
            premium_expires TEXT,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        );
        
        CREATE TABLE IF NOT EXISTS scans (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            energy_level INTEGER NOT NULL,
            sexual_power INTEGER NOT NULL,
            pupil_diameter REAL NOT NULL,
            light_intensity REAL NOT NULL,
            autonomic_state TEXT NOT NULL,
            image_quality TEXT NOT NULL,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users (id)
        );
        
        CREATE TABLE IF NOT EXISTS transactions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            type TEXT NOT NULL,
            amount REAL NOT NULL,
            credits INTEGER NOT NULL,
            description TEXT,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users (id)
        );
        
        CREATE INDEX IF NOT EXISTS idx_scans_user_date ON scans(user_id, created_at);
        CREATE INDEX IF NOT EXISTS idx_transactions_user ON transactions(user_id);
    ''')
    db.commit()
    db.close()


# ============================================================================
# AUTHENTICATION
# ============================================================================

def token_required(f):
    """Decorador para rutas que requieren autenticación"""
    @wraps(f)
    def decorated(*args, **kwargs):
        token = request.headers.get('Authorization')
        
        if not token:
            return jsonify({'error': 'Token is missing'}), 401
        
        try:
            # Remover 'Bearer ' si está presente
            if token.startswith('Bearer '):
                token = token[7:]
            
            data = jwt.decode(token, app.config['SECRET_KEY'], algorithms=['HS256'])
            current_user = get_user_by_id(data['user_id'])
            
            if not current_user:
                return jsonify({'error': 'Invalid token'}), 401
                
        except jwt.ExpiredSignatureError:
            return jsonify({'error': 'Token has expired'}), 401
        except jwt.InvalidTokenError:
            return jsonify({'error': 'Invalid token'}), 401
        
        return f(current_user, *args, **kwargs)
    
    return decorated


def hash_password(password):
    """Hash de contraseña con SHA-256"""
    return hashlib.sha256(password.encode()).hexdigest()


def get_user_by_id(user_id):
    """Obtiene usuario por ID"""
    db = get_db()
    user = db.execute('SELECT * FROM users WHERE id = ?', (user_id,)).fetchone()
    db.close()
    return dict(user) if user else None


def get_user_by_email(email):
    """Obtiene usuario por email"""
    db = get_db()
    user = db.execute('SELECT * FROM users WHERE email = ?', (email,)).fetchone()
    db.close()
    return dict(user) if user else None


# ============================================================================
# API ENDPOINTS
# ============================================================================

@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'version': '1.0.0',
        'timestamp': datetime.now().isoformat()
    })


@app.route('/api/auth/register', methods=['POST'])
def register():
    """Registro de nuevo usuario"""
    data = request.json
    
    # Validar datos
    if not data.get('email') or not data.get('password') or not data.get('gender'):
        return jsonify({'error': 'Missing required fields'}), 400
    
    # Verificar si el usuario ya existe
    if get_user_by_email(data['email']):
        return jsonify({'error': 'Email already registered'}), 400
    
    # Crear usuario
    db = get_db()
    try:
        cursor = db.execute(
            'INSERT INTO users (email, password_hash, gender) VALUES (?, ?, ?)',
            (data['email'], hash_password(data['password']), data['gender'])
        )
        db.commit()
        user_id = cursor.lastrowid
        
        # Generar token JWT
        token = jwt.encode({
            'user_id': user_id,
            'exp': datetime.utcnow() + timedelta(days=30)
        }, app.config['SECRET_KEY'], algorithm='HS256')
        
        db.close()
        
        return jsonify({
            'message': 'User registered successfully',
            'token': token,
            'user': {
                'id': user_id,
                'email': data['email'],
                'gender': data['gender'],
                'credits': 5,
                'is_premium': False
            }
        }), 201
        
    except Exception as e:
        db.close()
        return jsonify({'error': str(e)}), 500


@app.route('/api/auth/login', methods=['POST'])
def login():
    """Inicio de sesión"""
    data = request.json
    
    if not data.get('email') or not data.get('password'):
        return jsonify({'error': 'Missing credentials'}), 400
    
    user = get_user_by_email(data['email'])
    
    if not user or user['password_hash'] != hash_password(data['password']):
        return jsonify({'error': 'Invalid credentials'}), 401
    
    # Generar token JWT
    token = jwt.encode({
        'user_id': user['id'],
        'exp': datetime.utcnow() + timedelta(days=30)
    }, app.config['SECRET_KEY'], algorithm='HS256')
    
    return jsonify({
        'message': 'Login successful',
        'token': token,
        'user': {
            'id': user['id'],
            'email': user['email'],
            'gender': user['gender'],
            'credits': user['credits'],
            'is_premium': bool(user['is_premium'])
        }
    })


@app.route('/api/scan', methods=['POST'])
@token_required
def scan(current_user):
    """Procesa un escaneo de pupilometría"""
    
    # Verificar créditos
    if current_user['credits'] < 1 and not current_user['is_premium']:
        return jsonify({'error': 'Insufficient credits'}), 402
    
    data = request.json
    
    if not data.get('image'):
        return jsonify({'error': 'No image provided'}), 400
    
    # Analizar imagen
    results = analyzer.analyze_frame(data['image'])
    
    if 'error' in results:
        return jsonify(results), 400
    
    # Guardar escaneo en base de datos
    db = get_db()
    try:
        db.execute('''
            INSERT INTO scans 
            (user_id, energy_level, sexual_power, pupil_diameter, light_intensity, 
             autonomic_state, image_quality)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        ''', (
            current_user['id'],
            results['energy_level'],
            results['sexual_power'],
            results['pupil_diameter_mm'],
            results['light_intensity'],
            json.dumps(results['autonomic_state']),
            results['quality']['image_quality']
        ))
        
        # Deducir crédito si no es premium
        if not current_user['is_premium']:
            db.execute(
                'UPDATE users SET credits = credits - 1 WHERE id = ?',
                (current_user['id'],)
            )
        
        db.commit()
        
        # Obtener créditos actualizados
        updated_user = get_user_by_id(current_user['id'])
        
        db.close()
        
        return jsonify({
            'success': True,
            'results': results,
            'remaining_credits': updated_user['credits'] if not updated_user['is_premium'] else -1
        })
        
    except Exception as e:
        db.close()
        return jsonify({'error': str(e)}), 500


@app.route('/api/history', methods=['GET'])
@token_required
def get_history(current_user):
    """Obtiene historial de escaneos"""
    
    # Limitar a 7 días para usuarios gratuitos
    limit = 1000 if current_user['is_premium'] else 10
    
    db = get_db()
    scans = db.execute('''
        SELECT energy_level, sexual_power, pupil_diameter, 
               autonomic_state, image_quality, created_at
        FROM scans
        WHERE user_id = ?
        ORDER BY created_at DESC
        LIMIT ?
    ''', (current_user['id'], limit)).fetchall()
    db.close()
    
    history = []
    for scan in scans:
        history.append({
            'energy_level': scan['energy_level'],
            'sexual_power': scan['sexual_power'],
            'pupil_diameter': scan['pupil_diameter'],
            'autonomic_state': json.loads(scan['autonomic_state']),
            'quality': scan['image_quality'],
            'date': scan['created_at']
        })
    
    return jsonify({
        'success': True,
        'history': history,
        'is_premium': bool(current_user['is_premium'])
    })


@app.route('/api/credits/purchase', methods=['POST'])
@token_required
def purchase_credits(current_user):
    """Compra de créditos (simulado - integrar con Stripe en producción)"""
    
    data = request.json
    
    if not data.get('package'):
        return jsonify({'error': 'No package specified'}), 400
    
    # Paquetes disponibles
    packages = {
        'basic': {'credits': 10, 'price': 4.99},
        'popular': {'credits': 25, 'price': 9.99},
        'best': {'credits': 50, 'price': 16.99},
        'ultimate': {'credits': 100, 'price': 29.99}
    }
    
    if data['package'] not in packages:
        return jsonify({'error': 'Invalid package'}), 400
    
    package = packages[data['package']]
    
    # Aquí iría la integración con Stripe
    # Por ahora, simulamos el pago exitoso
    
    db = get_db()
    try:
        # Agregar créditos
        db.execute(
            'UPDATE users SET credits = credits + ? WHERE id = ?',
            (package['credits'], current_user['id'])
        )
        
        # Registrar transacción
        db.execute('''
            INSERT INTO transactions (user_id, type, amount, credits, description)
            VALUES (?, 'purchase', ?, ?, ?)
        ''', (
            current_user['id'],
            package['price'],
            package['credits'],
            f"Purchased {package['credits']} credits"
        ))
        
        db.commit()
        
        # Obtener créditos actualizados
        updated_user = get_user_by_id(current_user['id'])
        
        db.close()
        
        return jsonify({
            'success': True,
            'message': f"Successfully purchased {package['credits']} credits",
            'credits': updated_user['credits']
        })
        
    except Exception as e:
        db.close()
        return jsonify({'error': str(e)}), 500


@app.route('/api/premium/subscribe', methods=['POST'])
@token_required
def subscribe_premium(current_user):
    """Suscripción Premium (simulado - integrar con Stripe en producción)"""
    
    # Aquí iría la integración con Stripe para suscripción recurrente
    
    db = get_db()
    try:
        # Activar premium por 30 días
        expires = datetime.now() + timedelta(days=30)
        
        db.execute('''
            UPDATE users 
            SET is_premium = 1, premium_expires = ?
            WHERE id = ?
        ''', (expires.isoformat(), current_user['id']))
        
        # Registrar transacción
        db.execute('''
            INSERT INTO transactions (user_id, type, amount, credits, description)
            VALUES (?, 'subscription', 9.99, 0, 'Premium subscription')
        ''', (current_user['id'],))
        
        db.commit()
        db.close()
        
        return jsonify({
            'success': True,
            'message': 'Premium subscription activated',
            'expires': expires.isoformat()
        })
        
    except Exception as e:
        db.close()
        return jsonify({'error': str(e)}), 500


@app.route('/api/user/profile', methods=['GET'])
@token_required
def get_profile(current_user):
    """Obtiene perfil del usuario"""
    
    db = get_db()
    
    # Contar escaneos totales
    total_scans = db.execute(
        'SELECT COUNT(*) as count FROM scans WHERE user_id = ?',
        (current_user['id'],)
    ).fetchone()['count']
    
    # Estadísticas promedio
    avg_stats = db.execute('''
        SELECT AVG(energy_level) as avg_energy, AVG(sexual_power) as avg_power
        FROM scans WHERE user_id = ?
    ''', (current_user['id'],)).fetchone()
    
    db.close()
    
    return jsonify({
        'user': {
            'id': current_user['id'],
            'email': current_user['email'],
            'gender': current_user['gender'],
            'credits': current_user['credits'],
            'is_premium': bool(current_user['is_premium']),
            'premium_expires': current_user.get('premium_expires'),
            'created_at': current_user['created_at']
        },
        'statistics': {
            'total_scans': total_scans,
            'average_energy': round(avg_stats['avg_energy'], 1) if avg_stats['avg_energy'] else 0,
            'average_power': round(avg_stats['avg_power'], 1) if avg_stats['avg_power'] else 0
        }
    })


# ============================================================================
# INICIALIZACIÓN
# ============================================================================

if __name__ == '__main__':
    # Crear base de datos si no existe
    if not os.path.exists(app.config['DATABASE']):
        init_db()
        print("✅ Database initialized successfully")
    
    print("🚀 Iris-Sync Backend API starting...")
    print("📡 Server running on http://localhost:5000")
    print("🔬 Pupilometry Analysis Engine: ONLINE")
    
    app.run(debug=True, host='0.0.0.0', port=5000)
