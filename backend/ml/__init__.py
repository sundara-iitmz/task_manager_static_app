"""
ML Module for Task Priority Prediction

This module provides machine learning capabilities for predicting task priorities.
Educational purpose: Demonstrates how to integrate ML into a web application.

Components:
- preprocessing: Text cleaning and feature preparation
- train: Model training pipeline
- predict: Prediction service for production use
"""

from .predict import predictor, PriorityPredictor

__all__ = ['predictor', 'PriorityPredictor']
