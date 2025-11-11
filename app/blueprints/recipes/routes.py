from .schemas import recipe_schema, recipes_schema
from flask import request, jsonify
from marshmallow import ValidationError
from app.models import Recipe, db, User
from .schemas import recipe_schema
from . import recipes_bp
from werkzeug.security import generate_password_hash, check_password_hash
from app.util.auth import encode_token, token_required
import json

#create recipe - good added image sending as FORM!!!!
@recipes_bp.route('', methods=['POST'])
@token_required
def create_recipe():
    token_id = request.user_id
    user = db.session.get(User, token_id)
    if not user:
        return jsonify({"error": "No current user logged in"}), 404
    
    try:
        data = recipe_schema.load(request.form) #used chat gpt to helped me integrate the photo here.  it said to use form
    except ValidationError as e:
        return jsonify(e.messages), 400

    name = data['name'].strip().title()
    data['name'] = name
    existing_recipe = db.session.query(Recipe).filter_by(user_id=user.id, name=name).first()
    if existing_recipe:
        return jsonify({"error": "Recipe title already exists, please adjust"}), 400
    
    file = request.files.get('image')
    if file:
        data['image'] = file.read()
        data['image_mimetype'] = file.mimetype

    recipe = Recipe(
    user_id=user.id,
    name=name,
    instructions=data.get('instructions'),
    notes=data.get('notes'),
    servings=data.get('servings'),
    cuisine=data.get('cuisine'),
    ingredients=data.get('ingredients'),  # already a string
    image=data.get('image'),
    image_mimetype=data.get('image_mimetype'),
    is_public=data.get('is_public', True)   
    )

    db.session.add(recipe)
    db.session.commit()
    return recipe_schema.jsonify(recipe), 201


# get current user's recipes - good
@recipes_bp.route('', methods=['GET'])
@token_required
def get_user_recipes(): 
    token_id = request.user_id
    user = db.session.get(User, token_id)

    if not user:
        return jsonify({"error": "No current user logged in"}), 404

    recipes = db.session.query(Recipe).filter_by(user_id=user.id).all()

    return recipes_schema.jsonify(recipes), 200


# get all recipes marked public - good
@recipes_bp.route('/public', methods=['GET'])
@token_required 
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

    if not user:
        return jsonify({"error": "No current user logged in"}), 404

    if not recipe: 
        return jsonify({"message": "recipe not in database"})
    
    if recipe.user_id != user.id: 
        return jsonify({"message": "not authorized to update this recipe"}), 403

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

    if not user:
        return jsonify({"error": "No current user logged in"}), 404
    
    if not recipe: 
     return jsonify({"message": "recipe not in database"})

    if recipe.user_id != user.id:
        return jsonify({"message": "not authorized to delete this recipe"}), 403


    db.session.delete(recipe)
    db.session.commit()
    return jsonify({"message": "Succesfully deleted recipe"})

# search public recipes
#needed AI help for this one prompt: how would I search public recipes for something specific 
@recipes_bp.route('/search', methods=['GET'])
def search_recipes():
    query = request.args.get('query', '').strip().lower()
    if not query:
        return jsonify({"error": "No search query provided"}), 400

    # Case-insensitive search on recipe name
    results = db.session.query(Recipe).filter(
        Recipe.is_public == True,
        Recipe.name.ilike(f"%{query}%")  # ilike is case-insensitive
    ).all()

    if len(results) == 0:
        return jsonify({"message": "No public recipes found matching the query"}), 404

    return recipes_schema.jsonify(results), 200
