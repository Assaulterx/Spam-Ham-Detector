import pandas as pd
import pickle
import os
from sklearn.model_selection import train_test_split
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, classification_report

# Get the directory of this script
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_PATH = os.path.join(BASE_DIR, '../data/mail_data.csv')

print("🔄 Training SMS Spam Detection Model...")
print("=" * 50)

# Load your dataset
try:
    df = pd.read_csv(DATA_PATH)
    df.columns = ['Category', 'Message']
    print(f"✅ Loaded {len(df)} SMS messages from mail_data.csv")
except FileNotFoundError:
    print(f"❌ Error: Could not find mail_data.csv at {DATA_PATH}")
    print("   Make sure mail_data.csv is in the data/ folder")
    exit(1)

# Prepare data
X = df['Message']
y = df['Category'].map({'ham': 0, 'spam': 1})

print(f"   - Ham (legitimate): {(y == 0).sum()}")
print(f"   - Spam: {(y == 1).sum()}")

# Create TF-IDF Vectorizer
print("\n🔄 Creating TF-IDF Vectorizer...")
vectorizer = TfidfVectorizer(
    max_features=3000,
    stop_words='english',
    lowercase=True,
    ngram_range=(1, 2)
)
X_tfidf = vectorizer.fit_transform(X)
print(f"✅ Vectorizer created with {X_tfidf.shape[1]} features")

# Split data
X_train, X_test, y_train, y_test = train_test_split(
    X_tfidf, y, test_size=0.2, random_state=42, stratify=y
)
print(f"\n📊 Data Split:")
print(f"   - Training set: {X_train.shape[0]} messages")
print(f"   - Test set: {X_test.shape[0]} messages")

# Train Logistic Regression model
print("\n🔄 Training Logistic Regression Model...")
model = LogisticRegression(random_state=42, max_iter=1000)
model.fit(X_train, y_train)
print("✅ Model training complete")

# Evaluate
y_pred = model.predict(X_test)
accuracy = accuracy_score(y_test, y_pred)
print(f"\n📈 Model Performance:")
print(f"   - Accuracy: {accuracy * 100:.2f}%")

print("\n📋 Classification Report:")
print(classification_report(y_test, y_pred, target_names=['Ham', 'Spam']))

# Save model and vectorizer
model_path = os.path.join(BASE_DIR, 'spam_model.pkl')
vectorizer_path = os.path.join(BASE_DIR, 'tfidf_vectorizer.pkl')

pickle.dump(model, open(model_path, 'wb'))
pickle.dump(vectorizer, open(vectorizer_path, 'wb'))

print("\n✅ Training Complete!")
print("=" * 50)
print(f"📁 Model saved: {model_path}")
print(f"📁 Vectorizer saved: {vectorizer_path}")
print("\n🚀 Now run: python app.py")
