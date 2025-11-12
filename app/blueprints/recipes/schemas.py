from app.extensions import ma
from app.models import Recipe


class RecipeSchema(ma.SQLAlchemyAutoSchema):
    class Meta: 
        model = Recipe
        include_fk = True
        exclude =('image',)
   
recipe_schema = RecipeSchema()
recipes_schema = RecipeSchema(many=True)