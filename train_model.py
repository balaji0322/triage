from datasets import load_dataset
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
import pickle

print("Loading dataset from HuggingFace...")

# Load dataset
ds = load_dataset("sweatSmile/medical-symptom-triage")
data = ds["train"]

# Convert to DataFrame
df = pd.DataFrame(data)

# Combine instruction + input as training text
df["text"] = df["instruction"] + " " + df["input"]
df["label"] = df["output"]

print("Vectorizing text...")

# Vectorizer
vectorizer = TfidfVectorizer(
    max_features=5000,
    stop_words="english"
)

X = vectorizer.fit_transform(df["text"])
y = df["label"]

print("Training model...")

# Simple, stable model
model = LogisticRegression(max_iter=1000)
model.fit(X, y)

print("Saving model...")

# Save model + vectorizer
with open("model.pkl", "wb") as f:
    pickle.dump((model, vectorizer), f)

print("Training completed. model.pkl created.")
