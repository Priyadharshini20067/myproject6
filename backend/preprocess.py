import pandas as pd
from sklearn.preprocessing import LabelEncoder
import joblib

# Load dataset
df = pd.read_csv("../dataset/travel.csv")

print("Original Shape:", df.shape)

# Remove duplicates
df = df.drop_duplicates()

# Fill missing values
df["Preferences"] = df["Preferences"].fillna("Unknown")
df["Gender"] = df["Gender"].fillna("Unknown")
df["ReviewText"] = df["ReviewText"].fillna("")
df["Sentiment"] = df["Sentiment"].fillna("Neutral")

# Convert VisitDate
df["VisitDate"] = pd.to_datetime(df["VisitDate"], errors="coerce")
df["Month"] = df["VisitDate"].dt.month

# Encode categorical columns
encoders = {}

for col in ["Gender", "Preferences", "State", "Type", "Place", "Sentiment"]:
    le = LabelEncoder()
    df[col] = le.fit_transform(df[col].astype(str))
    encoders[col] = le

# Save cleaned dataset
df.to_csv("../dataset/cleaned_travel.csv", index=False)

# Save encoders
joblib.dump(encoders, "../model/encoders.pkl")

print("Preprocessing Completed!")
print("Cleaned Shape:", df.shape)