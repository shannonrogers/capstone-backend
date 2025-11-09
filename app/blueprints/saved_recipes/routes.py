from flask import Blueprint, request, jsonify
from app.models import db, SavedRecipe, Recipe, User
from datetime import date
from app.util.auth import token_required
from . import saved_recipes_bp

#add saved recipe
@saved_recipes_bp.route('', methods=['POST'])
@token_required
def save_recipe():
    token_id = request.user_id  # from your token_required decorator
    data = request.get_json()

    recipe_id = data.get('recipe_id')
    if not recipe_id:
        return jsonify({'error': 'recipe_id is required'}), 400

    recipe = db.session.get(Recipe, recipe_id)
    if not recipe:
        return jsonify({'error': 'Recipe not found'}), 404
    
    existing = db.session.get(SavedRecipe, {'user_id': token_id, 'recipe_id': recipe_id})
    if existing:
        return jsonify({'message': 'Recipe already saved'}), 400

    saved = SavedRecipe(
        user_id=token_id,
        recipe_id=recipe_id,
        favorite=data.get('favorite', False),
        created_at=date.today()
    )
    db.session.add(saved)
    db.session.commit()

    return jsonify({
        'user_id': saved.user_id,
        'recipe_id': saved.recipe_id,
        'favorite': saved.favorite,
        'created_at': saved.created_at.isoformat()
    }), 201

#get all saved recipes for a user
@saved_recipes_bp.route('/saved', methods=['GET'])
@token_required
def get_saved_recipes():
    token_id = request.user_id
    saved_recipes = db.session.query(SavedRecipe).filter_by(user_id=token_id).all()

    return jsonify([
        {
            'recipe_id': s.recipe_id,
            'favorite': s.favorite,
            'created_at': s.created_at.isoformat()
        } for s in saved_recipes
    ]), 200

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
