from .schemas import recipe_schema, recipes_schema
from flask import request, jsonify
from marshmallow import ValidationError
from app.models import Ingredient, Recipe, db, User
from . import recipes_bp
from werkzeug.security import generate_password_hash, check_password_hash
from app.util.auth import encode_token, token_required


#create
# POST /recipes
@recipes_bp.route('', methods=['POST'])
@token_required
def create_recipe():
    user_id = request.user_id
    user = db.session.get(User, user_id)

    data = request.get_json()

    # Validate required fields
    name = data.get('name')
    instructions = data.get('instructions')
    if not name or not instructions:
        return jsonify({"error": "Recipe must have a name and instructions"}), 400

    # Check if recipe already exists for this user
    existing = Recipe.query.filter_by(user_id=user.id, name=name).first()
    if existing:
        return jsonify({"error": "Recipe title already exists"}), 400

    # Create recipe
    recipe = Recipe(
        user_id=user.id,
        name=name,
        instructions=instructions,
        notes=data.get('notes'),
        servings=data.get('servings'),
        cuisine=data.get('cuisine')
    )
    db.session.add(recipe)
    db.session.flush()  # Needed to get recipe.id before committing

    # Add ingredients if provided
    for ing in data.get('ingredients', []):
        ingredient_name = ing.get('name', '').strip().lower()
        quantity = ing.get('quantity')
        unit = ing.get('unit')

        if not ingredient_name or not quantity or not unit:
            continue  # skip invalid ingredient entries

        ingredient = Ingredient(
            recipe_id=recipe.id,
            name=ingredient_name,
            quantity=f"{quantity} {unit}"
        )
        db.session.add(ingredient)

    db.session.commit()

    # Return recipe with ingredients
    recipe_dict = {
        "id": recipe.id,
        "name": recipe.name,
        "instructions": recipe.instructions,
        "notes": recipe.notes,
        "servings": recipe.servings,
        "cuisine": recipe.cuisine,
        "ingredients": [{"name": i.name, "quantity": i.quantity} for i in recipe.ingredients]
    }

    return jsonify(recipe_dict), 201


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
    query = request.args.get('query', '').strip().lower()
    if not query:
        return jsonify({"error": "No search query provided"}), 400

    # Case-insensitive search on recipe name
    results = db.session.query(Recipe).filter(
        Recipe.is_public == True,
        Recipe.name.ilike(f"%{query}%")  # ilike is case-insensitive
    ).all()

    return recipes_schema.jsonify(results), 200
