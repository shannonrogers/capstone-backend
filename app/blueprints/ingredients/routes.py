
from flask import Blueprint, request, jsonify
from marshmallow import ValidationError
from app.models import Ingredient, Recipe, db, User
from .schemas import ingredient_schema, ingredients_schema
from app.util.auth import token_required
from . import ingredients_bp


# CREATE Ingredient
@ingredients_bp.route('/recipe/<int:recipe_id>', methods=['POST']) 
@token_required
def create_ingredient(recipe_id):
    token_id = request.user_id
    user = db.session.get(User, token_id)

    try:
        data = ingredient_schema.load(request.json, partial=True)  #partical because recipe_id is in the url
    except ValidationError as e:
        return jsonify(e.messages), 400

    # Check if the recipe exists and belongs to the user or is public
    recipe = db.session.get(Recipe, recipe_id)
    if not recipe:
        return jsonify({'error': 'Recipe not found'}), 404
    if recipe.user_id != user.id: #not able to update public recipes directly, only once saved. 
        return jsonify({'error': 'Not authorized to add ingredient to this recipe'}), 403

    # Check if the ingredient already exists for this recipe
    existing = (
        db.session.query(Ingredient)
        .filter_by(recipe_id=recipe_id, name=data['name'])
        .first()
    )
    if existing:
        return jsonify({'error': f"Ingredient '{data['name']}' already exists for this recipe."}), 400

    # Add recipe_id to data before creating
    data['recipe_id'] = recipe_id

    # Create ingredient
    new_ingredient = Ingredient(**data)
    db.session.add(new_ingredient)
    db.session.commit()

    return ingredient_schema.jsonify(new_ingredient), 201


# READ all ingredients for a specific recipe (only public or user's recipe)
@ingredients_bp.route('/recipe/<int:recipe_id>', methods=['GET'])
@token_required
def get_ingredients_for_recipe(recipe_id):
    token_id = request.user_id
    user = db.session.get(User, token_id)
    
    recipe = db.session.get(Recipe, recipe_id)
    if not recipe:
        return jsonify({'error': 'Recipe not found'}), 404
    
    if not recipe.is_public or recipe.user_id != user.id:
        return jsonify({'error': 'Not authorized to view ingredients for this recipe'}), 403

    ingredients = db.session.query(Ingredient).filter_by(recipe_id=recipe.id).all()
    return ingredients_schema.jsonify(ingredients), 200


# READ recipes that include a specific ingredient
@ingredients_bp.route('/search', methods=['GET'])
@token_required
def get_recipes_by_ingredient():
    token_id = request.user_id
    user = db.session.get(User, token_id)
    
    name = request.args.get('name')
    if not name:
        return jsonify({'error': 'Ingredient name is required'}), 400

    # Case-insensitive search
    ingredients = db.session.query(Ingredient).filter(
        Ingredient.name.ilike(f"%{name}%")
    ).all()

    # Get recipes that are either public or owned by the user
    recipes = []
    for ing in ingredients:
        if ing.recipe.is_public or ing.recipe.user_id == user.id:
            recipes.append(ing.recipe)

    # Remove duplicates
    recipes = list({r.id: r for r in recipes}.values())
    from app.blueprints.recipes.schemas import recipes_schema  # assuming you have this
    return recipes_schema.jsonify(recipes), 200


# UPDATE an ingredient (only if recipe belongs to the user)
@ingredients_bp.route('/<int:ingredient_id>', methods=['PUT'])
@token_required
def update_ingredient(ingredient_id):
    token_id = request.user_id
    user = db.session.get(User, token_id)

    ingredient = db.session.get(Ingredient, ingredient_id)
    if not ingredient:
        return jsonify({'error': 'Ingredient not found'}), 404

    if ingredient.recipe.user_id != user.id:
        return jsonify({'error': 'Not authorized to update this ingredient'}), 403

    try:
        data = ingredient_schema.load(request.json, partial=True)
    except ValidationError as e:
        return jsonify(e.messages), 400

    for key, value in data.items():
        setattr(ingredient, key, value)

    db.session.commit()
    return ingredient_schema.jsonify(ingredient), 200


# DELETE an ingredient
@ingredients_bp.route('/<int:ingredient_id>', methods=['DELETE'])
@token_required
def delete_ingredient(ingredient_id):
    token_id = request.user_id
    user = db.session.get(User, token_id)

    ingredient = db.session.get(Ingredient, ingredient_id)
    if not ingredient:
        return jsonify({'error': 'Ingredient not found'}), 404

    if ingredient.recipe.user_id != user.id:
        return jsonify({'error': 'Not authorized to delete this ingredient'}), 403

    db.session.delete(ingredient)
    db.session.commit()
    return jsonify({'message': 'Ingredient deleted successfully'}), 200