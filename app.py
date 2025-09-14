from flask import Flask, request, jsonify
from flask_cors import CORS
from datetime import datetime
import json
from models import users, User

# Initialize Flask app
app = Flask(__name__)

# Enable CORS for all routes
CORS(app)

# Helper function to serialize datetime objects
def json_serial(obj):
    if isinstance(obj, datetime):
        return obj.isoformat()
    raise TypeError("Type not serializable")

# Health check endpoint
@app.route('/api/health', methods=['GET'])
def health_check():
    return jsonify({
        'status': 'healthy',
        'timestamp': datetime.now(),
        'message': 'API is running successfully'
    })

# Get all users
@app.route('/api/users', methods=['GET'])
def get_users():
    try:
        return jsonify({
            'success': True,
            'users': [user.__dict__ for user in users],
            'count': len(users)
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

# Get single user by ID
@app.route('/api/users/<int:user_id>', methods=['GET'])
def get_user(user_id):
    try:
        user = next((user for user in users if user.id == user_id), None)
        
        if user:
            return jsonify({
                'success': True,
                'user': user.__dict__
            })
        else:
            return jsonify({
                'success': False,
                'error': 'User not found'
            }), 404
            
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

# Create new user
@app.route('/api/users', methods=['POST'])
def create_user():
    try:
        data = request.get_json()
        
        # Validation
        if not data or 'name' not in data or 'email' not in data:
            return jsonify({
                'success': False,
                'error': 'Name and email are required'
            }), 400
        
        # Check if email already exists
        if any(user.email == data['email'] for user in users):
            return jsonify({
                'success': False,
                'error': 'Email already exists'
            }), 400
        
        # Create new user
        new_id = max(user.id for user in users) + 1 if users else 1
        new_user = User(
            id=new_id,
            name=data['name'],
            email=data['email']
        )
        
        users.append(new_user)
        
        return jsonify({
            'success': True,
            'message': 'User created successfully',
            'user': new_user.__dict__
        }), 201
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

# Update user
@app.route('/api/users/<int:user_id>', methods=['PUT'])
def update_user(user_id):
    try:
        data = request.get_json()
        user = next((user for user in users if user.id == user_id), None)
        
        if not user:
            return jsonify({
                'success': False,
                'error': 'User not found'
            }), 404
        
        # Update fields if provided
        if 'name' in data:
            user.name = data['name']
        if 'email' in data:
            # Check if email is unique (excluding current user)
            if any(u.email == data['email'] and u.id != user_id for u in users):
                return jsonify({
                    'success': False,
                    'error': 'Email already exists'
                }), 400
            user.email = data['email']
        
        return jsonify({
            'success': True,
            'message': 'User updated successfully',
            'user': user.__dict__
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

# Delete user
@app.route('/api/users/<int:user_id>', methods=['DELETE'])
def delete_user(user_id):
    try:
        global users
        user = next((user for user in users if user.id == user_id), None)
        
        if not user:
            return jsonify({
                'success': False,
                'error': 'User not found'
            }), 404
        
        users = [user for user in users if user.id != user_id]
        
        return jsonify({
            'success': True,
            'message': 'User deleted successfully'
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

# Error handlers
@app.errorhandler(404)
def not_found(error):
    return jsonify({
        'success': False,
        'error': 'Endpoint not found'
    }), 404

@app.errorhandler(405)
def method_not_allowed(error):
    return jsonify({
        'success': False,
        'error': 'Method not allowed'
    }), 405

if __name__ == '__main__':
    app.run()