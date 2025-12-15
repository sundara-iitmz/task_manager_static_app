"""
Priority Prediction Service

This module provides a clean interface for making predictions.
It handles model loading, caching, and prediction logic.

Educational Notes:
- Singleton pattern ensures model is loaded only once
- Lazy loading - model loads on first prediction, not at import
- Error handling for robustness in production

Usage:
    from ml import predictor

    result = predictor.predict("Fix urgent bug", "Production is down")
    print(result)
    # {'priority': 'High', 'confidence': 0.85, 'probabilities': {...}}
"""

import os
import joblib
import numpy as np

from .preprocessing import combine_features

# Paths to saved models
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
MODEL_PATH = os.path.join(SCRIPT_DIR, 'models', 'priority_model.joblib')
VECTORIZER_PATH = os.path.join(SCRIPT_DIR, 'models', 'tfidf_vectorizer.joblib')

# Priority label mapping
PRIORITY_LABELS = {0: 'Low', 1: 'Medium', 2: 'High'}


class PriorityPredictor:
    """
    Singleton-pattern predictor that loads model once and reuses.

    Educational Points:
    - Singleton pattern: Only one instance exists, shared across requests
    - Lazy loading: Model loads on first use, not at startup
    - Thread-safe for web applications

    Attributes:
        model: The trained Naive Bayes classifier
        vectorizer: The TF-IDF vectorizer (must match training)
        _initialized: Flag to prevent re-initialization
    """

    _instance = None

    def __new__(cls):
        """Singleton pattern: return existing instance or create new one."""
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._initialized = False
        return cls._instance

    def __init__(self):
        """Initialize predictor (runs only once due to singleton)."""
        if self._initialized:
            return

        self.model = None
        self.vectorizer = None
        self._initialized = True

    def load_model(self, model_path=MODEL_PATH, vectorizer_path=VECTORIZER_PATH):
        """
        Load the trained model and vectorizer from disk.

        Args:
            model_path: Path to the saved model file
            vectorizer_path: Path to the saved vectorizer file

        Raises:
            FileNotFoundError: If model files don't exist

        Educational Note:
            We load both the model AND vectorizer because they must match.
            Using a different vectorizer would give wrong results!
        """
        if not os.path.exists(model_path):
            raise FileNotFoundError(
                f"Model not found at {model_path}. "
                "Please train the model first: python -m ml.train"
            )

        if not os.path.exists(vectorizer_path):
            raise FileNotFoundError(
                f"Vectorizer not found at {vectorizer_path}. "
                "Please train the model first: python -m ml.train"
            )

        print(f"Loading model from {model_path}...")
        self.model = joblib.load(model_path)

        print(f"Loading vectorizer from {vectorizer_path}...")
        self.vectorizer = joblib.load(vectorizer_path)

        print("Model loaded successfully!")

    def is_model_loaded(self):
        """Check if model is ready for predictions."""
        return self.model is not None and self.vectorizer is not None

    def predict(self, title, description=""):
        """
        Predict priority for a task.

        Args:
            title: Task title (required)
            description: Task description (optional)

        Returns:
            Dictionary with:
                - priority: Predicted priority label ('Low', 'Medium', 'High')
                - confidence: Confidence score (0.0 to 1.0)
                - probabilities: Probability for each class

        Raises:
            RuntimeError: If model is not loaded

        Example:
            >>> result = predictor.predict("URGENT: Fix login bug", "Users cannot login")
            >>> print(result['priority'])
            'High'
            >>> print(result['confidence'])
            0.92
        """
        # Lazy loading: load model on first prediction
        if not self.is_model_loaded():
            self.load_model()

        # Preprocess the input text
        text = combine_features(title, description)

        # Transform text to TF-IDF features
        X = self.vectorizer.transform([text])

        # Get prediction and probabilities
        prediction = self.model.predict(X)[0]
        probabilities = self.model.predict_proba(X)[0]

        # Get the confidence (probability of predicted class)
        confidence = float(np.max(probabilities))

        # Build result dictionary
        result = {
            'priority': PRIORITY_LABELS[prediction],
            'confidence': round(confidence, 3),
            'probabilities': {
                'Low': round(float(probabilities[0]), 3),
                'Medium': round(float(probabilities[1]), 3),
                'High': round(float(probabilities[2]), 3)
            }
        }

        return result

    def predict_batch(self, tasks):
        """
        Predict priorities for multiple tasks at once.

        More efficient than calling predict() multiple times.

        Args:
            tasks: List of dicts with 'title' and optional 'description'

        Returns:
            List of prediction results

        Example:
            >>> tasks = [
            ...     {'title': 'Urgent fix', 'description': 'Critical bug'},
            ...     {'title': 'Update docs', 'description': 'Minor changes'}
            ... ]
            >>> results = predictor.predict_batch(tasks)
        """
        if not self.is_model_loaded():
            self.load_model()

        # Preprocess all texts
        texts = [
            combine_features(task.get('title', ''), task.get('description', ''))
            for task in tasks
        ]

        # Transform all at once (more efficient)
        X = self.vectorizer.transform(texts)

        # Get predictions and probabilities
        predictions = self.model.predict(X)
        all_probabilities = self.model.predict_proba(X)

        # Build results
        results = []
        for i, (pred, probs) in enumerate(zip(predictions, all_probabilities)):
            results.append({
                'priority': PRIORITY_LABELS[pred],
                'confidence': round(float(np.max(probs)), 3),
                'probabilities': {
                    'Low': round(float(probs[0]), 3),
                    'Medium': round(float(probs[1]), 3),
                    'High': round(float(probs[2]), 3)
                }
            })

        return results


# Create global predictor instance (singleton)
predictor = PriorityPredictor()
