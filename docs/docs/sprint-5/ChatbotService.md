---
title: Chatbot Service
sidebar_position: 1
---

# Chatbot Service

## 1. Overview

The ChatBot Service is a microservice responsible for processing text messages sent by users and linguistically normalizing them, transforming the text into a detailed structure that facilitates subsequent steps of semantic interpretation and image search.

Its main role within the architecture is to receive sentences and words from the user, perform natural language preprocessing (NLP), and return a structured response containing:

1. Normalized text in a neutral format.

2. List of tokens (words).

3. Word and letter count.

3. Detailed separation of the letters in each token.

This processing is essential to feed the subsequent ImageSearch service, responsible for searching for images related to the Libras gestures corresponding to the words.

## 2. Architecture

The ChatBot Service is part of a modular microservices-based architecture, following the Clean Architecture/MVC pattern.

**Communication Flow**

1. The frontend (ChatBotMessage) sends a POST with the user's text.

2. The backend receives and forwards the text to the ChatBot Service.

3. The ChatBot Service processes the message, normalizes the text, and returns the JSON structure.

4. The backend sends the response to the ImageSearch service, which uses the processed words to search for matching images.

```
Frontend  →  Backend  →  ChatBot Service  →  Backend  →  ImageSearch
```

**Simplified Diagram**

```
User → ChatBotMessage → ChatBotService
                         ↓
                 Normalization Engine
                         ↓
             JSON estruturado com tokens e letras

```

## 3. Technical Requirements

### 3.1. Functional Requirements

1. Receive text messages in multiple languages ​​(initially Portuguese).

2. Normalize the text by removing accents, punctuation, and verb conjugation (e.g., "amei" → "amar").

3. Convert the sentence into tokens (separate words).

4. Generate metadata about the message, including:

- Number of words.

- Number of letters.

- Letters that make up each word.

5. Return all data in standardized JSON format.

### 3.2. Non-Functional Requirements

1. Performance: The service must process short messages (up to 300 characters) with latency less than 100 ms.

2. Scalability: It must be possible to run multiple instances in containers (Docker/Kubernetes).

3. Reliability: In case of an input error (empty message, incorrect type), return a 400 status with an explanatory message.

4. Internationalization: Initial support for `lang: pt-BR`, which can be expanded to `en-US` and `es-ES`.

5. Observability: Structured logging in JSON with a configurable level of detail.

6. RESTful Standard: Communication via HTTP POST with Content-Type `application/json`.

### 3.3. Technologies Used

| Category           | Technology              | Description                                                    |
| ------------------ | ----------------------- | -------------------------------------------------------------- |
| **Web Framework**  | FastAPI                 | Creation of REST routes and automatic documentation (Swagger). |
| **Language**       | Python 3.12+            | Base language of the microservice.                             |
| **Server**         | Uvicorn                 | High-performance ASGI server.                                  |
| **NLP**            | SpaCy / NLTK            | Tokenization, lemmatization, and morphological normalization.  |
| **Infrastructure** | Docker                  | Standardized packaging and deployment.                         |
| **Logs**           | Python Logging / Loguru | Structured event and error logging.                            |

### 3.4. Error Handling

| Code   | Description                  | Example                                             |
| ------ | ---------------------------- | --------------------------------------------------- |
| **200** | Success                     | Request processed correctly.                        |
| **400** | Payload Error               | `{"error": "Field 'message' missing or invalid"}`   |
| **415** | Unsupported Media Type      | When the body is not JSON.                          |
| **500** | Internal Error              | Unexpected failure during normalization.            |

## 4. Payloads (Example Request and Response)

### 4.1. POST /chatbot/message

**BODY**
```
{
  "message": "Eu amei comer isso.",
  "lang": "pt-BR"
}
```
**RESPONSE**

```
{
  "status": "ok",
  "statusCode": 200,
  "normalization": {
    "neutralText": "eu amar comer isso",
    "tokens": ["eu", "amar", "comer", "isso"],
    "lengthWords": 4,
    "lengthLetters": 14,
    "lettersByToken": [
      ["e","u"],
      ["a","m","a","r"],
      ["c","o","m","e","r"],
      ["i","s","s","o"]
    ]
  }
}
```

## 5. Expected Behavior

The ChatBot Service's behavior follows a logical sequence of internal steps, from receiving the message to delivering the final, standardized response. Each step has a specific function, ensuring consistency, clarity, and a standardized structure in the response.

### 5.1. Internal Processing Steps

1. Request Reception

- The service receives a JSON body with the message field and, optionally, lang.

- Validates the format and type of the data. If the field is missing, a 400 error is returned.

2. Text Preprocessing

- Removes punctuation, accents, and special characters.

- Converts all letters to lowercase for standardization.

Example:

```
Input: "I loved eating this."
Output: "I loved eating this."
```

3. Linguistic Normalization (Stemming)

- The text is converted to its neutral form, replacing conjugated verbs with the infinitive form:

- "amei" → "amar"

- "gostando" → "gostar"

- "falei" → "falar"

- Result: "eu amar comer isso"

4. Tokenization

- Divides the text into words (tokens) to allow for more specific analysis:
```
["eu", "amar", "comer", "isso"]
```

5. Statistical Sentence Analysis

- Calculates the total number of words (lengthWords) and letters (lengthLetters).

Example:
```
lengthWords = 4
lengthLetters = 14
```

6. Detailed Letter Separation by Token

- Each token is divided letter by letter, returning a nested list:
```
[["e","u"], ["a","m","a","r"], ["c","o","m","e","r"], ["i","s","s","o"]]
```
7. Building the Final Response

- All results are encapsulated in a standardized JSON with HTTP status 200 and processing metadata.

## 6. Next Steps and Future Extensions

1. Add multilingual support with automatic language detection.

2. Integration with external NLP APIs (AWS Comprehend, Gemini, OpenAI).

3. Implement logging with distributed tracing (trace ID).

4. Add unit and integration tests with JUnit4/Pytest.

5. Support for asynchronous queues (RabbitMQ / Redis Streams) for high-frequency messages.