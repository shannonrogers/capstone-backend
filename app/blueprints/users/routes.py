from .schemas import login_schema, user_schema, users_schema
from flask import request, jsonify
from marshmallow import ValidationError
from app.models import User, db, SavedRecipe, Recipe
from . import users_bp
from werkzeug.security import generate_password_hash, check_password_hash
from app.util.auth import encode_token, token_required

#all checked and good

# LOGIN FOR Users
@users_bp.route('/login', methods=['POST'])
# @limiter.limit('5 per 10 min')
def login(): 
    try:
        data = login_schema.load(request.json)
    except ValidationError as e:
        return jsonify(e.messages), 400

    user = db.session.query(User).where(User.email == data['email'].lower()).first()

    if user and check_password_hash(user.password, data['password']): 
        token = encode_token(user.id)
        return jsonify({
            "message": f"Welcome {user.first_name}",
            "token": token, 
            "user": user_schema.dump(user)
        }), 200
    
    return jsonify("Invalid email or password"), 401

#create new user
@users_bp.route('/register', methods=['POST'])
def create_user():
    try:
        data = user_schema.load(request.json)
    except ValidationError as e:
        return jsonify(e.messages), 400
    

    data['email'] = data['email'].strip().lower() #makes sure email is case insensitive
    data['password'] = generate_password_hash(data['password'])
    data['first_name'] = data['first_name'].strip().capitalize()
    data['last_name'] = data['last_name'].strip().capitalize()

    user = db.session.query(User).where(User.email == data['email']).first()

    if user: 
        return jsonify({'error': 'Email already in use, please login'}), 400
    

    new_user = User(**data)
    db.session.add(new_user)
    db.session.commit()
    return jsonify({"message": "Profile Successfully Created"})


#delete - they can only delete the profile logged into
@users_bp.route('', methods=['DELETE'])
@token_required
def delete_user(): 
    token_id = request.user_id
    user = db.session.get(User, token_id)
    if not user: 
        return jsonify({'error': 'No current user logged in'}), 404

    db.session.query(SavedRecipe).filter_by(user_id=user.id).delete()
    db.session.delete(user)
    db.session.commit()
    return jsonify({"message": "Succesfully deleted profile"})

#read all users
@users_bp.route('', methods=['GET'])
def get_users(): 
    users=db.session.query(User).all()

    return(users_schema.jsonify(users)), 200

#------Profile Routes------------------------------------------------------------------------------------
#read specific
@users_bp.route('/<int:user_id>/profile', methods=['GET'])
def view_profile(user_id):
    user=db.session.get(User, user_id)
    if not user: 
        return jsonify({'error': 'No current user logged in'}), 404
    return user_schema.jsonify(user), 200 

#update user - can only update the logged in user
#also get user profile - update function is on the profile
@users_bp.route('/profile', methods=['PUT'])
@token_required
def update_user():
    token_id = request.user_id
    user = db.session.get(User, token_id)
    if not user: 
        return jsonify({'error': 'No current user logged in'}), 404
    try:
        user_data = user_schema.load(request.json, partial=True)  # allow partial updates
    except ValidationError as e:
        return jsonify(e.messages), 400

    if "password" in user_data:
        user_data["password"] = generate_password_hash(user_data["password"])
    if "email" in user_data:
        user_data["email"] = user_data["email"].strip().lower()

    for key, value in user_data.items():
        setattr(user, key, value)

    db.session.commit()
    return user_schema.jsonify(user), 200

#-------------------------------------------------------------------------------------------
#social Crud
#-------------------------------------------------------------------------------------------


#get user's following
@users_bp.route('/following', methods=['GET'])
@token_required
def get_following():
    token_id = request.user_id
    user = db.session.get(User, token_id)
    if not user: 
        return jsonify({'error': 'No current user logged in'}), 404

    if len(user.following) == 0: 
        return jsonify([]), 200
    friends = [f.to_dict() for f in user.following] #copilot showed me this - for f in user.following create a dictionary and save to friends list
    return jsonify(friends), 200

#follow a user
@users_bp.route('/follow/<int:user_id>', methods=['POST'])
@token_required
def follow_user(user_id):
    token_id = request.user_id
    user = db.session.get(User, token_id)
    user_to_follow = db.session.get(User, user_id)

    if not user:
        return jsonify({'error': 'No current user logged in'}), 404
    
    if not user_to_follow:
        return jsonify({'error': 'User not found'}), 404

    if user_to_follow in user.following:
        return jsonify({'message': 'Already following this user'}), 400

    user.following.append(user_to_follow)
    db.session.commit()

    return jsonify({'message': f'You are now following {user_to_follow.first_name}'}), 200

#unfollow a user
@users_bp.route('/unfollow/<int:user_id>', methods=['DELETE'])
@token_required
def unfollow_user(user_id):
    token_id = request.user_id
    user = db.session.get(User, token_id)
    user_to_unfollow = db.session.get(User, user_id)

    if not user: 
        return jsonify({'error': 'No current user logged in'}), 404

    if not user_to_unfollow:
        return jsonify({'error': 'User not found'}), 404

    if user_to_unfollow not in user.following:
        return jsonify({'message': 'You are not following this user'}), 400

    user.following.remove(user_to_unfollow)
    db.session.commit()

    return jsonify({'message': f'You have unfollowed {user_to_unfollow.first_name}'}), 200

#get user's followers
@users_bp.route('/followers', methods=['GET'])  
@token_required
def get_followers():
    token_id = request.user_id
    user = db.session.get(User, token_id)

    if not user:
        return jsonify({'error': 'No current user logged in'}), 404

    if len(user.followers) == 0: 
        return jsonify({'message': 'You have no followers'}), 200
    followers = [f.to_dict() for f in user.followers] 
    return jsonify(followers), 200

