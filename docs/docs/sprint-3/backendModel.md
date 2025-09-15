---
title: Backend Model
sidebar_position: 2
---

# Backend Model

## 1. Introduction

The developed backend is primarily designed to support real-time recognition of Brazilian Sign Language (Libras), using computer vision and artificial intelligence techniques. This application enables the transformation of gestures captured by a camera into letter predictions, providing a technological foundation for accessibility, education, and translation solutions.

The API was built to be lightweight, scalable, and easy to integrate with other systems, such as web or mobile applications, allowing different interfaces to consume prediction results. Thus, the backend acts as a service layer that organizes, processes, and makes information available efficiently.

The system combines MediaPipe for hand detection and tracking, TensorFlow for LSTM-based classification, and FastAPI as the framework for exposing HTTP endpoints. The result is an architecture capable of handling continuous video streams, processing data in real time, and exposing predictions in an accessible and structured way.

This document aims to describe the technical components, architecture, and operation of the backend, providing a clear overview of how the solution was designed, implemented, and how it can be used and further developed in the future.


<iframe width="560" height="315" src="https://www.youtube.com/embed/jCaxeQV31YQ?si=bhPYD-T--y8gyx8n" title="YouTube video player" frameborder="0" allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture; web-share" referrerpolicy="strict-origin-when-cross-origin" allowfullscreen></iframe>



## 2. General Architecture

The backend system is designed around a real-time hand detection and classification pipeline, exposing its functionalities through a REST API. Its architecture combines computer vision, deep learning, and modern web frameworks to ensure performance, scalability, and ease of integration.

At a high level, the data flow follows these steps:

- 1. Video Capture – Frames are continuously captured from the user’s webcam or external camera device.

- 2. Hand Detection (MediaPipe) – MediaPipe is used to identify and track hand landmarks (21 points per hand, resulting in 63 numerical features per frame).

- 3. Sequence Building – A sliding window of 15 frames is constructed, forming the temporal context needed for gesture classification.

- 4. Gesture Classification (TensorFlow LSTM) – The pre-trained LSTM model receives the sequence and outputs a prediction for the most likely letter in Libras, along with its confidence score.

- 5. API Layer (FastAPI) – The results are served through REST endpoints, which provide access to live video streams, predictions, and system status.

This layered design ensures a clear separation of responsibilities:

- Computer Vision Layer (OpenCV + MediaPipe): Handles frame acquisition and landmark extraction.

- Machine Learning Layer (TensorFlow): Performs sequence modeling and classification.

- Service Layer (FastAPI): Exposes the functionalities to external clients (web, mobile, or desktop applications).

Benefits of the Architecture

- Real-time performance: Optimized for low-latency processing with threading and frame buffering.

- Scalability: Easily extensible to multiple cameras, additional gestures, or more complex models.

- Integration-friendly: Provides REST endpoints, making it simple to integrate with diverse frontends or third-party systems.

## 3. Dependencies and Technologies

The backend was built using Python as the main language, along with a set of libraries specialized in computer vision, machine learning, and API development. The main dependencies are listed below:

**Language**

- Python 3.x – main programming language for system development.

**Computer Vision and AI Libraries**

1. OpenCV (cv2) – video capture, frame manipulation, and JPEG encoding.
2. MediaPipe – hand detection and tracking, extraction of landmarks (21 points in 3 dimensions).
3. TensorFlow / Keras – loading and running the LSTM-based classification model.
4. NumPy – manipulation of arrays and numerical data for model input.
5. Joblib – loading the trained LabelEncoder to map numeric classes to letter labels.

**Web Framework**

1. FastAPI – framework for developing the REST API, enabling high-performance endpoints.
2. Uvicorn – recommended ASGI server for running FastAPI applications in production.
3. CORS Middleware – middleware for cross-origin access control, essential for web frontend integrations.

**Visualization and Debugging**

1. Matplotlib – generating charts for prediction analysis (during experimentation).
2. Deque (collections) – data structure used to maintain the sliding window of frame sequences.

**Model Weights and Resources**

1. modelo_libras_lstm.h5 – LSTM model trained in TensorFlow/Keras.
2. label_encoder_libras.pkl – class-to-letter mapping via LabelEncoder.

**Dependency Management**

Dependencies are listed in a requirements.txt file, ensuring reproducibility and simplifying installation:

```
pip install -r requirements.txt
```

## 4. Project Structure

The backend is organized into a modular structure to ensure readability, maintainability, and scalability. Each folder and file has a well-defined responsibility, following best practices for API and machine learning projects.

Directory Overview
```
backend/
│
├── service_model/
│   └── main.py                # FastAPI application with all API endpoints
│
├── model/
│   ├── model_vision.py        # Core logic for real-time hand detection and classification
│   └── weights/               # Directory for trained model and label encoder
│       ├── modelo_libras_lstm.h5
│       └── label_encoder_libras.pkl
│
├── requirements.txt           # List of Python dependencies
└── README.md                  # Documentation and usage instructions
```

**Component Description**

`service_model/main.py`

- 1. Entry point of the FastAPI application.

- 2. Defines all API endpoints (`/health`, `/cameras`, `/start_detect`, `/stop`, `/stream`, `/prediction`).

- 3. Configures middleware (CORS) and initializes the `RealtimeHandDetector` service.

`model/model_vision.py`

- 1. Contains the `RealtimeHandDetector` class, which handles:

- 2. Video capture with OpenCV.

- 3. Hand detection and landmark extraction with MediaPipe.

- 4. Sequence management with `deque`.

- 5. Gesture classification with TensorFlow LSTM model.

- 6. Frame annotation with predictions and confidence levels.

`model/weights/`

- 1. Stores trained assets used during inference.

- 2. `modelo_libras_lstm.h5`: Pre-trained LSTM model for Libras gesture classification.

- 3. `label_encoder_libras.pkl`: Encoded labels mapping numeric predictions to characters.

`requirements.txt`

- 1. Contains all external dependencies required to run the project (FastAPI, TensorFlow, OpenCV, MediaPipe, etc.).

`README.md`

- 1. High-level documentation with instructions on how to install, run, and test the system.

This structure ensures that the API layer and the machine learning logic remain decoupled, making it easier to extend or replace components in the future (e.g., integrating new models, adding more endpoints, or deploying to different environments).

## 5. Main Class: RealtimeHandDetector

The `RealtimeHandDetector` class encapsulates logic for capturing video frames, detecting hand landmarks, building sequences, running predictions, and providing annotated outputs.

**Responsibilities:**

- Manage video capture.
- Detect and track hand landmarks.
- Build sequences for temporal classification.
- Run predictions with the LSTM model.
- Provide raw predictions and annotated frames.
- Ensure thread-safe real-time streaming.

**Key Attributes:**

- `weights_dir`: Directory for model and label encoder.
- `model_path`: Path to `.h5` model file.
- `le_path`: Path to label encoder `.pkl` file.
- `sequence_len`: Number of frames per sequence (default: 15).
- `target_fps`: Target frames per second.
- `jpeg_quality`: MJPEG streaming quality.
- `sequence`: Deque for last `sequence_len` frames.
- `_last_frame`: Most recent annotated frame.
- `_last_pred`: Most recent prediction dictionary.
- `conf_threshold`: Minimum confidence for displaying predictions.

**Core Methods:**

- `is_running()`: Checks if detector is active.
- `start()`: Initializes video capture and detection loop.
- `stop()`: Stops loop and releases resources.
- `_extract_keypoints_and_draw(frame)`: Extracts keypoints and draws landmarks.
- `_process_frame(frame)`: Builds sequence, runs prediction, annotates frame.
- `get_latest_jpeg(quality)`: Returns latest frame as JPEG bytes.
- `get_latest_prediction()`: Returns last prediction dictionary.
- `list_cameras(max_index)`: Detects available camera devices.

**Prediction Dictionary Structure:**

```json
{
    "label": "A",
    "confidence": 0.92,
    "timestamp": 1694442000.123
}
```

- `label`: Predicted Libras character.
- `confidence`: Prediction probability (0–1).
- `timestamp`: Time of prediction.

This class abstracts detection and classification, providing a clean interface for the API layer.

## 6. API Endpoints (FastAPI)

The backend provides a set of RESTful endpoints using FastAPI, enabling health checks, camera management, detection control, live video streaming, and access to predictions.

### Endpoint Overview

#### 1. `GET /health`
- **Description:** Returns the current status of the backend service.
- **Response Example:**
    ```json
    {
        "status": "ok",
        "running": true
    }
    ```

#### 2. `GET /cameras`
- **Description:** Lists available camera devices for detection.
- **Query Parameters:**
    - `max_index` (int, default=8): Maximum camera index to probe.
- **Response Example:**
    ```json
    {
        "cameras": [
            {"index": 0, "backend": "CAP_DSHOW", "width": 640, "height": 480},
            {"index": 1, "backend": "default", "width": 1280, "height": 720}
        ]
    }
    ```

#### 3. `POST /start_detect`
- **Description:** Starts real-time detection using the specified camera.
- **Query Parameters:**
    - `camera_index` (int, default=0): Camera device index.
    - `target_fps` (int, default=30, range: 5–60): Desired frames per second.
    - `width` (int, optional): Frame width.
    - `height` (int, optional): Frame height.
- **Response Example:**
    ```json
    {
        "status": "started",
        "camera_index": 0,
        "fps": 30,
        "width": 1280,
        "height": 720
    }
    ```

#### 4. `POST /stop`
- **Description:** Stops the detection process and releases resources.
- **Response Example:**
    ```json
    {
        "status": "stopped"
    }
    ```

#### 5. `GET /stream`
- **Description:** Streams annotated video frames as MJPEG.
- **Query Parameters:**
    - `quality` (int, default=85, range: 50–95): JPEG quality.
- **Response:** Multipart MJPEG stream for embedding in web frontends.

#### 6. `GET /prediction`
- **Description:** Returns the latest prediction from the model.
- **Response Example:**
    ```json
    {
        "status": "ok",
        "prediction": {
            "label": "B",
            "confidence": 0.87,
            "timestamp": 1694442000.123
        },
        "message": "Letter 'B' identified with 87.0% confidence"
    }
    ```

#### 7. `GET /` (Root)
- **Description:** Returns API description and available endpoints.
- **Response Example:**
    ```json
    {
        "message": "Libras Hand Detection API",
        "endpoints": {
            "health": "GET /health",
            "cameras": "GET /cameras?max_index=8",
            "start_detect": "POST /start_detect?camera_index=1&target_fps=30&width=1280&height=720",
            "stream": "GET /stream",
            "prediction": "GET /prediction",
            "stop": "POST /stop"
        }
    }
    ```

### API Highlights

- Real-time interaction with the vision model.
- Stateless endpoints for scalability and flexibility.
- Designed for easy integration with web, mobile, or desktop clients.
- Robust error handling with appropriate HTTP status codes (e.g., 409 if detection is not running).

## 7. Processing Pipeline

### Step-by-Step

1. **Frame Capture (OpenCV):** Background thread pulls frames at the target FPS.
2. **Hand Detection (MediaPipe):** Extracts 21 landmarks (x, y, z) → 63 features per frame.
3. **Temporal Window (deque):** Accumulates 15 consecutive frames.
4. **Classification (TensorFlow LSTM):** Tensor (1, 15, 63) → prediction and confidence.
5. **Annotation:** Overlay with “Letter: label (conf%)” on the frame.
6. **API Exposure:** `/stream` (MJPEG), `/prediction` (JSON), `/health`, `/start_detect`, `/stop`, `/cameras`.

### Data Formats

- Landmarks per frame: 21 × (x, y, z) → 63 floats.
- Model input: (1, 15, 63).
- Output: softmax vector over classes.

### Concurrency and Synchronization

- Capture loop synchronized to FPS.
- Shared state protected by lock.
- MediaPipe and inference run on the same thread for deterministic order.

### Error Handling

- No camera/device busy: 500 error.
- No hand detected: overlay “No hand detected”.
- Incomplete sequence: overlay “Collecting sequence: k/15”.
- Missing assets: FileNotFound error.
- Stream not started: `/stream` returns 409.

### Visualization and Telemetry

- Real-time overlays.
- MJPEG for broad compatibility.
- Prediction includes UNIX timestamp.

### Extensibility

- Feature extractor replacement.
- Sequence length adjustment.
- Swap LSTM for other models.
- Post-processing (smoothing, voting).
