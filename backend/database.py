from pymongo import MongoClient

client = MongoClient("mongodb://localhost:27017/")
db = client["travelDB"]

users = db["users"]
recommendations = db["recommendations"]