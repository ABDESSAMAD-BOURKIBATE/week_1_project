# Flask CRUD API

A RESTful API for managing student records built with Flask.

## Project Description
This project implements a Flask REST API with CRUD operations for managing student records. It includes pagination, search functionality, input validation, error handling, logging, and proper HTTP status codes.

## Setup Instructions

### Using uv
1. Install uv: `pip install uv`
2. Create virtual environment: `uv venv`
3. Activate virtual environment:
   - Windows: `.venv\Scripts\activate`
   - Unix/Linux/Mac: `source .venv/bin/activate`
4. Install dependencies: `uv pip install -r requirements.txt`

### Using pip
1. Create virtual environment: `python -m venv venv`
2. Activate virtual environment:
   - Windows: `venv\Scripts\activate`
   - Unix/Linux/Mac: `source venv/bin/activate`
3. Install dependencies: `pip install -r requirements.txt`

## Running the Application
1. Activate the virtual environment
2. Run the application: `python main.py`
3. The API will be available at `http://localhost:5001`

## Testing the API
Use the provided `test-api.rest` file with a REST client like VS Code REST Client extension or Postman. The file includes test cases for:
- GET all students with pagination
- GET all students with search
- GET specific student
- POST new student (valid and invalid cases)
- PUT update student (valid and invalid cases)
- DELETE student (existing and non-existent)

## API Endpoints

### GET /students
Retrieve all students with pagination and optional search
- Query Parameters:
  - page (optional, default: 1): Page number
  - limit (optional, default: 10): Number of students per page
  - name (optional): Search by student name (case-insensitive)
- Response:
  ```json
  {
      "students": [...],
      "page": 1,
      "limit": 10,
      "total": <total_count>
  }