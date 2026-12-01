"""
Train SpamGuard AI using the UCI SMS Spam Collection.
The dataset is downloaded automatically the first time this script runs.
"""
import os
import io
import zipfile
import urllib.request
import pandas as pd
import joblib

from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.naive_bayes import MultinomialNB
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix

ROOT = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(ROOT, "dataset")
MODEL_DIR = os.path.join(ROOT, "model")
DATA_FILE = os.path.join(DATA_DIR, "SMSSpamCollection")
MODEL_FILE = os.path.join(MODEL_DIR, "spam_model.joblib")
DATA_URL = "https://archive.ics.uci.edu/static/public/228/sms+spam+collection.zip"

def get_dataset():
    os.makedirs(DATA_DIR, exist_ok=True)
    if os.path.exists(DATA_FILE):
        print(f"Dataset found: {DATA_FILE}")
        return
    print("Downloading UCI SMS Spam Collection dataset...")
    try:
        request = urllib.request.Request(DATA_URL, headers={"User-Agent": "SpamGuardAI/1.0"})
        with urllib.request.urlopen(request, timeout=45) as response:
            content = response.read()
        with zipfile.ZipFile(io.BytesIO(content)) as archive:
            member = next((name for name in archive.namelist()
                           if name.endswith("SMSSpamCollection")), None)
            if not member:
                raise FileNotFoundError("SMSSpamCollection was not found in the dataset ZIP.")
            with archive.open(member) as source, open(DATA_FILE, "wb") as target:
                target.write(source.read())
        print("Dataset downloaded successfully.")
    except Exception as exc:
        raise RuntimeError(
            "Could not download the dataset. Check your internet connection, then run "
            "python train_model.py again. Details: " + str(exc)
        )

def main():
    get_dataset()
    os.makedirs(MODEL_DIR, exist_ok=True)

    data = pd.read_csv(DATA_FILE, sep="\t", header=None,
                       names=["label", "message"], encoding="utf-8")
    data = data.dropna()
    data["label"] = data["label"].str.lower().str.strip()
    data = data[data["label"].isin(["ham", "spam"])]
    data["message"] = data["message"].astype(str).str.strip()
    data = data[data["message"] != ""]

    print(f"\nDataset loaded: {len(data):,} messages")
    print("Class distribution:")
    print(data["label"].value_counts().to_string())

    X_train, X_test, y_train, y_test = train_test_split(
        data["message"], data["label"], test_size=0.20,
        random_state=42, stratify=data["label"]
    )

    pipeline = Pipeline([
        ("tfidf", TfidfVectorizer(
            lowercase=True, strip_accents="unicode",
            stop_words="english", ngram_range=(1, 2),
            min_df=2, sublinear_tf=True
        )),
        ("classifier", MultinomialNB(alpha=0.5))
    ])

    print("\nTraining TF-IDF + Multinomial Naive Bayes...")
    pipeline.fit(X_train, y_train)
    predictions = pipeline.predict(X_test)

    accuracy = accuracy_score(y_test, predictions)
    print(f"\nTest accuracy: {accuracy * 100:.2f}%")
    print("\nClassification report:")
    print(classification_report(y_test, predictions, digits=4))
    print("Confusion matrix [ham, spam]:")
    print(confusion_matrix(y_test, predictions, labels=["ham", "spam"]))

    joblib.dump(pipeline, MODEL_FILE)
    print(f"\nModel saved successfully: {MODEL_FILE}")
    print("You can now start the website with: python app.py")

if __name__ == "__main__":
    main()
