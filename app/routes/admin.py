from flask import Blueprint, render_template, abort
from flask_login import login_required, current_user
from ..models import User
from functools import wraps

admin_bp = Blueprint('admin', __name__)

@admin_bp.route('/dashboard')
@login_required
def dashboard():
    if current_user.role != 'admin':
        abort(403)
    users = User.query.all()
    return render_template('admin/dashboard.html', users=users)

def admin_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated or current_user.role != 'admin':
            abort(403)
        return f(*args, **kwargs)
    return decorated_function