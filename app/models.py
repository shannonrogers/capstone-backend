from datetime import date
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship
from sqlalchemy import String, Date, Float, Table, ForeignKey, Column, Integer, Boolean, UniqueConstraint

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

recipes_tags = Table(
    'recipe_tags', 
    Base.metadata, 
    Column('recipe_id', Integer, ForeignKey('recipes.id'), primary_key=True),
    Column('tag_id', Integer, ForeignKey('tags.id'), primary_key=True)
)

likes = Table(
    'likes',
    Base.metadata,
    Column('user_id', Integer, ForeignKey('users.id'), primary_key=True),
    Column('recipe_id', Integer, ForeignKey('recipes.id'), primary_key=True)
)

class Users(Base): 
    __tablename__ = 'users'

    id: Mapped[int] = mapped_column(primary_key=True)
    first_name: Mapped[str] = mapped_column(String(120), nullable=False)
    last_name: Mapped[str] = mapped_column(String(120), nullable=False)
    email: Mapped[str] = mapped_column(String(360), unique=True, nullable=False)
    password: Mapped[str] = mapped_column(String(500), nullable=False)

    recipes: Mapped[list['Recipes']]=relationship('Recipes', back_populates='user')
    saved_recipes: Mapped[list['SavedRecipes']]=relationship('SavedRecipes', back_populates='user')
    folders: Mapped[list['RecipeFolders']]=relationship('RecipeFolders', back_populates='user')
    followers: Mapped[list['Users']]=relationship('Users', secondary=follows, primaryjoin=id==follows.c.following_id, secondaryjoin=id==follows.c.follower_id, back_populates='following')
    following: Mapped[list['Users']]=relationship('Users', secondary=follows, primaryjoin=id==follows.c.follower_id, secondaryjoin=id==follows.c.following_id, back_populates='followers')
    liked_recipes: Mapped[list['Recipes']]=relationship('Recipes', secondary=likes, back_populates='liked_by')

class Recipes(Base): 
    __tablename__='recipes'

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(Integer, ForeignKey('users.id'))
    name: Mapped[str] = mapped_column(String(150), nullable=False)
    instructions: Mapped[str] = mapped_column(String(3000), nullable=False)
    notes: Mapped[str] = mapped_column(String(3000), nullable=True)
    is_public: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    created_at: Mapped[date] = mapped_column(Date, default=date.today)
    updated_at: Mapped[date] = mapped_column(Date, default=date.today, onupdate=date.today)
    # had to lookup how to default today's date

    user: Mapped['Users']=relationship('Users', back_populates='recipes')
    ingredients: Mapped[list['Ingredients']]=relationship('Ingredients', back_populates='recipe', cascade='all, delete-orphan')
    # cascade was a cool find - it allows you to delete all ingredients related to a recipe without doing it manually in crud.  So when I delete a recipe, I do not need to call out to delete the ingredients, it will just happen
    liked_by: Mapped[list['Users']]=relationship('Users', secondary=likes, back_populates='liked_recipes')
    tags: Mapped[list['Tags']]=relationship('Tags', secondary=recipes_tags, back_populates='recipes')
    saved_by: Mapped[list['SavedRecipes']]=relationship('SavedRecipes', back_populates='recipe')

class Ingredients(Base): 
    __tablename__='ingredients'

    id: Mapped[int] = mapped_column(primary_key=True)
    recipe_id: Mapped[int] = mapped_column(Integer, ForeignKey('recipes.id'))
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    quantity: Mapped[str] = mapped_column(String(30), nullable=False)

    recipe: Mapped['Recipes']=relationship('Recipes', back_populates='ingredients')

class SavedRecipes(Base): 
    __tablename__='saved_recipes'

    user_id: Mapped[int] = mapped_column(Integer, ForeignKey('users.id'), primary_key=True)
    recipe_id: Mapped[int] = mapped_column(Integer, ForeignKey('recipes.id'), primary_key=True)
    favorite: Mapped[bool] = mapped_column(Boolean, default=False)  
    created_at: Mapped[date] = mapped_column(Date, default=date.today)

    user: Mapped['Users'] = relationship('Users', back_populates='saved_recipes')
    recipe: Mapped['Recipes'] = relationship('Recipes', back_populates='saved_by')

class RecipeFolders(Base): 
    __tablename__='recipe_folders'

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(Integer, ForeignKey('users.id')) 
    name:  Mapped[str] = mapped_column(String(50), nullable=False)

    __table_args__ = (
        UniqueConstraint('user_id', 'name', name='uq_user_folder_name'),
    )
    # I didn't want the user to be able to create multiple folders with the same name, but I wasn't sure how to make it unique for a single user. chat gpt said to use the unique constraint above. 
    # the user_id and name ensure that the folder name is unique for that id
    # the name=uq_user...is the constraint's name in the database 

    user: Mapped['Users'] = relationship('Users', back_populates='folders')

class Tags(Base): 
    __tablename__='tags'

    id: Mapped[int] = mapped_column(primary_key=True)
    name:  Mapped[str] = mapped_column(String(50), unique=True, nullable=False)

    recipes: Mapped[list['Recipes']] = relationship('Recipes', secondary=recipes_tags, back_populates='tags')

    
# used chat gpt to check the setup before continuing. It said because followers and follwoing is self referencing, there needs to be a defined primary join and secondary join to avoid potential ambiguity errors.
#without the distiction, sql doesn't know which column to put follower vs following
# primary will be the parent, secondary will be the target - for follwoers, the paraent is following because this id is the the one being followed so we are fetching all users who follow that id
#for following, it is the opposite, followers are the primary because we are looking for all the instances where this user is the follower