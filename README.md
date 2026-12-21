# MedBot — Healthcare Chatbot

[![Django checks](https://github.com/devarasettyayush/Health-care-bot/actions/workflows/django-checks.yml/badge.svg?branch=main)](https://github.com/devarasettyayush/Health-care-bot/actions/workflows/django-checks.yml)

A Django-based healthcare information chatbot that uses a small neural-network intent classifier to match user messages with predefined responses.

> **Important:** This is an educational project, not a medical device. Its responses are not a diagnosis or treatment recommendation. For medical concerns, consult a qualified healthcare professional. For emergencies, contact local emergency services.

## Features
- Web chat interface built with Django templates.
- Intent classification using a TensorFlow/Keras feed-forward neural network.
- Text preprocessing with NLTK tokenization, stop-word filtering, and stemming.
- Predefined intent and response data stored in `Intent.json`.
- Chat messages and optional keyword-based replies stored through Django models.

## Tech stack
- Python
- Django
- TensorFlow / Keras
- NumPy
- NLTK
- Sastrawi stemming library
- SQLite (Django default database)
- HTML, CSS and JavaScript (Django templates and static assets)

## Repository layout
```text
.
├── chatbot_app/          # Django app, views and models
├── college_chatbot/      # Django project settings and URLs
├── templates/            # Chat UI templates
├── static/               # CSS, JavaScript and images
├── Intent.json           # Training examples and response intents
├── bot.py                # Text preprocessing and inference
├── train.py              # Model training script
├── chatbot_model.h5      # Trained Keras model
├── words.pkl             # Saved vocabulary
├── classes.pkl           # Saved intent labels
├── manage.py
└── requirements.txt
```

## Setup
Use Python 3.10 or 3.11 for compatibility with the pinned TensorFlow version.

1. Clone the repository and enter the project directory:
   ```bash
   git clone https://github.com/devarasettyayush/Health-care-bot.git
   cd Health-care-bot
   ```
2. Create and activate a virtual environment:

   **Windows (PowerShell):**
   ```powershell
   py -3.10 -m venv .venv
   .\.venv\Scripts\Activate.ps1
   ```

   **macOS / Linux:**
   ```bash
   python3.10 -m venv .venv
   source .venv/bin/activate
   ```
3. Install dependencies:
   ```bash
   python -m pip install --upgrade pip
   pip install -r requirements.txt
   ```
4. Download the NLTK data used by preprocessing:
   ```bash
   python -c "import nltk; nltk.download('punkt'); nltk.download('stopwords')"
   ```
5. Apply database migrations and start the development server:
   ```bash
   python manage.py migrate
   python manage.py runserver
   ```
6. Open http://127.0.0.1:8000/ in your browser.

## Run the automated tests
After installing the dependencies and setting up the NLTK data, run:
```bash
python manage.py test
```

The chat endpoint tests cover empty and oversized messages, successful message handling, and rejection of GET requests. GitHub Actions completed successfully on the merged `main` commit, including dependency installation, Django system checks and automated tests. Manual browser testing has not yet been performed.

## Retraining the model
The repository includes a trained model and its vocabulary/label files. To train again from the examples in `Intent.json`, run:
```bash
python train.py
```
This regenerates `chatbot_model.h5`, `words.pkl`, and `classes.pkl`. Restart the Django development server after retraining.

## Configuration and security
Set a unique `DJANGO_SECRET_KEY` environment variable before deploying. The fallback key in the settings file is for local development only. Set `DEBUG=False`, configure `ALLOWED_HOSTS`, use HTTPS, and review Django's deployment checklist before exposing the app publicly.

The SQLite database is intended for local development. Do not commit real user conversations or personal/medical information.

**Authentication and chat privacy are not implemented.** The current endpoint accepts a client-supplied chat owner value, and the project does not enforce per-user access control. Do not deploy this version with real users or sensitive information. Before deployment, replace the client-supplied owner with an authenticated server-side user identity, enforce ownership checks on every chat read/write, and add appropriate privacy and retention controls.

## Current limitations
- The chatbot uses intent matching against a predefined dataset; it does not understand or verify medical facts.
- Some entries in `Intent.json` contain medicine names and health suggestions. These are unverified sample text from the dataset, not safe medication guidance or clinically reviewed recommendations. Do not use the bot to choose medicines, diagnose symptoms, or make treatment decisions.
- Response quality depends on the examples and responses in `Intent.json`.
- The project has not been clinically validated or reviewed by medical professionals, and is not production-ready. Keep it as a software-learning demonstration unless its content, privacy controls and safety are independently reviewed.

## Author
Ayush Devarasetty

GitHub: https://github.com/devarasettyayush
