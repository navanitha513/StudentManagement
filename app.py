from flask import Flask, request, jsonify
from pymongo import MongoClient
from bson import ObjectId
from dotenv import load_dotenv
import os

load_dotenv()

app = Flask(__name__)

client = MongoClient(os.getenv("MONGODB_URI"))
db = client[os.getenv("DB_NAME")]

students = db["students"]


@app.route("/")
def home():
    return "Student Management API is running"


# CREATE - Add student
@app.route("/students", methods=["POST"])
def add_student():
    data = request.get_json()

    student = {
        "name": data["name"],
        "email": data["email"],
        "department": data["department"]
    }

    students.insert_one(student)

    return jsonify({"message": "Student added successfully"}), 201


# READ - Get all students
@app.route("/students", methods=["GET"])
def get_students():
    result = []

    for student in students.find():
        student["_id"] = str(student["_id"])
        result.append(student)

    return jsonify(result)


# READ - Get one student
@app.route("/students/<id>", methods=["GET"])
def get_student(id):
    if not ObjectId.is_valid(id):
        return jsonify({"error": "Invalid ID"}), 400

    student = students.find_one({"_id": ObjectId(id)})

    if student:
        student["_id"] = str(student["_id"])
        return jsonify(student)

    return jsonify({"error": "Student not found"}), 404


# UPDATE - Update student
@app.route("/students/<id>", methods=["PUT"])
def update_student(id):
    if not ObjectId.is_valid(id):
        return jsonify({"error": "Invalid ID"}), 400

    data = request.get_json()

    result = students.update_one(
        {"_id": ObjectId(id)},
        {"$set": data}
    )

    if result.matched_count == 0:
        return jsonify({"error": "Student not found"}), 404

    return jsonify({"message": "Student updated successfully"})


# DELETE - Delete student
@app.route("/students/<id>", methods=["DELETE"])
def delete_student(id):
    if not ObjectId.is_valid(id):
        return jsonify({"error": "Invalid ID"}), 400

    result = students.delete_one({"_id": ObjectId(id)})

    if result.deleted_count == 0:
        return jsonify({"error": "Student not found"}), 404

    return jsonify({"message": "Student deleted successfully"})


if __name__ == "__main__":
    app.run(debug=True)