from flask import Flask, request, jsonify
from flask_cors import CORS
from models import ContactManager
import os

app = Flask(__name__)
CORS(app)

# Initialize contact manager with data file path
data_dir = os.path.dirname(os.path.abspath(__file__))
data_file = os.path.join(data_dir, 'contacts.json')
contact_manager = ContactManager(data_file)


@app.route('/api/contacts', methods=['GET'])
def get_contacts():
    """Get all contacts"""
    try:
        contacts = contact_manager.get_all_contacts()
        return jsonify({
            'success': True,
            'data': [contact.to_dict() for contact in contacts]
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@app.route('/api/contacts', methods=['POST'])
def add_contact():
    """Add a new contact"""
    try:
        data = request.get_json()
        
        # Validate required fields
        if not data or 'name' not in data or 'phone' not in data:
            return jsonify({
                'success': False,
                'error': 'Name and phone are required'
            }), 400
        
        name = data['name'].strip()
        phone = data['phone'].strip()
        email = data.get('email', '').strip() if data.get('email') else None
        address = data.get('address', '').strip() if data.get('address') else None
        
        # Basic validation
        if not name:
            return jsonify({
                'success': False,
                'error': 'Name cannot be empty'
            }), 400
        
        if not phone:
            return jsonify({
                'success': False,
                'error': 'Phone cannot be empty'
            }), 400
        
        # Create contact
        contact = contact_manager.add_contact(name, phone, email, address)
        
        return jsonify({
            'success': True,
            'data': contact.to_dict()
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@app.route('/api/contacts/search', methods=['GET'])
def search_contacts():
    """Search contacts by name or phone"""
    try:
        query = request.args.get('q', '').strip()
        
        if not query:
            return jsonify({
                'success': False,
                'error': 'Search query is required'
            }), 400
        
        contacts = contact_manager.search(query)
        
        return jsonify({
            'success': True,
            'data': [contact.to_dict() for contact in contacts],
            'query': query,
            'count': len(contacts)
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@app.route('/api/contacts/<contact_id>', methods=['GET'])
def get_contact(contact_id):
    """Get a specific contact by ID"""
    try:
        contact = contact_manager.get_contact_by_id(contact_id)
        
        if not contact:
            return jsonify({
                'success': False,
                'error': 'Contact not found'
            }), 404
        
        return jsonify({
            'success': True,
            'data': contact.to_dict()
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@app.route('/api/contacts/<contact_id>', methods=['PUT'])
def update_contact(contact_id):
    """Update a specific contact"""
    try:
        data = request.get_json()
        
        if not data:
            return jsonify({
                'success': False,
                'error': 'No data provided'
            }), 400
        
        contact = contact_manager.update_contact(
            contact_id,
            name=data.get('name'),
            phone=data.get('phone'),
            email=data.get('email'),
            address=data.get('address')
        )
        
        if not contact:
            return jsonify({
                'success': False,
                'error': 'Contact not found'
            }), 404
        
        return jsonify({
            'success': True,
            'data': contact.to_dict()
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@app.route('/api/contacts/<contact_id>', methods=['DELETE'])
def delete_contact(contact_id):
    """Delete a specific contact"""
    try:
        success = contact_manager.delete_contact(contact_id)
        
        if not success:
            return jsonify({
                'success': False,
                'error': 'Contact not found'
            }), 404
        
        return jsonify({
            'success': True,
            'message': 'Contact deleted successfully'
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        'success': True,
        'message': 'Contact Management API is running',
        'version': '1.0.0'
    })


if __name__ == '__main__':
    print("Starting Contact Management API...")
    print(f"Data file: {data_file}")
    app.run(debug=True, host='0.0.0.0', port=5000)
