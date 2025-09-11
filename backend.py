import os
from flask import Flask, jsonify, request, current_app
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
from flask_cors import CORS
from werkzeug.utils import secure_filename
from werkzeug.security import generate_password_hash, check_password_hash
from flask_jwt_extended import JWTManager, create_access_token, jwt_required, get_jwt_identity

HOME_ROUTE = "http://127.0.0.1:5000/"
UPLOAD_FOLDER = 'static/uploads'
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif'}

# Initialize Flask app
app = Flask(__name__)
CORS(app)

# Config
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///photos.db'  # For development; switch to PostgreSQL/MySQL for production
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['JWT_SECRET_KEY'] = 'super-secret-key'

# Initialize DB and Migrations
db = SQLAlchemy(app)
migrate = Migrate(app, db)
jwt = JWTManager(app)

# Helper Function to Check File Type
def allowed_file(filename):
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

# ---------- MODELS ----------
class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    password = db.Column(db.String(200), nullable=False)

# Example Photo model
class Photo(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(100), nullable=False)
    url = db.Column(db.String(200), nullable=False)

    def to_dict(self):
        return {'id': self.id, 'title': self.title, 'url': self.url}

# Create tables within app context
with app.app_context():
    db.create_all()

# ---------- AUTH ROUTES ----------
@app.route('/register', methods=['POST'])
def register():
    data = request.get_json()
    username = data.get('username')
    password = generate_password_hash(data.get('password'))
    if User.query.filter_by(username=username).first():
        return jsonify({'error': 'User already exists'}), 400
    user = User(username=username, password=password)
    db.session.add(user)
    db.session.commit()
    return jsonify({'msg': 'User registered successfully'}), 201

@app.route('/login', methods=['POST'])
def login():
    data = request.get_json()
    username = data.get('username')
    password = data.get('password')

    # Find user in DB
    user = User.query.filter_by(username=username).first()
    if not user or not check_password_hash(user.password, password):
        return jsonify({'error': 'Invalid credentials'}), 401

    # Create JWT token using a string identity
    access_token = create_access_token(identity=str(user.id))
    return jsonify({'access_token': access_token}), 200

# ---------- PROTECTED ROUTES ----------
## ---------- USER ROUTES ----------
@app.route('/users', methods=['GET'])
@jwt_required()
def list_users():
    users = User.query.all()
    return jsonify([
        {'id': user.id, 'username': user.username} for user in users
    ])

@app.route('/users/<int:user_id>', methods=['DELETE'])
@jwt_required()
def delete_user(user_id):
    user = User.query.get(user_id)
    if not user:
        return jsonify({'error': 'User not found'}), 404
    db.session.delete(user)
    db.session.commit()
    return jsonify({'message': 'User deleted successfully'}), 200

@app.route('/whoami', methods=['GET'])
@jwt_required()
def whoami():
    user_id = get_jwt_identity()  # retrieves the identity from the token
    user = User.query.get(int(user_id))
    return jsonify({'id': user.id, 'username': user.username})

## ---------- PHOTO ROUTES ----------
@app.route('/')
def home():
    return jsonify({'message': 'Photo selling app backend is running!'})

@app.route('/photos', methods=['GET'])
def get_photos():
    photos = Photo.query.all()
    return jsonify([photo.to_dict() for photo in photos])

@app.route('/photos', methods=['POST'])
@jwt_required()
def add_photo():
    # 1️⃣ Handle file upload
    if 'file' in request.files:
        file = request.files['file']
        if file.filename == '':
            return jsonify({'error': 'No selected file'}), 400
        if allowed_file(file.filename):
            # Save file to "static/uploads"
            filename = secure_filename(file.filename)
            filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
            file.save(filepath)
            # Add record to DB
            new_photo = Photo(title = filename, url = HOME_ROUTE + UPLOAD_FOLDER + f"/{filename}")
            db.session.add(new_photo)
            db.session.commit()
            return jsonify(new_photo.to_dict()), 201
        else:
            return jsonify({'error': 'Invalid file type'}), 400

    # 2️⃣ Handle JSON (optional)
    if request.is_json:
        data = request.get_json()
        if 'title' in data and 'url' in data:
            return jsonify({'title': data['title'], 'url': data['url']}), 201
        else:
            return jsonify({'error': 'Missing title or url'}), 400

    # 3️⃣ If neither, return error
    return jsonify({'error': 'No file or JSON provided'}), 400

@app.route('/view-photos')
def view_photos():
    # No need for app_context here, because this is inside a route
    photos = Photo.query.all()
    # Convert each photo to a dictionary for easy viewing
    return jsonify([photo.to_dict() for photo in photos])

@app.route('/photos/<int:photo_id>', methods=['DELETE'])
@jwt_required()
def delete_photo(photo_id):
    photo = Photo.query.get(photo_id)
    if not photo:
        return jsonify({'error': 'Photo not found'}), 404
    
    # Delete file from filesystem
    file_path = os.path.join(current_app.root_path, photo.url.lstrip("/"))
    if os.path.exists(file_path):
        os.remove(file_path)
    
    # Delete from database
    db.session.delete(photo)
    db.session.commit()
    return jsonify({'message': f'Photo {photo_id} deleted successfully'}), 200

@app.route('/photos/<int:id>', methods=['PUT'])
@jwt_required()
def update_photo(id):
    photo = Photo.query.get_or_404(id)
    data = request.get_json()
    photo.title = data.get('title', photo.title)
    photo.url = data.get('url', photo.url)
    db.session.commit()
    return jsonify(photo.to_dict())

if __name__ == '__main__':
    app.run(debug=True)