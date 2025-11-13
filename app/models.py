from datetime import date
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship
from sqlalchemy import LargeBinary, String, Date, Table, ForeignKey, Column, Integer, Boolean, Text, UniqueConstraint

class Base(DeclarativeBase):
    pass

db = SQLAlchemy(model_class=Base)

follows = Table(
    'follows',
    Base.metadata,
    Column('follower_id', Integer, ForeignKey('users.id'), primary_key=True),
    Column('following_id', Integer, ForeignKey('users.id'), primary_key=True)
) 
# setting both columns to primary key creates a composite primary key.  This will mean that only one user can be followed once and follow once

# recipes_tags = Table(
#     'recipe_tags', 
#     Base.metadata, 
#     Column('recipe_id', Integer, ForeignKey('recipes.id'), primary_key=True),
#     Column('tag_id', Integer, ForeignKey('tags.id'), primary_key=True)
# )

# likes = Table(
#     'likes',
#     Base.metadata,
#     Column('user_id', Integer, ForeignKey('users.id'), primary_key=True),
#     Column('recipe_id', Integer, ForeignKey('recipes.id'), primary_key=True)
# )

class User(Base): 
    __tablename__ = 'users'

    id: Mapped[int] = mapped_column(primary_key=True)
    first_name: Mapped[str] = mapped_column(String(120), nullable=False)
    last_name: Mapped[str] = mapped_column(String(120), nullable=False)
    email: Mapped[str] = mapped_column(String(360), unique=True, nullable=False)
    password: Mapped[str] = mapped_column(String(500), nullable=False)

    recipes: Mapped[list['Recipe']]=relationship('Recipe', back_populates='user', cascade='all, delete-orphan')
    saved_recipes: Mapped[list['SavedRecipe']]=relationship('SavedRecipe', back_populates='user')
    # folders: Mapped[list['RecipeFolder']]=relationship('RecipeFolder', back_populates='user')
    followers: Mapped[list['User']]=relationship('User', secondary=follows, primaryjoin=id==follows.c.following_id, secondaryjoin=id==follows.c.follower_id, back_populates='following')
    following: Mapped[list['User']]=relationship('User', secondary=follows, primaryjoin=id==follows.c.follower_id, secondaryjoin=id==follows.c.following_id, back_populates='followers')
    # liked_recipes: Mapped[list['Recipe']]=relationship('Recipe', secondary=likes, back_populates='liked_by')

    def to_dict(self):
        # """Return a simplified dictionary of the user (excluding sensitive data)."""
        return {
            "id": self.id,
            "first_name": self.first_name,
            "last_name": self.last_name,
            "email": self.email
        }
class Recipe(Base): 
    __tablename__='recipes'

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(Integer, ForeignKey('users.id'))
    name: Mapped[str] = mapped_column(String(150), nullable=False)
    instructions: Mapped[str] = mapped_column(String(3000), nullable=False)
    notes: Mapped[str] = mapped_column(String(3000), nullable=True)
    servings: Mapped[int] = mapped_column(Integer, nullable=True)
    cuisine: Mapped[str] = mapped_column(String(100), nullable=True)
    ingredients: Mapped[str] = mapped_column(String(500), nullable=False)
   #ended up moving ingredients to be part of the recipe table as a text field to simplify things for now
    is_public: Mapped[bool] = mapped_column(Boolean, default=True)
    updated_at: Mapped[date] = mapped_column(Date, default=date.today, onupdate=date.today)
    #had to look up the on update part
    image: Mapped[bytes] = mapped_column(LargeBinary, nullable=True)
    image_mimetype: Mapped[str] = mapped_column(String(50), nullable=True)  #optional image mimetype for recipe



    user: Mapped['User']=relationship('User', back_populates='recipes')
    # ingredients: Mapped[list['Ingredient']]=relationship('Ingredient', back_populates='recipe', cascade='all, delete-orphan')
    # # cascade was a cool find - it allows you to delete all ingredients related to a recipe without doing it manually in crud.  So when I delete a recipe, I do not need to call out to delete the ingredients, it will just happen
    # liked_by: Mapped[list['User']]=relationship('User', secondary=likes, back_populates='liked_recipes')
    # tags: Mapped[list['Tag']]=relationship('Tag', secondary=recipes_tags, back_populates='recipes')
    # saved_by: Mapped[list['SavedRecipe']]=relationship('SavedRecipe', back_populates='recipe')


# class Ingredient(Base): 
#     __tablename__='ingredients'

#     id: Mapped[int] = mapped_column(primary_key=True)
#     recipe_id: Mapped[int] = mapped_column(Integer, ForeignKey('recipes.id'))
#     name: Mapped[str] = mapped_column(String(100), nullable=False)
#     quantity: Mapped[str] = mapped_column(String(30), nullable=False)
    

#     recipe: Mapped['Recipe']=relationship('Recipe', back_populates='ingredients')

class SavedRecipe(Base): 
    __tablename__='saved_recipes'

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(Integer, ForeignKey('users.id'))
    name: Mapped[str] = mapped_column(String(150), nullable=False)
    instructions: Mapped[str] = mapped_column(String(3000), nullable=False)
    notes: Mapped[str] = mapped_column(String(3000), nullable=True)
    servings: Mapped[int] = mapped_column(Integer, nullable=True)
    cuisine: Mapped[str] = mapped_column(String(100), nullable=True)
    ingredients: Mapped[str] = mapped_column(String(500), nullable=False)
    image: Mapped[bytes] = mapped_column(LargeBinary, nullable=True)
    image_mimetype: Mapped[str] = mapped_column(String(50), nullable=True)
    source: Mapped[str] = mapped_column(String(50), default='local')  #optional image mimetype for recipe

    user: Mapped['User'] = relationship('User', back_populates='saved_recipes')
    

# class RecipeFolder(Base): #leaving this out for now, will hopefully come back to it
#     __tablename__='recipe_folders'

#     id: Mapped[int] = mapped_column(primary_key=True)
#     user_id: Mapped[int] = mapped_column(Integer, ForeignKey('users.id')) 
#     name:  Mapped[str] = mapped_column(String(50), nullable=False)

#     __table_args__ = (
#         UniqueConstraint('user_id', 'name', name='uq_user_folder_name'),
#     )
#     # I didn't want the user to be able to create multiple folders with the same name, but I wasn't sure how to make it unique for a single user. chat gpt said to use the unique constraint above. 
#     # the user_id and name ensure that the folder name is unique for that id
#     # the name=uq_user...is the constraint's name in the database 

#     user: Mapped['User'] = relationship('User', back_populates='folders')

# class Tag(Base): #leaving this out for now, will hopefully come back to it
#     __tablename__='tags'

#     id: Mapped[int] = mapped_column(primary_key=True)
#     name:  Mapped[str] = mapped_column(String(50), unique=True, nullable=False)

#     recipes: Mapped[list['Recipe']] = relationship('Recipe', secondary=recipes_tags, back_populates='tags')

    
# used chat gpt to check the setup before continuing. It said because followers and follwoing is self referencing, there needs to be a defined primary join and secondary join to avoid potential ambiguity errors.
#without the distiction, sql doesn't know which column to put follower vs following
# primary will be the parent, secondary will be the target - for follwoers, the paraent is following because this id is the the one being followed so we are fetching all users who follow that id
#for following, it is the opposite, followers are the primary because we are looking for all the instances where this user is the follower