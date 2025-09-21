from flask import Flask, jsonify, request
from http import HTTPStatus
import logging
import re
from typing import Dict, List, Optional

logging.basicConfig(
    filename='api.log',
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)

app = Flask(__name__)

students = [
    {"id": 1, "name": "John Doe", "email": "john.doe@example.com", "age": 20, "gender": "male"},
    {"id": 2, "name": "Jane Doe", "email": "jane.doe@example.com", "age": 21, "gender": "female"},
    {"id": 3, "name": "Jim Doe", "email": "jim.doe@example.com", "age": 22, "gender": "male"},
    {"id": 4, "name": "Jill Doe", "email": "jill.doe@example.com", "age": 23, "gender": "female"},
    {"id": 5, "name": "Jack Doe", "email": "jack.doe@example.com", "age": 24, "gender": "male"}
]

def validate_student_data(data: Dict) -> tuple[bool, Optional[str]]:
    """Validate student data for POST and PUT requests."""
    required_fields = ['name', 'email', 'age', 'gender']
    
    if not all(field in data and data[field] for field in required_fields):
        return False, "Missing required fields"
    
    if not isinstance(data['name'], str) or len(data['name'].strip()) < 2:
        return False, "Name must be a string with at least 2 characters"
    
    email_regex = r'^[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+$'
    if not isinstance(data['email'], str) or not re.match(email_regex, data['email']):
        return False, "Invalid email format"
    
    if not isinstance(data['age'], int) or data['age'] < 1 or data['age'] > 150:
        return False, "Age must be an integer between 1 and 150"
    
    valid_genders = ['male', 'female', 'other']
    if not isinstance(data['gender'], str) or data['gender'].lower() not in valid_genders:
        return False, "Gender must be one of: male, female, other"
    
    return True, None

@app.errorhandler(404)
def not_found_error(error):
    """Handle 404 errors."""
    logging.error(f"404 Error: {str(error)}")
    return jsonify({"error": "Not found"}), HTTPStatus.NOT_FOUND

@app.errorhandler(Exception)
def handle_exception(error):
    """Handle general exceptions."""
    logging.error(f"Exception: {str(error)}")
    return jsonify({
        "error": "An error occurred",
        "message": str(error)
    }), HTTPStatus.INTERNAL_SERVER_ERROR

@app.route('/students', methods=['GET'])
def get_students():
    """
    Retrieve all students with pagination and optional search.
    Query Parameters:
        - page (optional, default: 1): Page number
        - limit (optional, default: 10): Number of students per page
        - name (optional): Search by student name (case-insensitive)
    """
    page = int(request.args.get('page', 1))
    limit = int(request.args.get('limit', 10))
    search_name = request.args.get('name', '').lower()

    filtered_students = [
        s for s in students
        if search_name in s['name'].lower() or not search_name
    ]
    

    start = (page - 1) * limit
    end = start + limit
    paginated_students = filtered_students[start:end]
    
    logging.info(f"GET /students - Page: {page}, Limit: {limit}, Search: {search_name}")
    return jsonify({
        "students": paginated_students,
        "page": page,
        "limit": limit,
        "total": len(filtered_students)
    }), HTTPStatus.OK

@app.route('/students/<int:id>', methods=['GET'])
def get_student(id: int):
    """Retrieve a specific student by ID."""
    student = next((s for s in students if s["id"] == id), None)
    if not student:
        logging.warning(f"GET /students/{id} - Student not found")
        return jsonify({"error": "Student not found"}), HTTPStatus.NOT_FOUND
    
    logging.info(f"GET /students/{id} - Success")
    return jsonify(student), HTTPStatus.OK

@app.route('/students', methods=['POST'])
def create_student():
    """Create a new student."""
    data = request.get_json()
    is_valid, error_message = validate_student_data(data)
    if not is_valid:
        logging.warning(f"POST /students - Invalid data: {error_message}")
        return jsonify({"error": error_message}), HTTPStatus.BAD_REQUEST
    

    if any(s['email'] == data['email'] for s in students):
        logging.warning(f"POST /students - Duplicate email: {data['email']}")
        return jsonify({"error": "Email already exists"}), HTTPStatus.BAD_REQUEST
    
    new_id = max(s["id"] for s in students) + 1 if students else 1
    new_student = {
        "id": new_id,
        "name": data["name"].strip(),
        "email": data["email"].strip(),
        "age": data["age"],
        "gender": data["gender"].lower()
    }
    students.append(new_student)
    logging.info(f"POST /students - Created student ID: {new_id}")
    return jsonify(new_student), HTTPStatus.CREATED

@app.route('/students/<int:id>', methods=['PUT'])
def update_student(id: int):
    """Update an existing student."""
    student = next((s for s in students if s["id"] == id), None)
    if not student:
        logging.warning(f"PUT /students/{id} - Student not found")
        return jsonify({"error": "Student not found"}), HTTPStatus.NOT_FOUND
    
    data = request.get_json()
    is_valid, error_message = validate_student_data(data)
    if not is_valid:
        logging.warning(f"PUT /students/{id} - Invalid data: {error_message}")
        return jsonify({"error": error_message}), HTTPStatus.BAD_REQUEST
    
    if any(s['email'] == data['email'] and s['id'] != id for s in students):
        logging.warning(f"PUT /students/{id} - Duplicate email: {data['email']}")
        return jsonify({"error": "Email already exists"}), HTTPStatus.BAD_REQUEST
    
    student.update({
        "name": data["name"].strip(),
        "email": data["email"].strip(),
        "age": data["age"],
        "gender": data["gender"].lower()
    })
    logging.info(f"PUT /students/{id} - Updated student")
    return jsonify(student), HTTPStatus.OK

@app.route('/students/<int:id>', methods=['DELETE'])
def delete_student(id: int):
    """Delete a student."""
    global students
    student = next((s for s in students if s["id"] == id), None)
    if not student:
        logging.warning(f"DELETE /students/{id} - Student not found")
        return jsonify({"error": "Student not found"}), HTTPStatus.NOT_FOUND
    
    students = [s for s in students if s["id"] != id]
    logging.info(f"DELETE /students/{id} - Deleted student")
    return jsonify(student), HTTPStatus.OK

if __name__ == '__main__':
    app.run(debug=True, port=5001)