from .auth import auth_bp
from .drive import drive_bp
from .admin import admin_bp
from .students import students_bp
from .organizations import organizations_bp
from .others import others_bp
from .applications import application_bp

def registering_routes(app):
    app.register_blueprint(auth_bp)
    app.register_blueprint(students_bp)
    app.register_blueprint(organizations_bp)
    app.register_blueprint(drive_bp)
    app.register_blueprint(others_bp)
    app.register_blueprint(admin_bp)
    app.register_blueprint(application_bp)
