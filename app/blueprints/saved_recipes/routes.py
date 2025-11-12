from flask import  request, jsonify
from app.models import db, SavedRecipe, Recipe, User
from app.util.auth import token_required
from ..recipes.schemas import recipes_schema, recipe_schema
from . import saved_recipes_bp

#create saved recipe
@saved_recipes_bp.route('/<int:recipe_id>', methods=['POST'])
@token_required
def save_recipe(recipe_id):
    token_id = request.user_id
    user = db.session.get(User, token_id)

    if not user: 
        return jsonify({'error': 'No current user logged in'}), 404

    existing = db.session.query(SavedRecipe).filter_by(user_id=token_id, recipe_id=recipe_id).first()
    if existing:
        return jsonify({'message': 'Recipe already saved'}), 400

    saved = SavedRecipe(user_id=token_id, recipe_id=recipe_id)
    db.session.add(saved)
    db.session.commit()
    return jsonify ('Recipe saved successfully'), 201

#read all saved recipes for the logged in user
@saved_recipes_bp.route('', methods=['GET'])
@token_required
def get_current_user_saved_recipes():
    token_id = request.user_id
    user = db.session.get(User, token_id)

    if not user: 
        return jsonify({'error': 'No current user logged in'}), 404
      # set by your token_required decorator
    recipes = (
        db.session.query(Recipe)
        .join(SavedRecipe, Recipe.id == SavedRecipe.recipe_id)
        .filter(SavedRecipe.user_id == token_id)
        .all()
    )

    if not recipes:
        return jsonify([]), 200

    return recipes_schema.jsonify(recipes), 200

#read saved recipes for anyuser
@saved_recipes_bp.route('/user/<int:user_id>', methods=['GET'])
@token_required
def get_user_saved_recipes(user_id):
    recipes = (
        db.session.query(Recipe)
        .join(SavedRecipe, Recipe.id == SavedRecipe.recipe_id)
        .filter(SavedRecipe.user_id == user_id)
        .all()
    )
    if not recipes:
        return jsonify([]), 200
    return recipes_schema.jsonify(recipes), 200

#read saved recipe by id
@saved_recipes_bp.route('/<int:recipe_id>', methods=['GET'])
@token_required
def get_saved_recipe(recipe_id):
    token_id = request.user_id
    user = db.session.get(User, token_id)

    if not user:
        return jsonify({'error': 'No current user logged in'}), 404

    saved = db.session.query(SavedRecipe).filter_by(user_id=token_id, recipe_id=recipe_id).first()
    if not saved:
        return jsonify({'error': 'Saved recipe not found'}), 404

    recipe = db.session.get(Recipe, recipe_id)
    if not recipe:
        return jsonify({'error': 'Recipe not found'}), 404

    return recipe_schema.jsonify(recipe), 200

#update a saved recipe's notes
@saved_recipes_bp.route('/<int:recipe_id>', methods=['PUT'])
@token_required     
def update_saved_recipe(recipe_id):
    token_id = request.user_id
    user = db.session.get (User, token_id)
    if not user: 
        return jsonify({'error': 'No current user logged in'}), 404

    saved = db.session.query(SavedRecipe).filter_by(user_id=token_id, recipe_id=recipe_id).first()
    if not saved: 
        return jsonify({'error': 'Saved recipe not found'}), 404

    data = request.json
    notes = data.get('notes')
    if notes is not None:
        saved.notes = notes
        db.session.commit()
        return jsonify({'message': 'Saved recipe updated successfully'}), 200

#delete a saved recipe
@saved_recipes_bp.route('/<int:recipe_id>', methods=['DELETE'])
@token_required
def delete_saved_recipe(recipe_id):
    token_id = request.user_id
    saved = db.session.get(SavedRecipe, {'user_id': token_id, 'recipe_id': recipe_id})

    if not saved:
        return jsonify({'error': 'Saved recipe not found'}), 404

    db.session.delete(saved)
    db.session.commit()

    return jsonify({'message': 'Recipe removed from saved list'}), 200
