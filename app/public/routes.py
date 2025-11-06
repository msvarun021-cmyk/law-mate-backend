from flask import Blueprint, request, jsonify
from flask_login import login_required
from app.models import LegalSection
from app import db

public_bp = Blueprint('public', __name__)

@public_bp.route('/search', methods=['GET'])
@login_required
def search_sections():
    # This endpoint is shared, but we put it in 'public' for clarity
    # It's the same logic as the police search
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