from app.extensions import ma
from app.models import SavedRecipe

class SavedRecipeSchema(ma.SQLAlchemyAutoSchema):
    class Meta: 
        model = SavedRecipe
        include_fk = True
   

saved_recipe_schema = SavedRecipeSchema()
saved_recipes_schema = SavedRecipeSchema(many=True)
