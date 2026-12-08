import importlib
from flask import Flask
from flask_cors import CORS
from app.config import Config

# Each team member's module. A module that has not been added yet is skipped,
# so one member's missing or unfinished code cannot stop the others.
MODULES = [
    ("app.health.routes", "health_bp"),
    ("app.auth.routes", "auth_bp"),
    ("app.admin.routes", "admin_bp"),
    ("app.exams.routes", "exams_bp"),
    ("app.student.routes", "student_bp"),
    ("app.results.routes", "results_bp"),
]


def create_app(port=5001):
    app = Flask(__name__)
    app.config.from_object(Config)
    app.config["SERVER_PORT"] = port
    app.config["SERVER_LABEL"] = "server-" + str(port)
    CORS(app)

    for module_name, blueprint_name in MODULES:
        try:
            module = importlib.import_module(module_name)
            app.register_blueprint(getattr(module, blueprint_name))
        except ImportError as error:
            print("Skipping %s: %s" % (module_name, error), flush=True)

    from app.pages import pages_bp
    app.register_blueprint(pages_bp)

    @app.context_processor
    def inject_server_label():
        return {"server_label": app.config["SERVER_LABEL"]}

    return app
