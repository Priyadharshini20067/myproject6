 🌍 Travel Recommendation System

An intelligent travel recommendation system that suggests destinations based on user preferences using **Machine Learning** and Natural Language Processing (NLP).

---

🚀 Features

🔐 User Authentication

* User Signup & Login
* Stores user details securely in MongoDB

🎯 Smart Recommendations

* ML-based recommendation system (`/recommend`)
* Personalized suggestions based on:

  * Gender
  * Number of adults & children
  * Travel preference (Nature, Adventure, Spiritual, etc.)
  * Month of travel
  * State (NEW feature)

🧠 NLP-Based Recommendations

* Users can describe their dream trip in natural language
* Example: *"I want a peaceful hill station in Kerala"*
* Uses TF-IDF for intelligent matching (`/recommend-nlp`)

📍 State-Based Filtering (New)

* Users can select a state
* Results filtered for better personalization

🕓 History Page

* Displays past recommendations of logged-in user

⭐ Review System

* Users can submit:

  * Experience
  * Rating
* Stored in MongoDB

💡 Sentiment Analysis

* Detects user sentiment (Positive/Negative)
* Helps improve user experience insights

---

🛠️ Tech Stack

Frontend

* React.js
* CSS (Enhanced UI with cards & navbar)

Backend

* FastAPI (Python)

Machine Learning

* Scikit-learn
* TF-IDF Vectorization

 Database

* MongoDB

---

📂 Project Structure

```
travel-recommendation-system/
│
├── backend/
│   ├── main.py
│   ├── nlp.py
│   ├── model files
│   └── dataset (CSV)
│
├── frontend/
│   ├── src/
│   │   ├── App.js
│   │   ├── Components/
│   │   └── Pages/
│
├── images/
│   └── destination images
│
└── README.md
```

---

⚙️ Installation & Setup

🔹 Backend Setup

```bash
cd backend
pip install -r requirements.txt
uvicorn main:app --reload
```

Backend runs on:

```
http://127.0.0.1:8000
```

---

🔹 Frontend Setup

```bash
cd frontend
npm install
npm start
```

Frontend runs on:

```
http://localhost:3000
```

---

📊 API Endpoints

🔸 ML Recommendation

```
POST /recommend
```

 🔸 NLP Recommendation

```
POST /recommend-nlp
```

🔸 Save Review

```
POST /review
```

🔸 Get History

```
GET /history/{email}
```

---

🧪 Example Input

```json
{
  "email": "user@gmail.com",
  "gender": "Female",
  "adults": 2,
  "children": 1,
  "preference": "Nature",
  "state": "Kerala",
  "month": 5
}
```

---

📈 Dataset Features

* Place
* State
* Type
* Best Time to Visit
* Budget (Low / Medium / High)

---

🎯 Future Enhancements

* 🌐 Deploy to cloud (AWS / Render / Vercel)
* 📱 Mobile responsive UI
* 🤖 Chatbot integration
* 🗺️ Map-based recommendations
* 🔍 Advanced filtering (budget, weather)

---

🌱 SDG Goals Alignment

SDG 3: Good Health & Well-being

  * Detects emotional tone using sentiment analysis

SDG 9: Industry, Innovation & Infrastructure

  * Implements AI-powered recommendation system

---

