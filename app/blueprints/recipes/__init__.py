from flask import Blueprint

recipes_bp = Blueprint("recipes_bp", __name__)

from . import routes