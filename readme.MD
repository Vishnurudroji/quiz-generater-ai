

# PDF Quiz Generator Web App

A web-based application that generates quizzes automatically from PDF files using AI-powered question generation. Users can upload a PDF, select the number of questions and types (MCQ, True/False, Fill-in-the-Blank), and get an interactive quiz in the browser.

---

## Features

* **PDF Text Extraction** – Extracts text from uploaded PDF files.
* **Automatic Question Generation** – Uses AI (`valhalla/t5-small-qg-hl`) to generate questions from sentences.
* **Multiple Question Types**:

  * Multiple Choice Questions (MCQs)
  * True/False
  * Fill-in-the-Blank
* **Interactive Quiz** – Users can answer questions directly in the browser.
* **Instant Feedback** – Alerts correct or wrong answers.

---

## Project Structure

```
pdf-quiz-app/
│
├── app.py           # Flask backend API
├── quiz.html        # Frontend HTML interface
├── requirements.txt # Python dependencies
└── README.md        # Project documentation
```

---

## Requirements

* Python 3.8+
* Flask
* Flask-CORS
* pdfplumber
* nltk
* transformers
* torch
* (Optional) Chrome, Firefox, or any modern browser for running `quiz.html`

---

## Setup Instructions

### 1. Clone the repository

```bash
git clone <repository-url>
cd pdf-quiz-app
```

### 2. Install Python dependencies

```bash
pip install -r requirements.txt
```

**requirements.txt example:**

```
Flask
flask-cors
pdfplumber
nltk
transformers
torch
```

### 3. Download NLTK data

```python
import nltk
nltk.download('punkt')
nltk.download('wordnet')
nltk.download('omw-1.4')
```

### 4. Run Flask Backend

```bash
python app.py
```

By default, the API runs at: `http://127.0.0.1:5000`

### 5. Open Frontend

Open `quiz.html` in your browser.

**Important:** Make sure the Flask server is running.

---

## Usage

1. Open `quiz.html`.
2. Upload a PDF file.
3. Select:

   * Number of questions
   * Question types (MCQ, True/False, Fill-in-the-Blank)
4. Click **Generate Quiz**.
5. Answer the questions and get instant feedback.

---

## CORS Notice

The frontend (`quiz.html`) may be served from a different port (e.g., `127.0.0.1:5500`).
`Flask-CORS` is enabled in `app.py` to allow cross-origin requests:

```python
from flask_cors import CORS
CORS(app)
```

---

## Sample Screenshots

* **PDF Upload and Options**
* **Generated Quiz**
* **Interactive Answers**

---

## Troubleshooting

* **CORS Errors:** Make sure `CORS(app)` is enabled **after creating the Flask app instance**.
* **Model Loading:** The AI model may take time to load initially. Ensure you have internet access to download the Hugging Face model.
* **PDF Text Extraction:** Very scanned or image-based PDFs may not extract text correctly.

---

## License

MIT License

---

I can also **write a `requirements.txt`** for this project so users can directly `pip install -r requirements.txt`.

