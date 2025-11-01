from flask import Blueprint

saved_recipes_bp = Blueprint("saved_recipes_bp", __name__)

from . import routes