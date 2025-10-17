# backend for blood
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from pymongo import MongoClient
import os

app = FastAPI()

# CORS - allow your React dev server
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# --- MongoDB connection ---
MONGO_URI = os.getenv("MONGO_URI", "mongodb+srv://Eapen:24614784@cluster0.dkkyyti.mongodb.net/")
client = MongoClient(MONGO_URI)
db = client["bloodDB"]
donors = db["donors"]
acceptors = db["acceptors"]

# --- API routes ---

@app.post("/add_donor")
async def add_donor(request: Request):
    data = await request.json()
    donor = {
        "did": data.get("did"),
        "name": data.get("name"),
        "age": data.get("age"),
        "blood_group": data.get("blood_group"),
        "location": data.get("location"),
    }
    donors.insert_one(donor)

    results = list(
        acceptors.find(
            {"$or": [{"required_blood": donor["blood_group"]}, {"required_blood": "AB+"}]},
            {"_id": 0},
        )
    )

    return {"message": "Donor added successfully!", "matches": results}


@app.post("/add_acceptor")
async def add_acceptor(request: Request):
    data = await request.json()
    acceptor = {
        "aid": data.get("aid"),
        "name": data.get("name"),
        "age": data.get("age"),
        "required_blood": data.get("required_blood"),
        "location": data.get("location"),
    }
    acceptors.insert_one(acceptor)

    results = list(
        donors.find(
            {"$or": [{"blood_group": acceptor["required_blood"]}, {"blood_group": "O+"}]},
            {"_id": 0},
        )
    )

    return {"message": "Acceptor added successfully!", "matches": results}


# 🏠 Root route
@app.get("/")
def home():
    return {"message": "🩸 Blood Donor System working successfully!"}
