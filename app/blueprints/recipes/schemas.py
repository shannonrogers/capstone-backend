from app.extensions import ma
from app.models import Recipe
from app.blueprints.ingredients.schemas import IngredientSchema

class RecipeSchema(ma.SQLAlchemyAutoSchema):
    ingredients = ma.Nested(IngredientSchema, many=True)

    class Meta: 
        model = Recipe
        include_relationships = True
        load_instance = True
   
recipe_schema = RecipeSchema()
recipes_schema = RecipeSchema(many=True)