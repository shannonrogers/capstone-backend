from app.extensions import ma
from app.models import Ingredient

class IngredientSchema(ma.SQLAlchemyAutoSchema):
    class Meta: 
        model = Ingredient
   
ingredient_schema = IngredientSchema()
ingredients_schema = IngredientSchema(many=True)