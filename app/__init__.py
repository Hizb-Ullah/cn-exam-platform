from flask import Flask, jsonify
from flask_cors import CORS
from app.config import Config


def create_app(port=5001):
    app = Flask(__name__)
    app.config.from_object(Config)
    app.config["SERVER_PORT"] = port
    app.config["SERVER_LABEL"] = "server-" + str(port)
    CORS(app)

    from app.health.routes import health_bp
    from app.auth.routes import auth_bp
    from app.exams.routes import exams_bp
    from app.student.routes import student_bp
    from app.results.routes import results_bp
    app.register_blueprint(health_bp)
    app.register_blueprint(auth_bp)
    app.register_blueprint(exams_bp)
    app.register_blueprint(student_bp)
    app.register_blueprint(results_bp)

    @app.route("/")
    def index():
        return jsonify({"message": "Exam platform running",
                        "server": app.config["SERVER_LABEL"]})

    return app
