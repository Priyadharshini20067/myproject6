from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from pymongo import MongoClient
from datetime import datetime
import pandas as pd
import numpy as np
import joblib
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)

# ---------------- DATABASE ----------------
client = MongoClient("mongodb://localhost:27017/")
db = client["travelDB"]
users = db["users"]
history = db["recommendations"]
reviews = db["review"]

# ---------------- LOAD MODELS ----------------
model = joblib.load("../model/recommender.pkl")
encoders = joblib.load("../model/encoders.pkl")

df_raw = pd.read_csv("../dataset/travel.csv")
df_raw = df_raw.drop_duplicates(subset=["Place"]).reset_index(drop=True)
# Get all unique types from dataset
ALL_TYPES = df_raw["Type"].dropna().unique().tolist()

# Normalize types
NORMALIZED_TYPES = [t.lower() for t in ALL_TYPES]

# NLP text column
df_raw["text"] = (
    df_raw["Place"].astype(str) + " " +
    df_raw["State"].astype(str) + " " +
    df_raw["Type"].astype(str) + " " +
    df_raw["BestTimeToVisit"].astype(str) +
    " beach mountains temple city wildlife desert backwaters nature adventure spiritual"
).str.lower()

vectorizer = TfidfVectorizer(stop_words="english")
X = vectorizer.fit_transform(df_raw["text"])
import re

NEGATIVE_WORDS = ["not", "no", "don't", "do not", "never", "hate", "dislike"]

def detect_negative(query):
    query = query.lower()
    remove_types = []

    for t in NORMALIZED_TYPES:
        for neg in NEGATIVE_WORDS:
            pattern = rf"{neg}.*?{t}|{t}.*?{neg}"

            if re.search(pattern, query):
                remove_types.append(t)

        # ALSO handle partial match (important!)
        for word in t.split():
            for neg in NEGATIVE_WORDS:
                pattern = rf"{neg}.*?{word}|{word}.*?{neg}"

                if re.search(pattern, query):
                    remove_types.append(t)

    return list(set(remove_types))

def detect_budget(query):
    query = query.lower()

    if any(word in query for word in [
        "cheap", "low budget", "budget", "affordable", "economy"
    ]):
        return "low"

    if any(word in query for word in [
        "luxury", "expensive", "high budget", "premium"
    ]):
        return "high"

    if any(word in query for word in [
        "medium", "mid range", "moderate"
    ]):
        return "medium"

    return ""
# ---------------- MODELS ----------------
class RegisterUser(BaseModel):
    name: str
    email: str
    password: str

class LoginUser(BaseModel):
    email: str
    password: str

class UserInput(BaseModel):
    email: str
    gender: str
    adults: int
    children: int
    preference: str
    state: str
    month: int
    rating: int = 4
    experience: int = 4
    sentiment: str = "Positive"
    budget: str = ""

class NLPInput(BaseModel):
    email: str
    query: str
    state: str = ""
    budget: str = ""

class Review(BaseModel):
    name: str
    email: str
    preferences: str
    gender: str
    numberOfAdults: int
    numberOfChildren: int
    visitDate: str
    experience: str
    rating: int
    place: str
    state: str

# ---------------- AUTH ----------------
@app.post('/register')
def register(user: RegisterUser):
    if users.find_one({'email': user.email}):
        raise HTTPException(status_code=400, detail='Email already exists')
    users.insert_one({**user.dict(), 'createdAt': datetime.now()})
    return {'message': 'Registered Successfully'}

@app.post('/login')
def login(data: LoginUser):
    user = users.find_one({'email': data.email, 'password': data.password})
    if not user:
        raise HTTPException(status_code=401, detail='Invalid Login')
    user['_id'] = str(user['_id'])
    return {'message': 'Login Success', 'user': user}

# ---------------- ML RECOMMEND ----------------
@app.post('/recommend')
def recommend(data: UserInput):

    # ✅ VALIDATION
    if data.adults == 0 and data.children > 0:
        raise HTTPException(status_code=400, detail="Children are not allowed to go alone")

    if data.adults == 0 and data.children == 0:
        raise HTTPException(status_code=400, detail="Fill the count")

    gender_val = 'Female' if data.gender == 'Both' else data.gender
    gender = encoders['Gender'].transform([gender_val])[0]
    pref = encoders['Preferences'].transform([data.preference])[0]
    sent = encoders['Sentiment'].transform([data.sentiment])[0]

    features = np.array([[gender, data.adults, data.children, pref,
                          data.month, data.rating, data.experience, sent]])

    probs = model.predict_proba(features)[0]
    top_indices = np.argsort(probs)[::-1]

    results = []
    seen = set()

    for idx in top_indices:
        place_name = encoders['Place'].inverse_transform([idx])[0]

        if place_name in seen:
            continue

        row = df_raw[df_raw['Place'] == place_name].iloc[0]
        # ✅ Budget filter
        if data.budget and row.get("Budget", "").lower() != data.budget.lower():
            continue

        if data.state and row['State'].lower() != data.state.lower():
            continue

        score = round(float(probs[idx]) * 100, 2)

        seen.add(place_name)

        import urllib.parse

        image_name = place_name.strip().lower().replace(" ", "_")
        image_name = urllib.parse.quote(image_name)

        results.append({
            'place': place_name,
            'state': row['State'],
            'type': row['Type'],
            'best_time': row['BestTimeToVisit'],
            'budget': row.get("Budget", ""),     
            'score': score,
            'image': f"/images/{image_name}.jpg"
        })
        if len(results) == 5:
            break

    history.insert_one({
        'email': data.email,
        'mode': 'Classic ML',
        'preference': data.preference,
        'state': data.state,
        'date': datetime.now(),
        'results': results
    })

    return {'recommendations': results}

# ---------------- NLP RECOMMEND ----------------
@app.post('/recommend-nlp')
def recommend_nlp(data: NLPInput):
    auto_budget = detect_budget(data.query)

# Priority: user dropdown > NLP detection
    final_budget = data.budget if data.budget else auto_budget

    remove_types = detect_negative(data.query)

    query = (data.query + " " + data.state).lower().strip()
    if not query:
        return {'recommendations': []}

    q_vec = vectorizer.transform([query])
    similarities = cosine_similarity(q_vec, X).flatten()
    top_indices = similarities.argsort()[::-1]

    results = []
    seen = set()

    for idx in top_indices:
        row = df_raw.iloc[idx]
        place = row['Place']
        # ✅ State filter
        if data.state and row['State'].lower() != data.state.lower():
            continue

# ✅ Budget filter
        budget_value = str(row.get("Budget", "")).lower()

        if final_budget and budget_value != final_budget:
            continue

        if place in seen:
            continue

        score = round(float(similarities[idx]) * 100, 2)

        if score <= 0:
            continue
        place_type = row['Type'].lower()
        if place_type in remove_types:
            continue
        if any(rt in place_type for rt in remove_types):
            continue
        seen.add(place)

        import urllib.parse

        image_name = place.strip().lower().replace(" ", "_")
        image_name = urllib.parse.quote(image_name)

        results.append({
            'place': place,
            'state': row['State'],
            'type': row['Type'],
            'best_time': row['BestTimeToVisit'],
            'budget': row.get("Budget", ""),
            'score': score,
            'image': f"/images/{image_name}.jpg"
        })

        if len(results) == 5:
            break

    history.insert_one({
        'email': data.email,
        'mode': 'Real NLP',
        'query': data.query,
        'state': data.state,
        'date': datetime.now(),
        'results': results
    })

    return {'recommendations': results}

# ---------------- HISTORY ----------------
@app.get('/history/{email}')
def get_history(email: str):
    return {'history': list(history.find({'email': email}, {'_id': 0}))}

# ---------------- REVIEW ----------------
@app.post('/review')
def save_review(data: Review):
    reviews.insert_one(data.dict())
    return {'message': 'Review Saved Successfully'}