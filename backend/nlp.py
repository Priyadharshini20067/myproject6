import pandas as pd
import nltk
import re
from sklearn.feature_extraction.text import TfidfVectorizer
import joblib

nltk.download('stopwords')
from nltk.corpus import stopwords

df = pd.read_csv("../dataset/cleaned_travel.csv")

def clean_text(text):
    text = text.lower()
    text = re.sub(r'[^a-zA-Z ]', '', str(text))
    words = text.split()
    words = [w for w in words if w not in stopwords.words("english")]
    return " ".join(words)

df["CleanReview"] = df["ReviewText"].apply(clean_text)

tfidf = TfidfVectorizer(max_features=100)
X_text = tfidf.fit_transform(df["CleanReview"])

joblib.dump(tfidf, "../model/tfidf.pkl")

print("NLP Completed!")