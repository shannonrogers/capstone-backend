from flask import  request, jsonify, Response
from app.models import db, SavedRecipe, Recipe, User
from app.util.auth import token_required
from ..recipes.schemas import recipes_schema, recipe_schema
from .schemas import saved_recipe_schema, saved_recipes_schema
from . import saved_recipes_bp

#create saved recipe
@saved_recipes_bp.route('', methods=['POST'])
@token_required
def save_recipe():
    token_id = request.user_id
    user = db.session.get(User, token_id)

    if not user: 
        return jsonify({'error': 'No current user logged in'}), 404

    data = request.form if request.form else request.get_json()
    if not data:
        return jsonify({'error': 'No recipe data provided'}), 400

    name = data.get('name')
    instructions = data.get('instructions')
    notes = data.get('notes', '')
    servings = data.get('servings')
    cuisine = data.get('cuisine', '')
    ingredients = data.get('ingredients', '')
    source = data.get('source', 'local')

    if not name or not instructions or not ingredients:
        return jsonify({'error': 'Missing required recipe fields'}), 400

    # Handle image upload
    file = request.files.get('image')
    image_data = file.read() if file else None
    image_mimetype = file.mimetype if file else None

    # Check for duplicates by user and source
    existing = db.session.query(SavedRecipe).filter_by(user_id=token_id, name=name, source=source).first()
    if existing:
        return jsonify({'message': 'Recipe already saved'}), 400

    saved = SavedRecipe(
        user_id=token_id,
        name=name,
        instructions=instructions,
        notes=notes,
        servings=servings,
        cuisine=cuisine,
        ingredients=ingredients,
        image=image_data,
        image_mimetype=image_mimetype,
        source=source
    )

    db.session.add(saved)
    db.session.commit()

    return jsonify({
        'message': 'Recipe saved successfully',
        'saved_recipe': {
            'id': saved.id,
            'name': saved.name,
            'instructions': saved.instructions,
            'notes': saved.notes,
            'servings': saved.servings,
            'cuisine': saved.cuisine,
            'ingredients': saved.ingredients,
            'source': saved.source
        }
    }), 201

@saved_recipes_bp.route('/<int:savedrecipe_id>/image')
@token_required
def get_saved_recipe_image(savedrecipe_id):
    saved = db.session.get(SavedRecipe, savedrecipe_id)
    if not saved or not saved.image:
        return jsonify({"error": "Image not found"}), 404
    
    return Response(saved.image, mimetype=saved.image_mimetype or 'image/jpeg')

#read all saved recipes for the logged in user
@saved_recipes_bp.route('', methods=['GET'])
@token_required
def get_current_user_saved_recipes():
    token_id = request.user_id
    user = db.session.get(User, token_id)

    if not user: 
        return jsonify({'error': 'No current user logged in'}), 404

    recipes = db.session.query(SavedRecipe).filter_by(user_id=token_id).all()
    
    # Return serialized list (empty list is fine)
    return saved_recipes_schema.jsonify(recipes), 200

#read saved recipes for anyuser
@saved_recipes_bp.route('/user/<int:user_id>', methods=['GET'])
@token_required
def get_user_saved_recipes(user_id):
    user = db.session.get(User, user_id)
    if not user:
        return jsonify({'error': 'User not found'}), 404

    recipes = db.session.query(SavedRecipe).filter_by(user_id=user_id).all()
    return saved_recipes_schema.jsonify(recipes), 200

#read saved recipe by id
@saved_recipes_bp.route('/<int:savedrecipe_id>', methods=['GET'])
@token_required
def get_saved_recipe(savedrecipe_id):
    token_id = request.user_id
    user = db.session.get(User, token_id)

    if not user:
        return jsonify({'error': 'No current user logged in'}), 404

    saved = db.session.query(SavedRecipe).filter_by(user_id=token_id, id=savedrecipe_id).first()
    if not saved:
        return jsonify({'error': 'Saved recipe not found'}), 404

    return saved_recipe_schema.jsonify(saved), 200

#update a saved recipe's notes
@saved_recipes_bp.route('/<int:recipe_id>', methods=['PUT'])
@token_required     
def update_saved_recipe(savedrecipe_id):
    token_id = request.user_id
    user = db.session.get (User, token_id)
    if not user: 
        return jsonify({'error': 'No current user logged in'}), 404

    saved = db.session.query(SavedRecipe).filter_by(user_id=token_id, id=savedrecipe_id).first()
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
def delete_saved_recipe(savedrecipe_id):
    token_id = request.user_id
    saved = db.session.query(SavedRecipe).filter_by(user_id=token_id, id=savedrecipe_id).first()

    if not saved:
        return jsonify({'error': 'Saved recipe not found'}), 404

    db.session.delete(saved)
    db.session.commit()

    return jsonify({'message': 'Recipe removed from saved list'}), 200
