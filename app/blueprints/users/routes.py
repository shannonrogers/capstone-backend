from .schemas import login_schema, user_schema, users_schema
from flask import request, jsonify
from marshmallow import ValidationError
from app.models import User, db
from . import users_bp
from werkzeug.security import generate_password_hash, check_password_hash
from app.util.auth import encode_token, token_required


# LOGIN FOR Users
@users_bp.route('/login', methods=['POST'])
# @limiter.limit('5 per 10 min')
def login(): 
    try:
        data = login_schema.load(request.json)
    except ValidationError as e:
        return jsonify(e.messages), 400

    user = db.session.query(User).where(User.email==data['email']).first()

    if user and check_password_hash(user.password, data['password']): 
        token = encode_token(user.id)
        return jsonify({
            "message": f"Welcome {user.first_name}",
            "token": token
        }), 200
    
    return jsonify("Invalid email or password"), 401

#create
@users_bp.route('/register', methods=['POST'])
def create_user():
    try:
        data = user_schema.load(request.json)
    except ValidationError as e:
        return jsonify(e.messages), 400
    

    data['email'] = data['email'].strip().lower() #makes sure email is case insensitive
    data['password'] = generate_password_hash(data['password'])

    user = db.session.query(User).where(User.email == data['email']).first()

    if user: 
        return jsonify({'error': 'Email already in use, please login'}), 400

    new_user = User(**data)
    db.session.add(new_user)
    db.session.commit()
    return jsonify({"message": "Profile Successfully Created"})


#delete - they can only delete the profile logge into
@users_bp.route('', methods=['DELETE'])
@token_required
def delete_user(): 
    token_id = request.user_id
    user = db.session.get(User, token_id)

    db.session.delete(user)
    db.session.commit()
    return jsonify({"message": "Succesfully deleted profile"})

#read all users
@users_bp.route('', methods=['GET'])
def get_users(): 
    users=db.session.query(User).all()

    print(users)
    return(users_schema.jsonify(users)), 200

#read specific
@users_bp.route('/<int:user_id>', methods=['GET'])
def view_profile(user_id):
    user=db.session.get(User, user_id)
    if not user: 
        return jsonify({'error': 'User not found'}), 404
    return user_schema.jsonify(user), 200 

#update user - can only update the logged in user
@users_bp.route('/profile', methods=['PUT'])
@token_required
def update_user():
    token_id = request.user_id
    user = db.session.get(User, token_id)

    try:
        user_data = user_schema.load(request.json, partial=True)  # allow partial updates
    except ValidationError as e:
        return jsonify(e.messages), 400

    if "password" in user_data:
        user_data["password"] = generate_password_hash(user_data["password"])

    for key, value in user_data.items():
        setattr(user, key, value)

    db.session.commit()
    return user_schema.jsonify(user), 200

#get user's freinds
@users_bp.route('/friends', methods=['GET'])
@token_required
def get_friends():
    user = db.session.get(User, request.user_id)
    friends = [f.to_dict() for f in user.following] 
    return jsonify(friends), 200

@users_bp.route('/profile', methods=['GET'])
@token_required
def get_profile():
    user = db.session.get(User, request.user_id)
    return user_schema.jsonify(user), 200