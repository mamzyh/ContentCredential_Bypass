from flask import Flask, render_template, request, send_file, flash
import subprocess
import os
from werkzeug.utils import secure_filename

app = Flask(__name__)
app.secret_key = 'your_secret_key_here'

# Configuration
UPLOAD_FOLDER = 'uploads'
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'webp'}

app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

def allowed_file(filename):
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

@app.route('/', methods=['GET', 'POST'])
def upload_file():
    if request.method == 'POST':
        # Check if file was uploaded
        if 'file' not in request.files:
            flash('No file selected')
            return render_template('upload.html')
            
        file = request.files['file']
        
        # Validate file
        if file.filename == '':
            flash('No file selected')
            return render_template('upload.html')
            
        if not allowed_file(file.filename):
            flash('Invalid file type (only JPG/PNG/WEBP allowed)')
            return render_template('upload.html')

        # Secure filename and save
        filename = secure_filename(file.filename)
        input_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        output_path = os.path.join(app.config['UPLOAD_FOLDER'], 'cleaned_' + filename)
        
        try:
            file.save(input_path)
            
            # Strip metadata using ExifTool
            result = subprocess.run(
                ['exiftool', '-all=', '-overwrite_original', input_path],
                capture_output=True,
                text=True
            )
            
            if result.returncode != 0:
                raise Exception(f"ExifTool failed: {result.stderr}")
                
            return send_file(input_path, as_attachment=True, download_name='cleaned_' + filename)
            
        except Exception as e:
            flash(f'Error: {str(e)}')
            # Clean up failed files
            if os.path.exists(input_path):
                os.remove(input_path)
            return render_template('upload.html')
    
    return render_template('upload.html')

if __name__ == '__main__':
    app.run(debug=True)

