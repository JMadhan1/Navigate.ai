import os
import logging
from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy.orm import DeclarativeBase
from werkzeug.middleware.proxy_fix import ProxyFix
from flask_cors import CORS
from dotenv import load_dotenv

# Configure logging
logging.basicConfig(level=logging.DEBUG)

# Load environment variables from .env file
load_dotenv()

# Set development defaults
if not os.getenv('FLASK_ENV'):
    os.environ['FLASK_ENV'] = 'development'

class Base(DeclarativeBase):
    pass

db = SQLAlchemy(model_class=Base)

# Create the app
app = Flask(__name__)

# Configure app with defaults
app.config.update(
    SECRET_KEY=os.getenv('SESSION_SECRET', 'dev_secret_key_do_not_use_in_production'),
    DEBUG=os.getenv('FLASK_ENV') == 'development',
    ENV=os.getenv('FLASK_ENV')
)

app.wsgi_app = ProxyFix(app.wsgi_app, x_proto=1, x_host=1)

# Enable CORS with appropriate configuration
CORS(app, origins=["*"] if os.environ.get("DEBUG", "false").lower() == "true" else [])

# Configure the database
basedir = os.path.abspath(os.path.dirname(__file__))
database_path = os.path.join(basedir, 'database', 'navigate.db')
os.makedirs(os.path.dirname(database_path), exist_ok=True)
app.config['SQLALCHEMY_DATABASE_URI'] = f'sqlite:///{database_path}'
app.config["SQLALCHEMY_ENGINE_OPTIONS"] = {
    "pool_recycle": 300,
    "pool_pre_ping": True,
}

# Initialize the app with the extension
db.init_app(app)

# Register blueprints
from routes.auth import auth_bp
from routes.skills import skills_bp
from routes.api import api_bp
from routes.internships import internships_bp  # Add this line

app.register_blueprint(auth_bp, url_prefix='/auth')
app.register_blueprint(skills_bp, url_prefix='/skills')
app.register_blueprint(api_bp, url_prefix='/api')
app.register_blueprint(internships_bp, url_prefix='/api')  # Add this line

with app.app_context():
    # Import models to ensure tables are created
    import models
    db.create_all()

# Main routes
from flask import render_template, session, redirect, url_for

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/onboarding')
def onboarding():
    return render_template('onboarding.html')

@app.route('/skills-input')
def skills_input():
    if 'user_id' not in session:
        return redirect(url_for('onboarding'))
    return render_template('skills-input.html')

@app.route('/dashboard')
def dashboard():
    if 'user_id' not in session:
        return redirect(url_for('onboarding'))
    return render_template('dashboard.html')

@app.route('/recommendations')
def recommendations():
    if 'user_id' not in session:
        return redirect(url_for('onboarding'))
    return render_template('recommendations.html')

@app.route('/debug')
def debug():
    return {
        'status': 'Flask is running correctly',
        'static_folder': app.static_folder,
        'template_folder': app.template_folder,
        'has_session': 'user_id' in session
    }

# Add serverless handler
app.debug = False

# Simplify the main run block
if __name__ == '__main__':
    app.run(host='0.0.0.0', port=int(os.getenv('PORT', 8000)))

# Add WSGI handler for Vercel
def handler(request):
    return app(request)

