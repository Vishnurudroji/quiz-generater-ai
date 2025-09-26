# app.py
from flask import Flask, request, jsonify
import pdfplumber
import re
import random
import nltk
from nltk.corpus import wordnet
from transformers import pipeline
import tempfile
import os
from flask_cors import CORS

app = Flask(__name__)

CORS(app)  # allow cross-origin requests

# -----------------------------
# NLTK downloads
# -----------------------------
nltk.download('punkt')
nltk.download('wordnet')
nltk.download('omw-1.4')

# -----------------------------
# Load Question Generator
# -----------------------------
qg_model = pipeline("text2text-generation", model="valhalla/t5-small-qg-hl")

# -----------------------------
# Helpers
# -----------------------------
def extract_text_from_pdf(pdf_file):
    text = ""
    with pdfplumber.open(pdf_file) as pdf:
        for page in pdf.pages:
            page_text = page.extract_text()
            if page_text:
                text += page_text + " "
    text = re.sub(r'[\u2022\u2023\u25E6\u2043\u2219-]', '', text)
    text = re.sub(r'\s+', ' ', text).strip()
    return text

def split_into_sentences(text):
    sentences = nltk.tokenize.sent_tokenize(text)
    return [s.strip() for s in sentences if len(s.strip()) > 20]

def generate_question(sentence):
    input_text = f"generate question: {sentence}"
    result = qg_model(input_text, max_new_tokens=64, do_sample=False)
    return result[0]['generated_text']

def get_keywords(sentence):
    words = [w.strip('.,') for w in sentence.split() if len(w) > 3 and w.isalpha()]
    return list(set(words))

def get_synonyms(word):
    synonyms = set()
    for syn in wordnet.synsets(word):
        for lemma in syn.lemmas():
            lemma_name = lemma.name().replace('_', ' ')
            if lemma_name.lower() != word.lower():
                synonyms.add(lemma_name)
    return list(synonyms)

def generate_mcq(sentence):
    question = generate_question(sentence)
    keywords = get_keywords(sentence)
    correct = random.choice(keywords) if keywords else "Answer"
    distractors = get_synonyms(correct)
    distractors = distractors[:3] if len(distractors) >= 3 else distractors
    while len(distractors) < 3:
        extra = random.choice([w for w in keywords if w != correct]) if keywords else f"Option{random.randint(1,9)}"
        if extra not in distractors:
            distractors.append(extra)
    options = [correct] + distractors
    random.shuffle(options)
    return {"type": "mcq", "question": question, "options": options, "answer": correct}

def generate_true_false(sentence):
    statement = re.sub(r'https?://\S+|www\.\S+|\d{1,2}\.|Page \d+', '', sentence).strip()
    answer = "False" if re.search(r'\b(not|cannot|never|no|false)\b', sentence, re.IGNORECASE) else "True"
    return {"type": "true_false", "question": statement, "answer": answer}

def generate_fill_blank(sentence):
    keywords = get_keywords(sentence)
    blank_word = random.choice(keywords) if keywords else "Answer"
    question = sentence.replace(blank_word, "______")
    return {"type": "fill_blank", "question": question, "answer": blank_word}

# -----------------------------
# Generate quiz based on user request
# -----------------------------
def generate_quiz(text, num_questions=10, q_types=None):
    sentences = split_into_sentences(text)
    if len(sentences) == 0:
        return {"error": "No valid sentences found in PDF."}

    sample_sentences = random.sample(sentences, min(num_questions, len(sentences)))
    quiz = []

    for sent in sample_sentences:
        q_type = random.choice(q_types) if q_types else random.choice(["mcq", "true_false", "fill_blank"])
        if q_type == "mcq":
            quiz.append(generate_mcq(sent))
        elif q_type == "true_false":
            quiz.append(generate_true_false(sent))
        else:
            quiz.append(generate_fill_blank(sent))

    return quiz

# -----------------------------
# Flask App
# -----------------------------

@app.route("/generate_quiz", methods=["POST"])
def generate_quiz_api():
    if "pdf" not in request.files:
        return jsonify({"error": "PDF file is required."}), 400

    pdf_file = request.files["pdf"]
    num_questions = int(request.form.get("num_questions", 10))
    q_types = request.form.getlist("question_types")  # Example: ["mcq","true_false"]

    # Save uploaded PDF temporarily
    with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as tmp:
        pdf_file.save(tmp.name)
        text = extract_text_from_pdf(tmp.name)
    os.unlink(tmp.name)  # Remove temp file

    quiz = generate_quiz(text, num_questions=num_questions, q_types=q_types)
    return jsonify({"quiz": quiz})

# -----------------------------
# Run Flask
# -----------------------------
if __name__ == "__main__":
    app.run(debug=True)
