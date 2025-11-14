"""Documents Routes"""
from flask import Blueprint, request, jsonify
from werkzeug.utils import secure_filename
from ..utils.decorators import jwt_required_with_user
from ..utils.helpers import allowed_file, generate_filename
from ..models import db, Document
import os

bp = Blueprint('documents', __name__)

@bp.route('', methods=['GET'])
@jwt_required_with_user
def get_documents(current_user):
    docs = Document.query.filter_by(user_id=current_user.id).all()
    return jsonify({'documents': [d.to_dict() for d in docs]}), 200

@bp.route('/upload', methods=['POST'])
@jwt_required_with_user
def upload_document(current_user):
    if 'file' not in request.files:
        return jsonify({'error': 'No file provided'}), 400

    file = request.files['file']
    if file.filename == '':
        return jsonify({'error': 'No file selected'}), 400

    if not allowed_file(file.filename):
        return jsonify({'error': 'File type not allowed'}), 400

    filename = generate_filename(file.filename)
    from flask import current_app
    upload_folder = current_app.config['UPLOAD_FOLDER']
    os.makedirs(os.path.join(upload_folder, 'documents'), exist_ok=True)
    file_path = os.path.join('documents', filename)
    full_path = os.path.join(upload_folder, file_path)
    file.save(full_path)

    doc = Document(
        user_id=current_user.id,
        name=request.form.get('name', file.filename),
        file_path=file_path,
        file_name=filename,
        file_type=filename.rsplit('.', 1)[1].lower(),
        file_size=os.path.getsize(full_path),
        category=request.form.get('category')
    )

    db.session.add(doc)
    db.session.commit()

    return jsonify({'message': 'File uploaded', 'document': doc.to_dict()}), 201
