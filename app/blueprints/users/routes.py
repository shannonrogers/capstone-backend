from .schemas import login_schema, user_schema, users_schema
from flask import request, jsonify
from marshmallow import ValidationError
from app.models import User, db
from . import users_bp
from werkzeug.security import generate_password_hash, check_password_hash


#LOGIN FOR Users
# @users_bp.route('/login', methods=['POST'])
# # @limiter.limit('5 per 10 min')
# def login(): 
#     try:
#         data = login_schema.load(request.json)
#     except ValidationError as e:
#         return jsonify(e.messages), 400

#     user = db.session.query(Users).where(Users.email==data['email']).first()

#     if mechanic and check_password_hash(mechanic.password, data['password']): 
#         token = encode_token(mechanic.id)
#         return jsonify({
#             "message": f"Welcome {mechanic.first_name}",
#             "token": token
#         }), 200
    
#     return jsonify("Invalid email or password"), 403

#create
@users_bp.route('/', methods=['POST'])
def create_user():
    try:
        data = user_schema.load(request.json)
    except ValidationError as e:
        return jsonify(e.messages), 400
    
    data['password'] = generate_password_hash(data['password'])

    user = db.session.query(User).where(User.email == data['email']).first()

    if user: 
        return jsonify({'error': 'Email already in use, please login'}), 400

    new_user = User(**data)
    db.session.add(new_user)
    db.session.commit()
    return jsonify({"message": "Profile Successfully Created"})
# automatically login after creating?


#delete

#view profile

#update profile

#search users