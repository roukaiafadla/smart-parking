from datetime import datetime

from flask import Blueprint, render_template
from flask_login import login_required
from app import db

dashboard_bp = Blueprint('dashboard', __name__)


@dashboard_bp.route('/')
@dashboard_bp.route('/dashboard')
@login_required
def index():
    start_of_day = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)
    today = {'timestamp': {'$gte': start_of_day}}

    stats = {
        'entries_today':  db.access_logs.count_documents({**today, 'type': 'entree', 'statut': 'autorisé'}),
        'refused_today':  db.access_logs.count_documents({**today, 'statut': 'refusé'}),
        'total_users':    db.users.count_documents({}),
        'active_users':   db.users.count_documents({'etat': 'actif'}),
        'total_vehicles': db.vehicules.count_documents({}),
        'total_tags':     db.tags.count_documents({}),
        'active_tags':    db.tags.count_documents({'etat': 'actif'}),
        'inactive_tags':  db.tags.count_documents({'etat': {'$in': ['perdu', 'désactivé']}}),
    }

    return render_template(
        'dashboard.html',
        stats=stats,
        recent_logs=list(db.access_logs.find().sort('timestamp', -1).limit(8)),
        active_alerts=db.alertes.count_documents({'statut': 'active'}),
    )
