---
title: Chatbot Service
sidebar_position: 1
---

# Chatbot Service

## 1. Overview

The Text & Audio Interpreter Service is a modular microservice built with FastAPI, designed to interpret messages sent in either text or audio format and extract only the essential part of the phrase — already normalized and prepared for use in Libras (Brazilian Sign Language) learning applications.

It integrates Generative AI (Gemini) for linguistic interpretation and an internal Normalization module for text cleaning and tokenization, following a Hexagonal Architecture pattern that ensures scalability, maintainability, and ease of integration with other services in the ecosystem.

This service acts as a key bridge between user input and AI-based educational feedback, transforming natural language (spoken or written) into structured data suitable for visualization, sign translation, or gesture recognition pipelines.

## 2. Service Goals

The Text & Audio Interpreter Service aims to transform natural user inputs (text or audio) into a clean, structured output that is ready for Libras-learning workflows and downstream services.

**Primary goals**

- 1. Extract the essential phrase from user intent (e.g., remove “teach me how to say…” and keep only “i like you”).

- 2. Normalize the text for instructional use (lowercase, no punctuation, tokenization, letter breakdown).

- 3. Support multiple languages at input time (`pt-br`, `en-us`) while keeping responses consistent and structured.

- 4. Return a predictable contract (`status`, `statusCode`, `langage`, `type`, `normalization`) to simplify integration with frontends and other microservices.

**Secondary goals**

- 1. Support audio inputs via multipart/form-data with a pluggable transcription layer (future: Whisper local).

- 2. Follow Hexagonal Architecture, isolating domain logic from adapters (LLM provider, transcription engine).

- 3. Be cost-aware, enabling use of affordable LLMs and caching strategies to reduce inference costs.

## 3. Project Structure

The project follows a **clean, modular, and hexagonal architecture**, designed to separate concerns, simplify testing, and allow independent evolution of each layer.

```
app/
├─ core/
│  ├─ config.py               # Loads environment variables and global settings
│  └─ llm_client.py           # Handles Gemini API communication for text interpretation
│
├─ controller/
│  └─ text_controller.py      # HTTP routes (FastAPI router)
│
├─ entity/
│  └─ text_entity.py          # Pydantic models for request/response definitions
│
├─ service/
│  ├─ text_service.py         # Business logic (interpretation + normalization)
│  ├─ normalization_service.py# Text normalization service
│  └─ transcription_service.py# Placeholder for audio transcription
│
└─ main.py                    # FastAPI application entry point
```

### 4. Architectural Layers

| Layer          | Responsibility                                                                     |
| -------------- | ---------------------------------------------------------------------------------- |
| **Entity**     | Defines request (`TextRequest`) and response (`TextResponse`) models via Pydantic. |
| **Service**    | Contains business logic for interpretation and normalization.                      |
| **Core**       | Handles configuration and external dependencies (e.g., Gemini API).                |
| **Controller** | Exposes REST endpoints for JSON and multipart/form-data requests.                  |

This modular structure enables:

* Independent scalability of services;
* Easy integration with additional AI or vision modules;
* Clear boundaries between business logic and external adapters.

## 5. Environment Variables

The service uses environment variables to manage credentials, configuration, and runtime parameters. These are defined in a `.env` file at the project root and loaded automatically by the **dotenv** package.

### 5.1. Example `.env` file

```bash
GEMINI_API_KEY=your_gemini_key_here
GEMINI_DEFAULT_MODEL=gemini-1.5-flash
PORT=8000
```

### 5.2. Description of Variables

| Variable               | Description                                              | Default            |
| ---------------------- | -------------------------------------------------------- | ------------------ |
| `GEMINI_API_KEY`       | API key used to authenticate with Google’s Gemini model. | –                  |
| `GEMINI_DEFAULT_MODEL` | Default model used for text interpretation.              | `gemini-1.5-flash` |
| `PORT`                 | Port used when running the FastAPI server.               | `8000`             |

### 5.3. Configuration File Reference

The `app/core/config.py` module centralizes environment variable loading:

```python
import os
from dotenv import load_dotenv

load_dotenv()

class Settings:
    GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
    GEMINI_MODEL = os.getenv("GEMINI_DEFAULT_MODEL", "gemini-1.5-flash")
    PORT = int(os.getenv("PORT", "8000"))

settings = Settings()
```

This allows other modules (like `llm_client.py` or `main.py`) to import `settings` safely without hardcoding sensitive values.

## 6. API Endpoints

The **Text & Audio Interpreter Service** exposes two main HTTP endpoints through the FastAPI router. These endpoints support both JSON and multipart/form-data requests, providing flexibility for text and audio input types.

---

### 6.1. `POST /api/v1/interpreter`

**Purpose:** Interpret and normalize text-based input.

#### Request (JSON)

```json
{
  "type": "text",
  "langage": "pt-br",
  "message": "eu quero aprender a frase eu gosto de voce"
}
```

#### Response (JSON)

```json
{
  "status": "ok",
  "statusCode": 200,
  "langage": "pt-br",
  "type": "text",
  "normalization": {
    "neutralText": "eu gosto de voce",
    "tokens": ["eu", "gosto", "de", "voce"],
    "lengthWords": 4,
    "lengthLetters": 12,
    "lettersByToken": [
      ["e","u"],
      ["g","o","s","t","o"],
      ["d","e"],
      ["v","o","c","e"]
    ]
  }
}
```

#### Errors

| Code  | Cause                     |
| ----- | ------------------------- |
| `400` | Invalid payload structure |
| `500` | Internal processing error |

---

### 6.2. `POST /api/v1/interpreter/upload`

**Purpose:** Accept audio files or form-data input for interpretation.

#### Request (multipart/form-data)

| Field     | Type | Description                   |
| --------- | ---- | ----------------------------- |
| `type`    | text | "audio" or "text"             |
| `langage` | text | "pt-br" or "en-us"            |
| `message` | text | Optional accompanying message |
| `file`    | file | Audio file (e.g., .mp3, .wav) |

#### Response (JSON)

```json
{
  "status": "ok",
  "statusCode": 200,
  "langage": "pt-br",
  "type": "audio",
  "normalization": {
    "neutralText": "transcricao simulada de audio.mp3",
    "tokens": ["transcricao", "simulada", "de", "audio", "mp3"],
    "lengthWords": 5,
    "lengthLetters": 28,
    "lettersByToken": [["t"], ["s"], ...]
  }
}
```

> Note: The transcription currently uses a placeholder logic. Future versions will integrate a Whisper-based local transcription engine.

---

### 6.3. Base URL

When running locally, the service is available at:

```
http://127.0.0.1:8000
```

All endpoints are prefixed with `/api/v1/interpreter`.

## 7. Internal Processing Flow

The **Text & Audio Interpreter Service** processes input data through a modular sequence of steps. Each step is handled by a dedicated layer in the architecture, ensuring separation of concerns and maintainability.

---

### 7.1. High-Level Flow

| Step | Component                                             | Action                                                                                         |
| ---- | ----------------------------------------------------- | ---------------------------------------------------------------------------------------------- |
| 1️  | **Controller** (`text_controller.py`)                 | Receives the HTTP request (JSON or multipart) and delegates to the corresponding service.      |
| 2️  | **TextService** (`text_service.py`)                   | Orchestrates the processing workflow: interpretation → normalization.                          |
| 3️  | **LLMClient** (`llm_client.py`)                       | Sends the user message to the Gemini API to extract and clean the main phrase.                 |
| 4️  | **NormalizationService** (`normalization_service.py`) | Cleans punctuation, lowercases text, and splits words into tokens and letters.                 |
| 5️  | **TextResponse** (`text_entity.py`)                   | Packages the final structured response including `langage`, `type`, and normalization results. |

---

### 7.2. Detailed Sequence

#### 7.1.1. Request Reception

The FastAPI controller (`text_controller.py`) defines two routes:

* `/api/v1/interpreter` for JSON payloads;
* `/api/v1/interpreter/upload` for multipart form-data (audio).

#### 7.1.2. Interpretation

The `TextService` uses `LLMClient` to interact with the Gemini model. The model prompt adapts to the input language (`pt-br` or `en-us`) and removes meta-expressions like:

> “quero aprender a frase…” → “eu gosto de voce”

#### 7.1.3. Normalization

The `NormalizationService` executes text cleaning and tokenization:

```python
text = re.sub(r"[^\w\s]", "", text.lower()).strip()
tokens = text.split()
letters_by_token = [[char for char in token] for token in tokens]
```

This produces a standardized structure used by downstream AI modules (e.g., Libras generation or gesture mapping).

#### 7.1.4. Response Construction

The service assembles a `TextResponse` object:

```json
{
  "status": "ok",
  "statusCode": 200,
  "langage": "pt-br",
  "type": "text",
  "normalization": {
    "neutralText": "eu gosto de voce",
    "tokens": ["eu", "gosto", "de", "voce"],
    "lengthWords": 4,
    "lengthLetters": 12
  }
}
```

---

### 7.2. Design Principles

* **Hexagonal Architecture:** isolates domain logic from adapters (Gemini API, transcription engine).
* **Stateless Services:** lightweight and horizontally scalable.
* **Observability Ready:** structure supports logging and metrics extension.
* **AI-Agnostic:** LLM provider can be swapped without changing the domain logic.

---

### 7.3. Summary

This modular pipeline ensures that all text and audio inputs are consistently interpreted, normalized, and structured, enabling reliable downstream integration with Libras visualization and learning components.

## 7.4. Future Improvements & Extensions

The **Text & Audio Interpreter Service** was designed with scalability and extensibility in mind. Future iterations can expand its capabilities in multiple directions, from AI enhancements to operational optimizations.

---

### 7.5. Planned Functional Enhancements

| Feature                         | Description                                                                 | Benefit                                                |
| ------------------------------- | --------------------------------------------------------------------------- | ------------------------------------------------------ |
|  **Whisper Integration**     | Integrate the open-source **Whisper** model for local audio transcription.  | Enables real speech-to-text without third-party APIs.  |
|  **Multilingual Expansion**   | Add support for Spanish, French, and other sign languages (e.g., ASL, LSF). | Expands accessibility and international applicability. |
|  **LLM Provider Abstraction** | Add compatibility with other affordable LLMs (ChatGPT, Claude, etc.).       | Flexibility and cost optimization.                     |
|  **Cache Layer (Redis)**      | Store repeated or common AI responses to reduce API usage.                  | Improves response time and reduces operational cost.   |
|  **Logging & Metrics**        | Implement detailed monitoring of request volume, latency, and AI usage.     | Improves reliability and observability.                |
|  **Export Utilities**         | Provide exports in JSON/CSV for analytics and dashboards.                   | Facilitates data visualization and training analysis.  |

---

### 7.6. Infrastructure & Deployment

* **Containerization:** Docker support for isolated deployment across development and production environments.
* **CI/CD Pipeline:** Automated testing and deployment to ensure reliability during updates.
* **Scalability:** Stateless services enable horizontal scaling based on traffic and latency metrics.
* **Security:** Environment-based secret management, rate limiting, and compliance with LGPD.

---

### 7.7. Research Directions

* **Neuro-Linguistic Adaptation:** Leverage natural language understanding (NLU) to fine-tune phrases for visual or gestural translation.
* **Contextual Feedback:** Introduce AI-based feedback to guide learners on proper hand sign sequencing.
* **MLOps Integration:** Register models, track performance metrics, and manage lifecycle for continuous improvement.

---

### 7.8. Summary

These enhancements will evolve the Interpreter Service into a complete AI-driven language bridge, enabling inclusive learning experiences and expanding its use across educational, corporate, and accessibility domains.
