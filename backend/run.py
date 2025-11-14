"""
Application Entry Point
"""
from app import create_app, db
from app.models import User

app = create_app()

@app.shell_context_processor
def make_shell_context():
    """Shell context for flask shell"""
    return {
        'db': db,
        'User': User
    }

if __name__ == '__main__':
    with app.app_context():
        # Create tables if they don't exist
        db.create_all()

    app.run(host='0.0.0.0', port=5000, debug=True)
