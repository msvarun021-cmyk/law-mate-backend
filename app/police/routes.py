from flask import Blueprint, request, jsonify, abort
from flask_login import login_required, current_user
from app.services.news_service import get_legal_news
from app.services.ai_service import analyze_complaint_mock, analyze_complaint_hf
from app.services.pdf_service import generate_fir_pdf
from app.models import FIR, LegalSection
from app import db
import datetime

police_bp = Blueprint('police', __name__)

# Role-check decorator
def police_required(fn):
    @login_required
    def wrapper(*args, **kwargs):
        if current_user.role != 'police':
            abort(403, description="Access forbidden: Police role required.")
        return fn(*args, **kwargs)
    wrapper.__name__ = fn.__name__
    return wrapper

@police_bp.route('/dashboard', methods=['GET'])
@police_required
def dashboard():
    # Fetch news
    news_articles = get_legal_news()
    
    # Fetch recent FIRs
    recent_firs = FIR.query.filter_by(user_id=current_user.id).order_by(FIR.created_at.desc()).limit(5).all()
    
    firs_data = [{
        'id': fir.id,
        'fir_id_str': fir.fir_id_str,
        'date': fir.created_at.strftime('%Y-%m-%d'),
        'sections': fir.suggested_sections
    } for fir in recent_firs]
    
    return jsonify({
        'news': news_articles,
        'recent_firs': firs_data
    }), 200

@police_bp.route('/draft-fir', methods=['POST'])
@police_required
def draft_fir():
    data = request.get_json()
    complaint_text = data.get('text')
    
    if not complaint_text:
        return jsonify({'message': 'Complaint text is required.'}), 400
        
    # Set to True to use mock data, False to call live HuggingFace API
    USE_MOCK = True 
    
    if USE_MOCK:
        ai_response = analyze_complaint_mock(complaint_text)
    else:
        ai_response = analyze_complaint_hf(complaint_text)
        
    return jsonify(ai_response), 200

@police_bp.route('/firs', methods=['GET'])
@police_required
def get_firs():
    firs = FIR.query.filter_by(user_id=current_user.id).order_by(FIR.created_at.desc()).all()
    firs_data = [{
        'id': fir.id,
        'fir_id_str': fir.fir_id_str,
        'complainant': fir.complainant_name,
        'date': fir.created_at.strftime('%Y-%m-%d'),
        'status': fir.status,
        'sections': fir.suggested_sections
    } for fir in firs]
    return jsonify(firs_data), 200

@police_bp.route('/fir/<int:fir_id>/export-pdf', methods=['GET'])
@police_required
def export_fir(fir_id):
    fir = FIR.query.get_or_404(fir_id)
    if fir.user_id != current_user.id:
        abort(403)
        
    pdf_buffer = generate_fir_pdf(fir)
    
    return pdf_buffer.getvalue(), 200, {
        'Content-Type': 'application/pdf',
        'Content-Disposition': f'attachment; filename={fir.fir_id_str}.pdf'
    }

@police_bp.route('/search', methods=['GET'])
@police_required
def search_sections():
    query = request.args.get('q', '')
    sections = LegalSection.query.filter(
        db.or_(
            LegalSection.name.ilike(f'%{query}%'),
            LegalSection.title.ilike(f'%{query}%'),
            LegalSection.summary.ilike(f'%{query}%')
        )
    ).all()
    
    sections_data = [{
        'id': s.id,
        'name': s.name,
        'title': s.title,
        'summary': s.summary,
        'penalties': s.penalties,
        'category': s.category,
        'example_scenario': s.example_scenario
    } for s in sections]
    
    return jsonify(sections_data), 200