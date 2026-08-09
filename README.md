# AI Interview Assistant

An AI-powered interview preparation platform that conducts personalized technical mock interviews using Retrieval-Augmented Generation (RAG), Large Language Models, and Speech AI.

The system generates interview questions based on the candidate's resume, target job description and company specific knowledge base, conducts the interview through voice interaction, evaluates spoken answers, and produces a structured performance report.

---

## Features

* Resume and Job Description based interview preparation
* Personalized interview question generation using RAG
* Semantic document retrieval using ChromaDB
* Local sentence embeddings using Sentence Transformers
* LLM-powered question generation and answer evaluation
* Voice-based interview interaction
* Speech-to-text transcription using Whisper
* Text-to-speech generation using Piper
* Technical, communication, behavioral, and overall answer evaluation
* Question-wise evaluation feedback
* Automatic final interview report
* Strengths, weaknesses, and areas of improvement
* Session and temporary-file cleanup
* REST API based frontend-backend architecture

---

## System Architecture

```text
                         Candidate
                             |
                             v
                  +----------------------+
                  |   React + Vite       |
                  |      Frontend        |
                  +----------+-----------+
                             |
                         REST API
                             |
                             v
                  +----------------------+
                  |   FastAPI Backend    |
                  +----------+-----------+
                             |
          +------------------+------------------+
          |                  |                  |
          v                  v                  v
     Interview            RAG Pipeline      Speech Services
     Management                |                  |
          |                    v          +-------+-------+
          |              ChromaDB         |               |
          |                    |          v               v
          |                    v       Whisper          Piper
          |               LLM / Groq      STT             TTS
          |                    |
          +--------------------+
                             |
                             v
                     Answer Evaluation
                             |
                             v
                     SQLite Database
                             |
                             v
                      Final Report
```

---

## Technology Stack

### Frontend

* React
* Vite
* React Router
* Axios
* Tailwind CSS

### Backend

* Python
* FastAPI
* Uvicorn
* SQLAlchemy
* Pydantic

### AI and NLP

* Groq API
* Llama 3.3 70B Versatile
* LangChain
* HuggingFace Sentence Transformers
* ChromaDB

### Speech Processing

* faster-whisper
* Whisper Small
* Piper Text-to-Speech

### Database and Storage

* SQLite
* SQLAlchemy ORM
* Local file storage for uploaded documents and audio

---

## AI Models

### Large Language Model

The project uses the Groq API's free tier with:

```text
Model: llama-3.3-70b-versatile
Provider: Groq
```

The LLM is used for:

* Interview question generation
* Answer evaluation
* Qualitative interview feedback
* Final report narrative generation

The application does not use the LLM to directly calculate the final numerical report scores. Scores are aggregated programmatically from the stored evaluation results.

### Speech-to-Text

Speech recognition is implemented using:

```text
Library: faster-whisper
Model: Whisper Small
```

Candidate audio responses are transcribed into text before being evaluated.

### Embedding Model

Semantic document embeddings are generated using:

```text
sentence-transformers/all-MiniLM-L6-v2
```

The generated embeddings are stored in ChromaDB and used for semantic retrieval during question generation.

### Text-to-Speech

Interview questions are converted to speech using Piper TTS.

---

## Retrieval-Augmented Generation

The system uses RAG to avoid relying entirely on generic interview questions.

The basic pipeline is:

```text
Resume
   +
Job Description
   +
Relevant Knowledge
       |
       v
Document Processing
       |
       v
Sentence Transformer
       |
       v
Embedding Generation
       |
       v
ChromaDB
       |
       v
Semantic Retrieval
       |
       v
Relevant Context
       |
       v
LangChain Prompt
       |
       v
Llama 3.3 70B
       |
       v
Personalized Interview Question
```

Relevant document context is retrieved from the vector store and injected into the LLM prompt before generating an interview question.

---

## Interview Flow

```text
Create Interview Session
          |
          v
Upload Resume
          |
          v
Upload Job Description
          |
          v
Document Processing
          |
          v
Generate Embeddings
          |
          v
Store in ChromaDB
          |
          v
Generate Interview Question
          |
          v
Piper Text-to-Speech
          |
          v
Candidate Answers
          |
          v
Audio Recording
          |
          v
Whisper Transcription
          |
          v
Speech Feature Extraction
          |
          v
LLM Answer Evaluation
          |
          v
Evaluation JSON
          |
          v
Next Question
          |
          v
Final Report
```

---

## Answer Evaluation

Each candidate answer is evaluated across multiple dimensions.

### Technical Accuracy

Evaluates the technical correctness and relevance of the candidate's response.

### Communication

Evaluates clarity and effectiveness of the candidate's communication.

### Behavioral / Confidence Analysis

Uses the response and extracted speech characteristics to assess confidence-related aspects.

### Overall Answer Score

A consolidated score representing the quality of the individual response.

The evaluation result is stored as structured JSON and reused during final report generation.

---

## Final Report

After the interview, the system generates a structured report containing:

* Overall interview score
* Technical score
* Behavioral score
* Grammar and communication score
* Strengths
* Weaknesses
* Areas of improvement
* Question-wise transcripts
* Question-wise evaluation

Numerical scores are calculated programmatically from the stored evaluations, while the LLM is used to generate qualitative observations.

This avoids unnecessary repeated evaluation calls when generating the final report.

---

## Project Structure

```text
ai-interview-assistant/
│
├── backend/
│   ├── app/
│   │   ├── api/
│   │   ├── core/
│   │   │   ├── langchain_pipeline/
│   │   │   ├── schemas/
│   │   │   └── services/
│   │   ├── db/
│   │   ├── utils/
│   │   └── main.py
│   │
│   ├── requirements.txt
│   ├── .env.example
│   └── ...
│
├── frontend/
│   ├── src/
│   │   ├── api/
│   │   ├── components/
│   │   ├── pages/
│   │   └── ...
│   ├── package.json
│   └── ...
│
├── docker-compose.yml
└── README.md
```

---

## Requirements

Before running the project, make sure the following are installed:

* Python 3.10+
* Node.js and npm
* Git
* FFmpeg
* Piper TTS
* A system capable of running the Whisper model
* Internet access for the Groq API

GPU acceleration is optional but can significantly improve local model inference performance.

---

## Backend Setup

Navigate to the backend directory:

```bash
cd backend
```

Create a virtual environment:

```bash
python -m venv venv
```

Activate it on Windows:

```powershell
venv\Scripts\activate
```

On Linux/macOS:

```bash
source venv/bin/activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Create the environment file:

```bash
copy .env.example .env
```

On Linux/macOS:

```bash
cp .env.example .env
```

Configure the required environment variables in `.env`.

At minimum, provide the Groq API key:

```env
GROQ_API_KEY=your_groq_api_key
```

Configure the LLM provider/model according to the project's configuration.

Start the backend:

```bash
uvicorn app.main:app --reload
```

The FastAPI server will normally be available at:

```text
http://127.0.0.1:8000
```

---

## Frontend Setup

Open a second terminal and navigate to the frontend:

```bash
cd frontend
```

Install dependencies:

```bash
npm install
```

Start the development server:

```bash
npm run dev
```

Open the URL displayed by Vite in the terminal.

---



## Privacy

The project is designed with a local-first architecture for several AI components.

Candidate documents and recorded responses are processed by the application and stored locally according to the configured storage system.

The LLM component uses the Groq API, so data submitted to the LLM service is subject to Groq's applicable terms and privacy policies.

API credentials should never be committed to the repository.

Temporary interview files are cleaned up when an interview session is explicitly ended.

---

## Current Limitations

The current implementation has several limitations:

* Primarily designed for English-language interviews
* Focused mainly on technical interview preparation
* No video-based facial or body-language analysis
* Local speech-model performance depends on available hardware
* Current deployment is primarily intended for single-user use

---

## Future Scope

Potential future enhancements include:

* Multimodal video interview analysis
* Adaptive interview difficulty
* Multilingual interview support
* Cloud deployment and multi-user support
* Recruiter dashboards and analytics
* Personalized learning recommendations
* AI-generated answer detection

---


## Development Notes

The application is divided into independent frontend, backend, AI, database, and speech-processing components.

This separation allows individual components to be replaced or upgraded without redesigning the entire application. For example, the LLM provider or model can be changed without requiring major modifications to the React frontend.

---

## License

This project was developed as an academic major project for educational and research purposes.

If you plan to distribute or deploy the project commercially, review the licenses and terms associated with the third-party models, libraries, APIs, and speech components used by the project.
