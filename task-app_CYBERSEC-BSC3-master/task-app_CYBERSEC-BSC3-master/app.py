from flask import Flask, redirect, url_for, session
import os

from models import db, User, Task
from routes.auth_routes import auth_bp
from routes.task_routes import task_bp
from routes.admin_routes import admin_bp

# Optional module import
try:
    import optional_module  # pyright: ignore[reportMissingImports]
except ImportError:
    optional_module = None

# Create Flask application
app = Flask(__name__)

# Secret key from environment variable
app.secret_key = os.environ.get("SECRET_KEY", "fallback_dev_key")

# Disable debug mode in production
app.config['DEBUG'] = False

# Configure SQLite database
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///task_management.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# Initialize database
db.init_app(app)

# Register blueprints
app.register_blueprint(auth_bp)
app.register_blueprint(task_bp)
app.register_blueprint(admin_bp)


@app.route('/')
def index():
    if 'user_id' in session:
        return redirect(url_for('task_bp.dashboard'))
    return redirect(url_for('auth_bp.login'))


# Create database tables and default admin user
with app.app_context():
    db.create_all()

    admin = User.query.filter_by(username='admin').first()

    if not admin:
        admin = User(
            username='admin'
        )

        # Example only — hash passwords properly
        admin.set_password(os.getenv("ADMIN_PASSWORD", "change_me"))

        db.session.add(admin)
        db.session.commit()


if __name__ == '__main__':
    app.run(debug=False)