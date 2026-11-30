from flask import Flask, render_template_string, request, jsonify
import base64
import os
from datetime import datetime

app = Flask(__name__)

# Path folder untuk menyimpan foto
PHOTO_DIR = 'photos'
if not os.path.exists(PHOTO_DIR):
    os.makedirs(PHOTO_DIR)

@app.route('/')
def index():
    return open('index.html').read()

@app.route('/admin')
def admin():
    return open('admin.html').read()

@app.route('/capture', methods=['POST'])
def capture():
    data = request.get_json()
    image_data = data.get('image')
    
    if not image_data:
        return jsonify({'status': 'error'}), 400
        
    try:
        # Hapus prefix data:image/png;base64,
        header, encoded = image_data.split(',', 1)
        decoded_image_data = base64.b64decode(encoded)
        
        # Nama file dengan timestamp
        filename = f"{datetime.now().strftime('%Y%m%d_%H%M%S')}.jpg"
        filepath = os.path.join(PHOTO_DIR, filename)
        
        with open(filepath, 'wb') as f:
            f.write(decoded_image_data)
            
        return jsonify({'status': 'ok', 'filename': filename})
        
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)}), 500

@app.route('/photos')
def get_photos():
    photos = []
    if os.path.exists(PHOTO_DIR):
        for filename in sorted(os.listdir(PHOTO_DIR), reverse=True):
            if filename.endswith('.jpg'):
                photos.append({
                    'url': f'/static/{filename}',
                    'time': filename.replace('.jpg', '').replace('_', ' ')
                })
    return jsonify(photos)

@app.route('/static/<path:filename>')
def static_files(filename):
    return send_from_directory(PHOTO_DIR, filename)

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=8000)
