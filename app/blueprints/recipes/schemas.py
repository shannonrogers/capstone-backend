from app.extensions import ma
from app.models import Recipe


class RecipeSchema(ma.SQLAlchemyAutoSchema):
    class Meta: 
        model = Recipe
        foreign_keys = True
   
recipe_schema = RecipeSchema()
recipes_schema = RecipeSchema(many=True)