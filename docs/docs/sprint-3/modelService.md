---
title: Libras Model Service
sidebar_position: 1
---

# Libras Model Service

## 1. Overview

The **Libras Model Service** is the microservice responsible for:

- real-time hand gesture recognition,
- interpretation of complete words (text mode),
- interpretation of individual letters (word mode),
- support for multiple languages ​​(`pt-br` → Libras, `en-us` → ASL),
- execution of computer vision models,
- management of learning sessions,
- webcam capture (configurable FPS),
- tracking of user progress.

It is used as a core component for the gesture training and evaluation module of the Ensigna/Libras platform.

---

## 2. Features

- **Real-time recognition** with MediaPipe + TensorFlow

- **Two languages** (Brazilian Sign Language and ASL)

- **Two learning modes**:

- `text`: complete gesture per word

- `word`: letter-by-letter spelling
- **Validation by “hold time”** (e.g., holding gesture for 2 seconds ≥90% confidence)
- **Progress API** (returns current session state every 400ms)
- **Automatic camera listing** on the front end
- **Hexagonal Architecture**
- **MJPEG streaming** from the camera
- **Real-time prediction (outside of session)**

---

## 3. Architecture (Hexagonal)

A estrutura segue o padrão:

```
libras-model-service/
app/
controller/
vision_controller.py
service/
vision_service.py
session_service.py
model/
vision_detector.py
session.py
enums.py
common/
exceptions.py
utils.py
weights/
pt-br/
model.h5
labels.pkl
en-us/
model.h5
labels.pkl
main.py
```
**Domain**

- Session

- SessionState

- SessionType

- Letters / Words pipeline

**Application (services)**

- VisionService → manages capture + stream + prediction

- SessionService → manages `text` / `word` stream

**Interface (controllers)**

- `/vision/*` → public endpoints

- `/session/*` → start, progress, stop

---

## 4. Weight loading

The service loads templates depending on the language:

```
weights/
pt-br/
model.h5
label_encoder.pkl
en-us/
model.h5
label_encoder.pkl
```
Loading is lazy:

→ the model is only loaded when the first capture or session is initiated.

---

## 5. Capture Flow (Realtime)

### 5.1 Start Capture

**POST /vision/start?language=pt-br&camera_index=0&target_fps=30**

### 5.2 Stop Capture

**POST /vision/stop?language=pt-br**

### 5.3 MJPEG Stream

**GET /vision/stream?language=pt-br**

### 5.4 Predição ao vivo (fora da sessão)

**GET /vision/prediction?language=pt-br**

Response:

```json
{
  "status": "ok",
  "prediction": {
    "label": "g",
    "confidence": 0.92,
    "timestamp": 1731702384.9231
  }
}
```

## 6. Session Flow

### 6.1 Session Types

| Type | Description |
| ------ | ----------------------------------------- |
| `text` | User performs a complete gesture per word |
| `word` | User spells all the letters |

### 7. Session Start

**Endpoint**

POST /vision/session/start

**Body**

```
{
  "language": "pt-br",
  "type": "word",
  "normalization": {
    "neutralText": "eu gostar voce",
    "tokens": ["eu","gostar","voce"],
    "lengthWords": 3,
    "lengthLetters": 12,
    "lettersByToken": [
      ["e","u"],
      ["g","o","s","t","a","r"],
      ["v","o","c","e"]
    ]
  }
}
```

## 8. Session Progress

**Endpoint**

GET /vision/session/progress?language=pt-br

**Example Response (Word format)**

```
{
  "status": "running",
  "type": "word",
  "language": "pt-br",
  "currentLetter": "g",
  "currentHoldTime": 1.32,
  "completedLettersCount": 5,
  "totalLetters": 12,
  "currentAvgConfidence": 0.91
}
```

**Example Response (text mode)**

```
{
  "status": "running",
  "type": "text",
  "language": "pt-br",
  "currentWord": "gostar",
  "currentHoldTime": 0.71,
  "completedWords": ["eu"],
  "totalWords": 3,
  "currentAvgConfidence": 0.93
}

```

## 9. Session Stop

**Endpoint**

POST /vision/session/stop?language=pt-br

Example Response (text mode)

```
{
  "status": "completed",
  "language": "pt-br",
  "type": "text",
  "tokens": ["eu","gostar","voce"],
  "recognized": {
    "eu": {
      "letters": ["e","u"],
      "totalTime": 7.4,
      "avgConfidence": 0.93
    },
    "gostar": {
      "letters": ["g","o","s","t","a","r"],
      "totalTime": 23.2,
      "avgConfidence": 0.91
    },
    "voce": {
      "letters": ["v","o","c","e"],
      "totalTime": 10.9,
      "avgConfidence": 0.94
    }
  },
  "summary": {
    "totalLetters": 12,
    "totalTime": 41.5,
    "avgConfidence": 0.92
  }
}

```

## 10. Hold-to-Validate Logic

### 10.1. **Text Mode**

Each word is validated as a **complete gesture**.

The user must hold the gesture for:

**1 second with ≥ 90% confidence**

---

### 10.2. **Word Mode**

Each letter must be held for:

**2 seconds with ≥ 90% confidence**

---

### **Special Letters (movement required)**

Some letters require **movement**, not just a static pose:

| Letter | Movement required? |
|-------|--------------------------|
| H | yes |
| J | yes |
| K | yes |
| W | yes |
| X | yes |
| Y | yes |
| Z | yes |

For these letters, the service accepts:

- **Normal flow (hold)**

- **Full movement flow** (detected by spatial variation)

---

## 11. Stream Architecture

```
Client (HTML)
↕ fetch /vision/start
Backend
VisionService
RealtimeHandDetector
Thread: captura do frame
→ extração de keypoints (MediaPipe)
→ inferência no modelo (TensorFlow)
→ armazenamento da última predição
```

The stream is delivered via:

**multipart/x-mixed-replace (MJPEG)**

Compatible with all modern browsers.

---

## 12. Errors

| Code | Reason |
|--------|--------|
| **400** | Language not supported |
| **400** | Invalid type (`text` / `word`) |
| **409** | Session already active |
| **422** | Invalid payload |
| **500** | Error loading template |
| **500** | Camera not found |

## 13. Future Improvements

- Support for multiple simultaneous cameras
- Recording and replay of sessions
- Export of metrics to real-time dashboards
- Hybrid model (gesture + movement + transition)

- WebRTC support for lower latency
