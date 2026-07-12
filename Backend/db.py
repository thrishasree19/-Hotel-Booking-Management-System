import os
from pymongo import MongoClient

# Use environment variable MONGODB_URI if present (e.g., MongoDB Atlas connection string),
# otherwise fallback to local mongodb
MONGO_URI = os.getenv("MONGODB_URI", "mongodb://localhost:27017/")
DB_NAME = os.getenv("MONGODB_DB_NAME", "hotel_booking_db")

client = MongoClient(MONGO_URI)
db = client[DB_NAME]

# Collections
hotels_collection = db["hotels"]
rooms_collection = db["rooms"]
customers_collection = db["customers"]
bookings_collection = db["bookings"]
payments_collection = db["payments"]
