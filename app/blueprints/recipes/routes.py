from .schemas import recipe_schema, recipes_schema
from flask import request, jsonify
from marshmallow import ValidationError
from app.models import Recipe, db, User
from . import recipes_bp
from werkzeug.security import generate_password_hash, check_password_hash
from app.util.auth import encode_token, token_required


#create
@recipes_bp.route('', methods=['POST'])
@token_required
def create_recipe():
    try:
        data = recipe_schema.load(request.json)
    except ValidationError as e:
        return jsonify(e.messages), 400

    token_id = request.user_id
    user = db.session.get(User, token_id)
 #checking to see if recipe already exists
    existing = db.session.query(Recipe).filter_by(user_id=user.id, name=data.get('name')).first()
    if existing: 
        return jsonify({"error": "recipe title already in system."}), 400

    new_recipe = Recipe(**data, user_id=user.id)
    db.session.add(new_recipe)
    db.session.commit()

    return jsonify({"message": "Recipe successfully created"})


# get current user's recipes
@recipes_bp.route('', methods=['GET'])
@token_required
def get_user_recipes(): 
    token_id = request.user_id
    user = db.session.get(User, token_id)

    recipes = db.session.query(Recipe).filter_by(user_id=user.id).all()

    return recipes_schema.jsonify(recipes), 200


# get all recipes marked public
@recipes_bp.route('/public', methods=['GET'])
@token_required #need to decide if I want this public
def get_public_recipes(): 

    recipes = db.session.query(Recipe).filter_by(is_public=True).all()

    return recipes_schema.jsonify(recipes), 200


# get a single recipe by ID
@recipes_bp.route('/<int:recipe_id>', methods=['GET'])
def get_recipe(recipe_id):
    recipe = db.session.get(Recipe, recipe_id)
    if not recipe:
        return jsonify({'error': 'Recipe not found'}), 404
    return recipe_schema.jsonify(recipe), 200

# update a recipe
@recipes_bp.route('/<int:recipe_id>', methods=['PUT'])
@token_required
def update_recipe(recipe_id):
    token_id = request.user_id
    user = db.session.get(User, token_id)
    recipe = db.session.get(Recipe, recipe_id)

    if not recipe: 
        return jsonify({"message": "recipe not in database"})
    
    if recipe.user_id != user.id:
        return jsonify({"error": "Not authorized to edit"}), 403
    
    try:
        recipe_data = recipe_schema.load(request.json, partial=True)  # allow partial updates
    except ValidationError as e:
        return jsonify(e.messages), 400

    for key, value in recipe_data.items():
        setattr(recipe, key, value)

    db.session.commit()
    return recipe_schema.jsonify(recipe), 200


# delete a recipe
@recipes_bp.route('/<int:recipe_id>', methods=['DELETE'])
@token_required
def delete_recipe(recipe_id): 
    token_id = request.user_id
    user = db.session.get(User, token_id)
    recipe = db.session.get(Recipe, recipe_id)

    if not recipe: 
        return jsonify({"message": "recipe not in database"})

    db.session.delete(recipe)
    db.session.commit()
    return jsonify({"message": "Succesfully deleted recipe"})

# search public recipes
#needed AI help for this one prompt: how would I search public recipes for something specific, it had my  models from checking earlier
@recipes_bp.route('/search', methods=['GET'])
def search_recipes():
    query = request.args.get('q', '')  # Get the search query from the URL params - need to use /search?q=pasta
    if not query:
        return jsonify({"error": "No search query provided"}), 400

    # Case-insensitive search on recipe name
    results = db.session.query(Recipe).filter(
        Recipe.is_public == True,
        Recipe.name.ilike(f"%{query}%")  # ilike is case-insensitive
    ).all()

    return recipes_schema.jsonify(results), 200
