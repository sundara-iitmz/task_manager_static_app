"""
Text Preprocessing Module

This module contains functions for cleaning and preparing text data
for the ML model. Good preprocessing is crucial for model accuracy.

Educational Notes:
- Text preprocessing normalizes input so the model sees consistent data
- Removing punctuation and lowercasing reduces vocabulary size
- Combining title and description gives the model more context
"""

import re
import string


def preprocess_text(text):
    """
    Clean and normalize text for ML processing.

    Steps:
    1. Convert to lowercase (so "URGENT" and "urgent" are treated the same)
    2. Remove punctuation (focus on words, not symbols)
    3. Normalize whitespace (remove extra spaces)

    Args:
        text: Raw input text string

    Returns:
        Cleaned text string

    Example:
        >>> preprocess_text("URGENT!!! Fix the bug ASAP...")
        'urgent fix the bug asap'
    """
    if not text:
        return ""

    # Step 1: Convert to lowercase
    text = text.lower()

    # Step 2: Remove punctuation
    text = text.translate(str.maketrans('', '', string.punctuation))

    # Step 3: Normalize whitespace (replace multiple spaces with single space)
    text = re.sub(r'\s+', ' ', text).strip()

    return text


def combine_features(title, description=""):
    """
    Combine title and description into a single feature string.

    The title is often more important, so we include it twice
    to give it more weight in the TF-IDF calculation.

    Args:
        title: Task title (required)
        description: Task description (optional)

    Returns:
        Combined and preprocessed text

    Example:
        >>> combine_features("Fix login bug", "Users can't log in")
        'fix login bug fix login bug users cant log in'
    """
    # Preprocess both parts
    clean_title = preprocess_text(title)
    clean_description = preprocess_text(description)

    # Combine: title appears twice for higher weight
    combined = f"{clean_title} {clean_title} {clean_description}"

    return combined.strip()
