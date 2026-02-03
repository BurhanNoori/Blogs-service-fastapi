from core import MONGO_URL
from pymongo import MongoClient

client = MongoClient(MONGO_URL)

# db

db = client.blogs

#collection

posts = db.posts