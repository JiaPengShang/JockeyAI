import pandas as pd
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.naive_bayes import MultinomialNB
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report, accuracy_score
import pickle
import json
import re
from config import FOOD_CATEGORIES


def quantity_in_grams(quantity, default=100.0):
    """Return a quantity in grams.

    Accepts numbers and strings such as "200g", "150 grams" or "1.5 kg".
    Anything else (e.g. "1 cup") falls back to a 100 g serving.
    """
    if isinstance(quantity, (int, float)):
        return float(quantity)
    match = re.search(r"(\d+(?:\.\d+)?)\s*(kg|kilograms?|g|grams?)\b", str(quantity), re.IGNORECASE)
    if not match:
        return default
    value = float(match.group(1))
    return value * 1000 if match.group(2).lower().startswith("k") else value

class FoodClassifier:
    def __init__(self):
        self.vectorizer = TfidfVectorizer(max_features=1000, stop_words=None)
        self.classifier = RandomForestClassifier(n_estimators=100, random_state=42)
        self.categories = list(FOOD_CATEGORIES.keys())
        self.model_trained = False
    
    def prepare_training_data(self):
        """Prepare training data"""
        training_data = []
        training_labels = []
        
        # Add training data for each category
        for category, foods in FOOD_CATEGORIES.items():
            for food in foods:
                training_data.append(food)
                training_labels.append(category)
        
        # Add some additional training data
        additional_data = {
            "Protein": ["chicken breast", "beef steak", "salmon", "tuna", "shrimp", "crab", "shellfish", "lean meat", "turkey"],
            "Carbohydrates": ["white rice", "brown rice", "pasta", "bread", "bun", "dumpling", "noodles", "porridge", "corn porridge"],
            "Fat": ["peanut oil", "canola oil", "sesame oil", "lard", "mutton fat", "duck fat", "goose fat"],
            "Vitamins": ["apple", "banana", "grape", "strawberry", "blueberry", "kiwi", "mango", "pineapple"],
            "Minerals": ["calcium tablet", "iron tablet", "zinc tablet", "magnesium tablet", "potassium tablet", "sodium tablet", "phosphorus tablet"],
            "Fiber": ["oatmeal", "buckwheat", "quinoa", "millet", "black rice", "purple rice", "barley"]
        }
        
        for category, foods in additional_data.items():
            for food in foods:
                training_data.append(food)
                training_labels.append(category)
        
        return training_data, training_labels
    
    def train_model(self):
        """Train classification model"""
        print("Preparing training data...")
        training_data, training_labels = self.prepare_training_data()
        
        print("Vectorizing text...")
        X = self.vectorizer.fit_transform(training_data)
        
        print("Training model...")
        self.classifier.fit(X, training_labels)
        
        # Evaluate model
        y_pred = self.classifier.predict(X)
        accuracy = accuracy_score(training_labels, y_pred)
        print(f"Model training completed, accuracy: {accuracy:.2f}")
        
        self.model_trained = True
        
        # Save model
        self.save_model()
    
    def classify_food(self, food_name):
        """Classify a single food"""
        if not self.model_trained:
            self.train_model()
        
        # Vectorize input
        X = self.vectorizer.transform([food_name])
        
        # Predict
        prediction = self.classifier.predict(X)[0]
        probabilities = self.classifier.predict_proba(X)[0]
        
        # Get confidence
        confidence = max(probabilities)
        
        return {
            "food_name": food_name,
            "category": prediction,
            "confidence": confidence,
            "probabilities": dict(zip(self.categories, probabilities))
        }
    
    def classify_multiple_foods(self, food_list):
        """Classify multiple foods"""
        results = []
        for food in food_list:
            result = self.classify_food(food)
            results.append(result)
        return results
    
    def save_model(self):
        """Save model"""
        model_data = {
            "vectorizer": self.vectorizer,
            "classifier": self.classifier,
            "categories": self.categories
        }
        with open("food_classifier_model.pkl", "wb") as f:
            pickle.dump(model_data, f)
        print("Model saved")
    
    def load_model(self):
        """Load model"""
        try:
            with open("food_classifier_model.pkl", "rb") as f:
                model_data = pickle.load(f)
            
            self.vectorizer = model_data["vectorizer"]
            self.classifier = model_data["classifier"]
            self.categories = model_data["categories"]
            self.model_trained = True
            print("Model loaded successfully")
            return True
        except FileNotFoundError:
            print("Model file not found, will retrain")
            return False
    
    def get_nutrition_info(self, food_name, quantity=100):
        """Get nutrition information for food (simulated data)"""
        nutrition_database = {
            "chicken": {"calories": 165, "protein": 31, "carbs": 0, "fat": 3.6, "fiber": 0},
            "beef": {"calories": 250, "protein": 26, "carbs": 0, "fat": 15, "fiber": 0},
            "fish": {"calories": 120, "protein": 22, "carbs": 0, "fat": 4, "fiber": 0},
            "egg": {"calories": 155, "protein": 13, "carbs": 1.1, "fat": 11, "fiber": 0},
            "rice": {"calories": 130, "protein": 2.7, "carbs": 28, "fat": 0.3, "fiber": 0.4},
            "bread": {"calories": 265, "protein": 9, "carbs": 49, "fat": 3.2, "fiber": 2.7},
            "milk": {"calories": 42, "protein": 3.4, "carbs": 5, "fat": 1, "fiber": 0},
            "apple": {"calories": 52, "protein": 0.3, "carbs": 14, "fat": 0.2, "fiber": 2.4},
            "banana": {"calories": 89, "protein": 1.1, "carbs": 23, "fat": 0.3, "fiber": 2.6},
            "carrot": {"calories": 41, "protein": 0.9, "carbs": 10, "fat": 0.2, "fiber": 2.8}
        }
        
        # Find best matching food
        best_match = None
        best_score = 0
        
        name = str(food_name).lower()
        for food in nutrition_database.keys():
            if name in food or food in name:
                score = len(set(name) & set(food)) / len(set(name) | set(food))
                if score > best_score:
                    best_score = score
                    best_match = food
        
        if best_match and best_score > 0.3:
            nutrition = nutrition_database[best_match].copy()
            # Adjust nutrition values based on quantity
            ratio = quantity_in_grams(quantity) / 100
            for key in nutrition:
                nutrition[key] = round(nutrition[key] * ratio, 2)
            return nutrition
        else:
            # Return default nutrition information
            return {
                "calories": 100,
                "protein": 5,
                "carbs": 15,
                "fat": 3,
                "fiber": 2
            }
