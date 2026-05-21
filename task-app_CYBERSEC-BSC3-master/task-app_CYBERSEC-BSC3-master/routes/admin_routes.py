from flask import Blueprint, render_template, request, redirect, url_for, session, flash, abort
from flask_wtf.csrf import CSRFProtect
from functools import wraps
from sqlalchemy import text

from models import db, User, Task

admin_bp = Blueprint('admin_bp', __name__)

csrf = CSRFProtect()


# -----------------------------
# Authentication & Authorization
# -----------------------------

def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            flash('Please log in first.', 'danger')
            return redirect(url_for('auth.login'))
        return f(*args, **kwargs)
    return decorated_function


def admin_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):

        user_id = session.get('user_id')

        if not user_id:
            flash('Authentication required.', 'danger')
            return redirect(url_for('auth.login'))

        user = User.query.get(user_id)

        if not user or user.role != 'admin':
            abort(403)

        return f(*args, **kwargs)

    return decorated_function


# -----------------------------
# Admin Dashboard
# -----------------------------

@admin_bp.route('/admin/dashboard')
@login_required
@admin_required
def admin_dashboard():

    users = User.query.all()
    tasks = Task.query.all()

    return render_template(
        'admin_dashboard.html',
        users=users,
        tasks=tasks
    )


# -----------------------------
# Delete User
# -----------------------------

@admin_bp.route('/admin/delete_user/<int:user_id>', methods=['POST'])
@login_required
@admin_required
def delete_user(user_id):

    user = User.query.get_or_404(user_id)

    # Prevent deleting current user
    if user.id == session.get('user_id'):
        flash('Cannot delete yourself!', 'warning')
        return redirect(url_for('admin_bp.admin_dashboard'))

    try:
        # Delete related tasks safely
        Task.query.filter_by(user_id=user.id).delete()

        db.session.delete(user)
        db.session.commit()

        flash('User deleted successfully!', 'success')

    except Exception:
        db.session.rollback()
        flash('An error occurred while deleting the user.', 'danger')

    return redirect(url_for('admin_bp.admin_dashboard'))


# -----------------------------
# Assign Task
# -----------------------------

@admin_bp.route('/admin/assign_task', methods=['POST'])
@login_required
@admin_required
def assign_task():

    try:
        task_id = int(request.form.get('task_id'))
        user_id = int(request.form.get('user_id'))

    except (TypeError, ValueError):
        flash('Invalid input.', 'danger')
        return redirect(url_for('admin_bp.admin_dashboard'))

    task = Task.query.get_or_404(task_id)
    user = User.query.get_or_404(user_id)

    task.user_id = user.id

    try:
        db.session.commit()
        flash('Task assigned successfully!', 'success')

    except Exception:
        db.session.rollback()
        flash('Failed to assign task.', 'danger')

    return redirect(url_for('admin_bp.admin_dashboard'))


# -----------------------------
# Secure Query Endpoint
# -----------------------------

@admin_bp.route('/admin/execute_query', methods=['POST'])
@login_required
@admin_required
def execute_query():

    
    allowed_queries = {
        "active_users": text("SELECT id, username FROM user WHERE active = true"),
        "all_tasks": text("SELECT id, title, status FROM task")
    }

    query_name = request.form.get('query_name')

    if query_name not in allowed_queries:
        flash('Unauthorized query.', 'danger')
        return redirect(url_for('admin_bp.admin_dashboard'))

    try:
        result = db.session.execute(allowed_queries[query_name])

        rows = [dict(row._mapping) for row in result]

        return render_template(
            'admin_dashboard.html',
            query_result=rows
        )

    except Exception:
        flash('Error executing query.', 'danger')
        return redirect(url_for('admin_bp.admin_dashboard'))