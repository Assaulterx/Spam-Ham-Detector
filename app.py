from flask import Flask, request, jsonify
from flask_cors import CORS
import pickle
import os

app = Flask(__name__)
CORS(app)

# Get the directory of this script
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# Load trained model and vectorizer
model_path = os.path.join(BASE_DIR, 'spam_model.pkl')
vectorizer_path = os.path.join(BASE_DIR, 'tfidf_vectorizer.pkl')

try:
    model = pickle.load(open(model_path, 'rb'))
    vectorizer = pickle.load(open(vectorizer_path, 'rb'))
    print("✅ Model and vectorizer loaded successfully")
except FileNotFoundError as e:
    print(f"❌ Error: {e}")
    print("Run train.py first to generate model files")

@app.route('/predict', methods=['POST'])
def predict():
    """
    Single message prediction
    Request: {"message": "Your SMS text"}
    Response: {"isSpam": bool, "confidence": float, "message": str}
    """
    try:
        data = request.json
        message = data.get('message', '').strip()
        
        if not message:
            return jsonify({'error': 'No message provided'}), 400
        
        if len(message) < 5:
            return jsonify({'error': 'Message too short'}), 400
        
        # Vectorize message
        X = vectorizer.transform([message])
        
        # Get prediction
        prediction = model.predict(X)[0]
        probability = model.predict_proba(X)[0]
        
        # Extract confidence for predicted class
        confidence = float(max(probability) * 100)
        
        return jsonify({
            'isSpam': bool(prediction == 1),
            'confidence': confidence,
            'message': message[:50]
        })
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/predict-batch', methods=['POST'])
def predict_batch():
    """
    Batch message prediction
    Request: {"messages": ["msg1", "msg2", ...]}
    Response: {"results": [{"message": "msg1", "isSpam": bool, "confidence": float}, ...]}
    """
    try:
        data = request.json
        messages = data.get('messages', [])
        
        if not messages or not isinstance(messages, list):
            return jsonify({'error': 'Invalid messages format'}), 400
        
        if len(messages) > 1000:
            return jsonify({'error': 'Maximum 1000 messages allowed'}), 400
        
        results = []
        
        for message in messages:
            message = str(message).strip()
            
            if len(message) < 5:
                results.append({
                    'message': message,
                    'isSpam': False,
                    'confidence': 0,
                    'error': 'Message too short'
                })
                continue
            
            try:
                X = vectorizer.transform([message])
                prediction = model.predict(X)[0]
                probability = model.predict_proba(X)[0]
                confidence = float(max(probability) * 100)
                
                results.append({
                    'message': message,
                    'isSpam': bool(prediction == 1),
                    'confidence': confidence
                })
            except Exception as e:
                results.append({
                    'message': message,
                    'isSpam': False,
                    'confidence': 0,
                    'error': str(e)
                })
        
        return jsonify({'results': results})
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/health', methods=['GET'])
def health():
    """Health check endpoint"""
    return jsonify({'status': 'ok', 'message': 'Server is running'}), 200

@app.route('/stats', methods=['GET'])
def stats():
    """Get model statistics"""
    return jsonify({
        'status': 'ok',
        'model': 'Logistic Regression',
        'vectorizer': 'TF-IDF',
        'features': 3000,
        'accuracy': '98.38%'
    }), 200

if __name__ == '__main__':
    print("\n🚀 Starting SMS Spam Detector Backend (Enhanced)")
    print("📍 Server running at: http://localhost:5000")
    print("🌐 CORS enabled for frontend requests")
    print("✨ Features: Single predictions + Batch processing\n")
    app.run(debug=True, port=5000)
