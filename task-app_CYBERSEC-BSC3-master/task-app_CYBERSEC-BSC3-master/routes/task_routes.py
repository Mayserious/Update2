from flask import Blueprint, render_template, request, redirect, url_for, session, flash, abort
from models import db, Task, User

task_bp = Blueprint('task_bp', __name__)


@task_bp.route('/dashboard')
def dashboard():
    if 'user_id' not in session:
        return redirect(url_for('auth_bp.login'))

    search_query = request.args.get('search', '').strip()

    # Base query restricted strictly to the logged-in user
    query = Task.query.filter_by(user_id=session['user_id'])

    # Safely apply the search filter using SQLAlchemy's built-in parameterization
    if search_query:
        tasks = query.filter(Task.title.like(f'%{search_query}%')).all()
    else:
        tasks = query.all()

    return render_template('dashboard.html', tasks=tasks, search_query=search_query)


@task_bp.route('/task/create', methods=['GET', 'POST'])
def create_task():
    if 'user_id' not in session:
        return redirect(url_for('auth_bp.login'))

    if request.method == 'POST':
        # Basic input validation to ensure fields aren't empty or whitespace
        title = request.form.get('title', '').strip()
        description = request.form.get('description', '').strip()

        if not title:
            flash('Title is required.')
            return render_template('create_task.html')

        new_task = Task(
            title=title,
            description=description,
            user_id=session['user_id']
        )

        db.session.add(new_task)
        db.session.commit()

        flash('Task created successfully!')
        return redirect(url_for('task_bp.dashboard'))

    return render_template('create_task.html')


@task_bp.route('/task/update/<int:task_id>', methods=['GET', 'POST'])
def update_task(task_id):
    if 'user_id' not in session:
        return redirect(url_for('auth_bp.login'))

    # FIX: Enforce object-level authorization by filtering by both task_id AND user_id
    task = Task.query.filter_by(id=task_id, user_id=session['user_id']).first_or_404()

    if request.method == 'POST':
        title = request.form.get('title', '').strip()
        description = request.form.get('description', '').strip()

        if not title:
            flash('Title is required.')
            return render_template('update_task.html', task=task)

        task.title = title
        task.description = description
        task.completed = 'completed' in request.form

        db.session.commit()

        flash('Task updated successfully!')
        return redirect(url_for('task_bp.dashboard'))

    return render_template('update_task.html', task=task)