from flask import Flask
from flask_login import LoginManager
from flask_sqlalchemy import SQLAlchemy

from mystic_bazaar.config import Config

db = SQLAlchemy()
login_manager = LoginManager()
login_manager.login_view = 'main.login'


def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)

    db.init_app(app)
    login_manager.init_app(app)

    from mystic_bazaar.routes import bp as main_bp
    from mystic_bazaar.api import api_bp

    app.register_blueprint(main_bp)
    app.register_blueprint(api_bp, url_prefix='/api')

    with app.app_context():
        from mystic_bazaar import models
        db.create_all()
        from mystic_bazaar import models, seed
        seed.seed()

        if not models.Category.query.first():
            default_categories = [
                'Зелья', 'Свитки', 'Артефакты', 'Книги заклинаний',
                'Ингредиенты', 'Магические существа', 'Амулеты', 'Посохи'
            ]
            for name in default_categories:
                db.session.add(models.Category(name=name))
            db.session.commit()

    return app


@login_manager.user_loader
def load_user(user_id):
    from mystic_bazaar.models import User
    return User.query.get(int(user_id))
