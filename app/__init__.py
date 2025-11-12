from flask import Flask
from .models import db
from .extensions import ma
from .blueprints.users import users_bp

from .blueprints.recipes import recipes_bp
from .blueprints.saved_recipes import saved_recipes_bp
from flask_cors import CORS

def create_app(config_name): 
    app = Flask(__name__)
   
    app.config.from_object(f'config.{config_name}')

#AI fix for a cors issue, complete opens cors would need to be updated before deployment
 

    db.init_app(app)
    ma.init_app(app)

    app.register_blueprint(users_bp, url_prefix='/users')
    app.register_blueprint(recipes_bp, url_prefix='/recipes')
    app.register_blueprint(saved_recipes_bp, url_prefix='/saved-recipes')


    return app