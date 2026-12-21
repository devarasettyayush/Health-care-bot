"""Train the intent-classification model from Intent.json."""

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
from tensorflow.keras.layers import Dense, Dropout
from tensorflow.keras.models import Sequential

BASE_DIR = Path(__file__).resolve().parent
INTENTS_PATH = BASE_DIR / "Intent.json"
STOP_WORDS = set(stopwords.words("english"))
STEMMER = StemmerFactory().create_stemmer()


def preprocess_sentence(sentence):
    """Apply the same normalization used during inference."""
    normalized = sentence.lower().translate(
        str.maketrans("", "", string.punctuation)
    )
    tokens = word_tokenize(re.sub(r"\s+", " ", normalized).strip())
    return [STEMMER.stem(token) for token in tokens if token not in STOP_WORDS]


def main():
    with INTENTS_PATH.open(encoding="utf-8") as file:
        intents = json.load(file)

    documents = []
    classes = set()
    vocabulary = set()

    for intent in intents.get("intents", []):
        tag = intent["intent"]
        classes.add(tag)
        for pattern in intent.get("text", []):
            tokens = preprocess_sentence(pattern)
            documents.append((tokens, tag))
            vocabulary.update(tokens)

    words = sorted(vocabulary)
    class_labels = sorted(classes)
    if not documents or not words or not class_labels:
        raise ValueError("Intent.json must contain training patterns and intents.")

    training = []
    for tokens, tag in documents:
        token_set = set(tokens)
        bag = [1 if word in token_set else 0 for word in words]
        output = [1 if label == tag else 0 for label in class_labels]
        training.append((bag, output))

    random.shuffle(training)
    train_x = np.asarray([row[0] for row in training], dtype=np.float32)
    train_y = np.asarray([row[1] for row in training], dtype=np.float32)

    model = Sequential(
        [
            Dense(128, input_shape=(len(words),), activation="relu"),
            Dropout(0.5),
            Dense(64, activation="relu"),
            Dropout(0.5),
            Dense(len(class_labels), activation="softmax"),
        ]
    )
    model.compile(
        optimizer="adam",
        loss="categorical_crossentropy",
        metrics=["accuracy"],
    )
    model.fit(train_x, train_y, epochs=200, batch_size=8, verbose=1)

    model.save(BASE_DIR / "chatbot_model.h5")
    with (BASE_DIR / "words.pkl").open("wb") as file:
        pickle.dump(words, file)
    with (BASE_DIR / "classes.pkl").open("wb") as file:
        pickle.dump(class_labels, file)

    print("Model and preprocessing artifacts saved successfully.")


if __name__ == "__main__":
    main()
