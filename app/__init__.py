from flask import Flask
from .models import db
from .extensions import ma
from.blueprints.users import users_bp
from.blueprints.ingredients import ingredients_bp
from.blueprints.recipes import recipes_bp
from.blueprints.saved_recipes import saved_recipes_bp

def create_app(config_name): 
    app = Flask(__name__)
    app.config.from_object(f'config.{config_name}')

    db.init_app(app)
    ma.init_app(app)

    app.register_blueprint(users_bp, url_prefix='/users')
    app.register_blueprint(recipes_bp, url_prefix='/recipes')
    app.register_blueprint(ingredients_bp, url_prefix='/ingredients')
    app.register_blueprint(saved_recipes_bp, url_prefix='/users')


    return app