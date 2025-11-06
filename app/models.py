from datetime import datetime
from app import db, login_manager, bcrypt
from flask_login import UserMixin

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

class User(db.Model, UserMixin):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(150), nullable=False)
    email = db.Column(db.String(150), unique=True, nullable=False)
    password_hash = db.Column(db.String(128), nullable=False)
    role = db.Column(db.String(10), nullable=False, default='public') # 'public' or 'police'
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    firs = db.relationship('FIR', backref='author', lazy=True)

    def __init__(self, **kwargs):
        super(User, self).__init__(**kwargs)
        # Role-based logic
        if self.email and self.email.endswith(('@ips.gov', '@police.gov.in')): # Example domains
            self.role = 'police'
        else:
            self.role = 'public'

    def set_password(self, password):
        self.password_hash = bcrypt.generate_password_hash(password).decode('utf-8')

    def check_password(self, password):
        return bcrypt.check_password_hash(self.password_hash, password)

class FIR(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    fir_id_str = db.Column(db.String(50), unique=True, nullable=False) # e.g., "FIR-2025-001"
    complainant_name = db.Column(db.String(100), nullable=False)
    incident_details = db.Column(db.Text, nullable=False)
    incident_date = db.Column(db.DateTime, nullable=False)
    status = db.Column(db.String(20), default='Draft') # Draft, Filed, Investigating
    generated_summary = db.Column(db.Text, nullable=True)
    suggested_sections = db.Column(db.String(500), nullable=True) # Storing as comma-sep string
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    evidence = db.relationship('Evidence', backref='fir', lazy=True)

class Evidence(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    file_name = db.Column(db.String(200), nullable=False)
    file_path = db.Column(db.String(300), nullable=False) # Path to uploaded file
    file_type = db.Column(db.String(50), nullable=False)
    uploaded_at = db.Column(db.DateTime, default=datetime.utcnow)
    fir_id = db.Column(db.Integer, db.ForeignKey('fir.id'), nullable=False)

class LegalSection(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False, unique=True) # e.g., "IPC Section 302"
    title = db.Column(db.String(200), nullable=False)
    summary = db.Column(db.Text, nullable=False)
    penalties = db.Column(db.Text, nullable=True)
    category = db.Column(db.String(50), nullable=False) # IPC, CrPC, IT Act
    example_scenario = db.Column(db.Text, nullable=True)