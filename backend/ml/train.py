"""
Task Priority Prediction Model Training Script

This script demonstrates the complete ML pipeline:
1. Load and preprocess data
2. Split into training/testing sets
3. Create TF-IDF features
4. Train Naive Bayes classifier
5. Evaluate model performance
6. Save model for production use

Educational Goals:
- Understand text vectorization (TF-IDF)
- Learn train/test splitting
- Interpret accuracy metrics
- Practice model serialization

Run this script to train the model:
    python -m ml.train
"""

import os
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.naive_bayes import MultinomialNB
from sklearn.metrics import classification_report, confusion_matrix, accuracy_score
import joblib

from .preprocessing import combine_features

# Constants
PRIORITY_LABELS = {0: 'Low', 1: 'Medium', 2: 'High'}
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_PATH = os.path.join(SCRIPT_DIR, 'data', 'training_data.csv')
MODEL_PATH = os.path.join(SCRIPT_DIR, 'models', 'priority_model.joblib')
VECTORIZER_PATH = os.path.join(SCRIPT_DIR, 'models', 'tfidf_vectorizer.joblib')


def load_data(filepath=DATA_PATH):
    """
    Step 1: Load training data from CSV.

    Args:
        filepath: Path to the CSV file

    Returns:
        pandas DataFrame with columns: title, description, priority

    Educational Note:
        CSV is a common format for ML datasets. pandas makes it easy to load and manipulate.
    """
    print(f"Loading data from {filepath}...")
    df = pd.read_csv(filepath)
    print(f"Loaded {len(df)} samples")
    return df


def prepare_features(df):
    """
    Step 2: Prepare features from raw data.

    Combines title and description into a single text feature.

    Args:
        df: DataFrame with 'title' and 'description' columns

    Returns:
        List of combined text features

    Educational Note:
        Feature engineering is crucial. We combine text fields and preprocess them.
    """
    print("Preparing features...")
    features = []
    for _, row in df.iterrows():
        combined = combine_features(row['title'], row['description'])
        features.append(combined)
    return features


def create_vectorizer(texts, max_features=1000):
    """
    Step 3: Create TF-IDF vectorizer and transform texts.

    TF-IDF (Term Frequency-Inverse Document Frequency):
    - TF: How often a word appears in a document
    - IDF: How rare a word is across all documents
    - Words that are frequent in a doc but rare overall get high scores

    Args:
        texts: List of preprocessed text strings
        max_features: Maximum number of features (vocabulary size)

    Returns:
        Tuple of (fitted vectorizer, transformed feature matrix)

    Educational Note:
        TF-IDF converts text to numbers that ML algorithms can process.
        max_features limits vocabulary to most important words.
    """
    print(f"Creating TF-IDF vectorizer (max_features={max_features})...")
    vectorizer = TfidfVectorizer(
        max_features=max_features,
        ngram_range=(1, 2),  # Use both single words and pairs
        stop_words='english'  # Remove common words like 'the', 'is', etc.
    )
    X = vectorizer.fit_transform(texts)
    print(f"Vocabulary size: {len(vectorizer.vocabulary_)}")
    return vectorizer, X


def train_model(X_train, y_train):
    """
    Step 4: Train the Naive Bayes classifier.

    Multinomial Naive Bayes:
    - Simple probabilistic classifier
    - Works well with text data
    - Fast to train
    - Based on Bayes' theorem with independence assumption

    Args:
        X_train: Training feature matrix
        y_train: Training labels

    Returns:
        Trained model

    Educational Note:
        Naive Bayes is a great starting point for text classification.
        It's fast, interpretable, and often performs surprisingly well.
    """
    print("Training Multinomial Naive Bayes classifier...")
    model = MultinomialNB(alpha=1.0)  # alpha is smoothing parameter
    model.fit(X_train, y_train)
    print("Model trained successfully!")
    return model


def evaluate_model(model, X_test, y_test):
    """
    Step 5: Evaluate model performance.

    Metrics explained:
    - Accuracy: Overall correct predictions / total predictions
    - Precision: Of predicted positives, how many were correct?
    - Recall: Of actual positives, how many did we find?
    - F1-score: Harmonic mean of precision and recall

    Args:
        model: Trained model
        X_test: Test feature matrix
        y_test: Test labels

    Returns:
        Accuracy score

    Educational Note:
        Always evaluate on held-out test data to estimate real-world performance.
    """
    print("\n" + "="*50)
    print("MODEL EVALUATION")
    print("="*50)

    # Make predictions
    y_pred = model.predict(X_test)

    # Calculate accuracy
    accuracy = accuracy_score(y_test, y_pred)
    print(f"\nAccuracy: {accuracy:.2%}")

    # Print detailed classification report
    print("\nClassification Report:")
    print(classification_report(
        y_test, y_pred,
        target_names=['Low', 'Medium', 'High']
    ))

    # Print confusion matrix
    print("Confusion Matrix:")
    cm = confusion_matrix(y_test, y_pred)
    print("             Predicted")
    print("             Low  Med  High")
    print(f"Actual Low   {cm[0][0]:3d}  {cm[0][1]:3d}  {cm[0][2]:3d}")
    print(f"       Med   {cm[1][0]:3d}  {cm[1][1]:3d}  {cm[1][2]:3d}")
    print(f"       High  {cm[2][0]:3d}  {cm[2][1]:3d}  {cm[2][2]:3d}")

    return accuracy


def save_model(model, vectorizer, model_path=MODEL_PATH, vectorizer_path=VECTORIZER_PATH):
    """
    Step 6: Save model and vectorizer for production use.

    We save both:
    - The trained model (for making predictions)
    - The TF-IDF vectorizer (for transforming new text)

    Args:
        model: Trained classifier
        vectorizer: Fitted TF-IDF vectorizer
        model_path: Where to save the model
        vectorizer_path: Where to save the vectorizer

    Educational Note:
        joblib is efficient for saving scikit-learn objects.
        We must use the SAME vectorizer for training and prediction!
    """
    print(f"\nSaving model to {model_path}...")
    joblib.dump(model, model_path)

    print(f"Saving vectorizer to {vectorizer_path}...")
    joblib.dump(vectorizer, vectorizer_path)

    print("Model and vectorizer saved successfully!")


def main():
    """
    Main training pipeline.

    Run this function to:
    1. Load training data
    2. Preprocess and create features
    3. Split data for training and testing
    4. Train the model
    5. Evaluate performance
    6. Save for production use
    """
    print("\n" + "="*50)
    print("TASK PRIORITY PREDICTION MODEL TRAINING")
    print("="*50 + "\n")

    # Check if training data exists
    if not os.path.exists(DATA_PATH):
        print(f"Training data not found at {DATA_PATH}")
        print("Please run: python -m ml.data.generate_data")
        return

    # Step 1: Load data
    df = load_data()

    # Step 2: Prepare features
    texts = prepare_features(df)
    labels = df['priority'].values

    # Step 3: Create TF-IDF features
    vectorizer, X = create_vectorizer(texts)

    # Split into train/test (80/20)
    print("\nSplitting data: 80% train, 20% test...")
    X_train, X_test, y_train, y_test = train_test_split(
        X, labels, test_size=0.2, random_state=42, stratify=labels
    )
    print(f"Training samples: {X_train.shape[0]}")
    print(f"Test samples: {X_test.shape[0]}")

    # Step 4: Train the model
    model = train_model(X_train, y_train)

    # Step 5: Evaluate
    accuracy = evaluate_model(model, X_test, y_test)

    # Step 6: Save model
    save_model(model, vectorizer)

    print("\n" + "="*50)
    print("TRAINING COMPLETE!")
    print(f"Model accuracy: {accuracy:.2%}")
    print("="*50 + "\n")


if __name__ == '__main__':
    main()
