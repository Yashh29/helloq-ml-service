# HelloQ ML Matchmaking Service 💖

## Overview
This project is a machine learning-based matchmaking system designed for a dating app. It generates personalized matches for users based on profile data, preferences, and behavior.

## Features
- ML-based compatibility scoring
- Real-time match generation
- Redis caching for fast feed
- PostgreSQL for persistent storage
- Event-driven architecture
- Queue-based processing (workers)

## Tech Stack
- Python
- MongoDB
- Redis
- PostgreSQL
- Scikit-learn

## Flow
User → Queue → Worker → ML Matching → Store → Redis → API

## Run
```bash
python worker.py
python app.py

Author
Yash Modi