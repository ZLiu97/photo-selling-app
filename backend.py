import os
from werkzeug.utils import secure_filename
from flask import Flask, jsonify, request
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
from werkzeug.utils import secure_filename

UPLOAD_FOLDER = 'static/uploads'
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif'}

# Initialize Flask app
app = Flask(__name__)

# Config
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///photos.db'  # For development; switch to PostgreSQL/MySQL for production
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# Initialize DB and Migrations
db = SQLAlchemy(app)
migrate = Migrate(app, db)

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

# Helper Function to Check File Type
def allowed_file(filename):
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

# Routes
@app.route('/')
def home():
    return jsonify({'message': 'Photo selling app backend is running!'})

@app.route('/photos', methods=['GET'])
def get_photos():
    photos = Photo.query.all()
    return jsonify([photo.to_dict() for photo in photos])

@app.route('/photos', methods=['POST'])
def add_photo():
    # 1️⃣ Handle file upload
    if 'file' in request.files:
        file = request.files['file']
        if file.filename == '':
            return jsonify({'error': 'No selected file'}), 400
        if allowed_file(file.filename):
            filename = secure_filename(file.filename)
            filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
            file.save(filepath)
            return jsonify({'filename': filename, 'url': f'/static/uploads/{filename}'}), 201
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
def delete_photo(photo_id):
    photo = Photo.query.get(photo_id)
    if not photo:
        return jsonify({'error': 'Photo not found'}), 404

    db.session.delete(photo)
    db.session.commit()
    return jsonify({'message': f'Photo {photo_id} deleted successfully'}), 200

@app.route('/photos/<int:id>', methods=['PUT'])
def update_photo(id):
    photo = Photo.query.get_or_404(id)
    data = request.get_json()
    photo.title = data.get('title', photo.title)
    photo.url = data.get('url', photo.url)
    db.session.commit()
    return jsonify(photo.to_dict())

if __name__ == '__main__':
    app.run(debug=True)
