import pandas as pd
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score

class NewsRiskMonitor:
    def __init__(self):
        # 1. Define the Machine Learning Pipeline
        self.pipeline = Pipeline([
            ('tfidf', TfidfVectorizer(stop_words='english', max_features=5000)),
            ('clf', LogisticRegression())
        ])
        
        # 2. Define Critical Keywords (The "Safety Net")
        # These are terms that should ALWAYS be High Risk, regardless of what the model thinks.
        self.CRITICAL_KEYWORDS = [
            'overflow', 'reservoir', 'displacement', 'evacuation', 
            'landslide', 'flood', 'extreme weather', 'dam failure'
        ]
        
    def train(self, labeled_data):
        """Trains the model on the historical Reddit data."""
        X = labeled_data['title']
        y = labeled_data['risk_label']
        
        # Split data to test accuracy
        X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
        
        print("   Training Model (Learning to spot crisis words)...")
        self.pipeline.fit(X_train, y_train)
        
        # Validate
        predictions = self.pipeline.predict(X_test)
        acc = accuracy_score(y_test, predictions)
        print(f"   Model Accuracy on History: {acc*100:.2f}%")
        
        return self.pipeline

    def predict_live_news(self, news_headlines):
        """
        Predicts risk using a Hybrid approach (AI + Heuristic Rules).
        """
        if not news_headlines:
            return pd.DataFrame()

        # 1. Get Base Predictions from AI
        predictions = self.pipeline.predict(news_headlines)
        probs = self.pipeline.predict_proba(news_headlines)
        
        results = []
        
        # 2. Apply Hybrid Logic
        for i, text in enumerate(news_headlines):
            # Default AI values
            ai_risk_score = probs[i][1]
            ai_label = "HIGH RISK" if predictions[i] == 1 else "NORMAL"
            
            # --- THE OVERRIDE LOGIC ---
            # Check if any critical keyword exists in the headline (case-insensitive)
            is_critical = any(word in text.lower() for word in self.CRITICAL_KEYWORDS)
            
            if is_critical:
                # Force High Risk if a disaster keyword is found
                final_label = "HIGH RISK"
                final_score = 0.999 # Force 99.9% confidence
                reason = "Critical Keyword Detected"
            else:
                # Otherwise, trust the AI
                final_label = ai_label
                final_score = ai_risk_score
                reason = "AI Assessment"

            results.append({
                'Headline': text,
                'Prediction': final_label,
                'Risk Score': f"{final_score*100:.1f}%",
                # Optional: You can add 'Method': reason if you want to debug later
            })
            
        return pd.DataFrame(results)