# Fake News and Clickbait Headline Drift Classifier

## 1. Project Overview

Fake News and Clickbait Headline Drift Classifier is a Machine Learning and NLP-based project designed to analyze news headlines, identify clickbait patterns, and detect inconsistencies between headlines and their actual article content.

The project combines traditional Machine Learning algorithms, Natural Language Processing, and Large Language Models to improve headline analysis.

## 2. Problem Statement

Online news platforms frequently use sensationalized or misleading headlines to attract readers.

These headlines may:
- Exaggerate actual news events.
- Hide important information.
- Create misleading impressions.
- Misrepresent the actual article content.
- Spread misinformation.

Manually checking every headline is time-consuming.

This project aims to automate headline analysis using Machine Learning and NLP techniques.

## 3. Project Objectives

1. Detect clickbait and non-clickbait headlines.
2. Compare Logistic Regression and Passive-Aggressive classifiers.
3. Detect inconsistencies between headlines and article content.
4. Generate synthetic clickbait headlines using LLMs.
5. Evaluate whether synthetic data improves ML performance.
6. Provide understandable analysis results through a web application.

## 4. Core Technologies

- Python
- Pandas
- NumPy
- Scikit-learn
- NLTK
- TF-IDF
- Logistic Regression
- Passive-Aggressive / SGD Classifier
- Sentence Transformers
- Natural Language Inference
- Gemini API / OpenAI API
- FastAPI
- Streamlit
- SQLite
- Git and GitHub

## 5. Machine Learning Models

### Model 1: Logistic Regression
Classifies news headlines into clickbait and non-clickbait categories.

### Model 2: Passive-Aggressive Classifier
Provides an alternative classification approach and supports incremental learning experiments.

### Model 3: Headline Drift Analyzer
Uses semantic similarity and Natural Language Inference to identify potential inconsistencies between headlines and article content.

### LLM: Synthetic Data Generator
Generates controlled sensationalized headline variations from original news articles to support dataset augmentation experiments.

## 6. Main Features

- Clickbait headline detection.
- Headline and article consistency analysis.
- Synthetic headline generation.
- ML model comparison.
- Prediction explanations.
- News analysis dashboard.
- Analysis history.

## 7. Development Roadmap

- Phase 1: Research and Dataset Collection
- Phase 2: Data Cleaning and Preprocessing
- Phase 3: Logistic Regression Model
- Phase 4: Passive-Aggressive Model
- Phase 5: LLM-Based Synthetic Data Generation
- Phase 6: Headline Drift Detection
- Phase 7: Model Evaluation
- Phase 8: FastAPI and Streamlit Integration
- Phase 9: Testing and Deployment

## 8. Project Status

Currently in the initial setup and research phase.

## 9. Disclaimer

The system provides automated headline analysis and potential misinformation indicators. Clickbait detection does not establish that a news article is factually false.