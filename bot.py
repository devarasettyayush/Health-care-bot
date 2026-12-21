"""Intent-based chatbot inference helpers."""

import json
import pickle
import random
import re
import string
from pathlib import Path

import nltk
import numpy as np
from nltk.corpus import stopwords
from nltk.tokenize import word_tokenize
from Sastrawi.Stemmer.StemmerFactory import StemmerFactory
from tensorflow.keras.models import load_model

BASE_DIR = Path(__file__).resolve().parent
MODEL_PATH = BASE_DIR / "chatbot_model.h5"
INTENTS_PATH = BASE_DIR / "Intent.json"
WORDS_PATH = BASE_DIR / "words.pkl"
CLASSES_PATH = BASE_DIR / "classes.pkl"

# NLTK resources must be installed once (see README setup instructions).
try:
    STOP_WORDS = set(stopwords.words("english"))
except LookupError as exc:
    raise RuntimeError(
        "NLTK stopwords are missing. Run: "
        "python -c \"import nltk; nltk.download('punkt'); nltk.download('stopwords')\""
    ) from exc

_STEMMER = StemmerFactory().create_stemmer()

with INTENTS_PATH.open(encoding="utf-8") as file:
    INTENTS = json.load(file)

with WORDS_PATH.open("rb") as file:
    WORDS = pickle.load(file)

with CLASSES_PATH.open("rb") as file:
    CLASSES = pickle.load(file)

MODEL = load_model(MODEL_PATH)


def preprocess_sentence(sentence):
    """Normalize text in the same way used by the training pipeline."""
    normalized = sentence.lower().translate(
        str.maketrans("", "", string.punctuation)
    )
    tokens = word_tokenize(re.sub(r"\s+", " ", normalized).strip())
    return [_STEMMER.stem(token) for token in tokens if token not in STOP_WORDS]


def bow(sentence, vocabulary):
    """Convert a sentence into a binary bag-of-words vector."""
    sentence_words = set(preprocess_sentence(sentence))
    return np.asarray(
        [1 if word in sentence_words else 0 for word in vocabulary],
        dtype=np.float32,
    )


def predict_class(sentence, model=MODEL, threshold=0.25):
    """Return predicted intent labels and their probabilities."""
    probabilities = model.predict(
        np.asarray([bow(sentence, WORDS)]), verbose=0
    )[0]
    ranked = sorted(
        (
            (index, float(probability))
            for index, probability in enumerate(probabilities)
            if probability > threshold
        ),
        key=lambda item: item[1],
        reverse=True,
    )
    return [
        {"intent": CLASSES[index], "probability": str(probability)}
        for index, probability in ranked
    ]


def get_response(predictions, intents_json=INTENTS):
    """Select a predefined response for the highest-ranked intent."""
    if not predictions:
        return "I'm sorry, I couldn't understand that. Could you rephrase?"

    predicted_tag = predictions[0]["intent"]
    for intent in intents_json.get("intents", []):
        if intent.get("intent") == predicted_tag:
            responses = intent.get("responses", [])
            if responses:
                return random.choice(responses)

    return "I'm sorry, I couldn't find a suitable response."


def chatbot_message(message):
    """Generate a response to a user message."""
    return get_response(predict_class(message, MODEL))


def chat(message):
    """Backward-compatible helper used by the Django view."""
    return str(chatbot_message(message))
