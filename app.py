from flask import Flask, render_template, request, jsonify, redirect, url_for, flash
import os
import json
import tempfile
import shutil
from werkzeug.utils import secure_filename
from pathlib import Path
import sys

# Add the utils directory to the Python path
sys.path.append(os.path.join(os.path.dirname(__file__), 'utils'))

from utils.code_parser import CodeDocumentationParser
from config import get_config

app = Flask(__name__)
config_class = get_config()
app.config.from_object(config_class)

# Initialize configuration
config_class.init_app(app)

# Global parser instance
parser = CodeDocumentationParser()

ALLOWED_EXTENSIONS = {'py', 'txt'}

def allowed_file(filename):
    """Check if file extension is allowed."""
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

@app.route('/')
def index():
    """Main dashboard page."""
    return render_template('index.html')

@app.route('/upload')
def upload():
    """File upload page."""
    return render_template('upload.html')

@app.route('/analyze', methods=['POST'])
def analyze_code():
    """Analyze uploaded code files or directories."""
    try:
        if 'files' not in request.files and 'directory_path' not in request.form:
            flash('No files or directory path provided', 'error')
            return redirect(url_for('upload'))
        
        # Handle directory path input
        if request.form.get('directory_path'):
            directory_path = request.form['directory_path'].strip()
            if directory_path and os.path.exists(directory_path):
                result = parser.analyze_project(directory_path)
                if result.get('error'):
                    flash(f'Error analyzing directory: {result["error"]}', 'error')
                    return redirect(url_for('upload'))
                
                return render_template('results.html', 
                                     analysis_data=result, 
                                     source_type='directory',
                                     source_path=directory_path)
            else:
                flash('Invalid directory path provided', 'error')
                return redirect(url_for('upload'))
        
        # Handle file uploads
        files = request.files.getlist('files')
        if not files or all(f.filename == '' for f in files):
            flash('No files selected', 'error')
            return redirect(url_for('upload'))
        
        # Create temporary directory for uploaded files
        temp_dir = tempfile.mkdtemp()
        uploaded_files = []
        
        try:
            for file in files:
                if file.filename != '' and allowed_file(file.filename):
                    filename = secure_filename(file.filename)
                    file_path = os.path.join(temp_dir, filename)
                    file.save(file_path)
                    uploaded_files.append(file_path)
            
            if not uploaded_files:
                flash('No valid Python files uploaded', 'error')
                return redirect(url_for('upload'))
            
            # Analyze the uploaded files
            if len(uploaded_files) == 1:
                # Single file analysis
                result = parser.parse_python_file(uploaded_files[0])
                if result.get('error'):
                    flash(f'Error analyzing file: {result["error"]}', 'error')
                    return redirect(url_for('upload'))
                
                # Convert single file result to project-like structure
                analysis_data = {
                    'files': [result],
                    'visualization_data': parser.generate_visualization_data([result]),
                    'statistics': {
                        'total_files': 1,
                        'total_functions': len(result['functions']),
                        'total_classes': len(result['classes']),
                        'average_coverage': result['coverage'],
                        'project_path': 'Uploaded Files'
                    }
                }
            else:
                # Multiple files analysis
                analysis_data = parser.analyze_project(temp_dir)
                if analysis_data.get('error'):
                    flash(f'Error analyzing files: {analysis_data["error"]}', 'error')
                    return redirect(url_for('upload'))
            
            return render_template('results.html', 
                                 analysis_data=analysis_data,
                                 source_type='upload',
                                 source_path='Uploaded Files')
        
        finally:
            # Clean up temporary directory
            shutil.rmtree(temp_dir, ignore_errors=True)
    
    except Exception as e:
        flash(f'An error occurred: {str(e)}', 'error')
        return redirect(url_for('upload'))

@app.route('/api/visualization_data/<path:source>')
def get_visualization_data(source):
    """API endpoint to get visualization data for D3.js."""
    try:
        if source == 'sample':
            # Use sample code for demonstration
            sample_dir = os.path.join(app.root_path, 'sample_code')
            if os.path.exists(sample_dir):
                result = parser.analyze_project(sample_dir)
                return jsonify(result.get('visualization_data', {}))
        
        return jsonify({'error': 'Data not found'}), 404
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/file_details/<file_id>')
def get_file_details(file_id):
    """Get detailed information about a specific file."""
    try:
        # This would typically query stored analysis results
        # For now, return sample data
        return jsonify({
            'file_id': file_id,
            'name': 'example.py',
            'functions': 5,
            'classes': 2,
            'coverage': 75.5,
            'details': 'Detailed analysis would go here...'
        })
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/sample')
def analyze_sample():
    """Analyze sample code for demonstration."""
    sample_dir = os.path.join(app.root_path, 'sample_code')
    
    if not os.path.exists(sample_dir):
        flash('Sample code directory not found', 'error')
        return redirect(url_for('index'))
    
    try:
        result = parser.analyze_project(sample_dir)
        if result.get('error'):
            flash(f'Error analyzing sample code: {result["error"]}', 'error')
            return redirect(url_for('index'))
        
        return render_template('results.html', 
                             analysis_data=result,
                             source_type='sample',
                             source_path=sample_dir)
    
    except Exception as e:
        flash(f'An error occurred: {str(e)}', 'error')
        return redirect(url_for('index'))

@app.route('/export/<format_type>')
def export_analysis(format_type):
    """Export analysis results in various formats."""
    if format_type not in ['json', 'csv', 'html']:
        return jsonify({'error': 'Invalid export format'}), 400
    
    # Implementation would depend on stored analysis results
    return jsonify({'message': f'Export to {format_type} format - Implementation pending'})

@app.errorhandler(404)
def not_found_error(error):
    return render_template('base.html'), 404

@app.errorhandler(500)
def internal_error(error):
    return render_template('base.html'), 500

if __name__ == '__main__':
    # Create sample code if it doesn't exist
    sample_dir = os.path.join(app.root_path, 'sample_code')
    if not os.path.exists(sample_dir):
        os.makedirs(sample_dir, exist_ok=True)
    
    app.run(debug=True, host='0.0.0.0', port=5000)
