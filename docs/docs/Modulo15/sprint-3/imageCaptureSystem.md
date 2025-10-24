---
title: Image Capture System
sidebar_position: 1
------

# Image Capture System

---

## 1- What it is and what it is for

This system collects a custom dataset of the LIBRAS alphabet (A–Z), focusing on standardization and quality to train computer vision models (gesture classification, hand detection/segmentation, real-time recognition). The interface guides the user to position their hand in the center of a circle, runs a 5-second countdown, and then captures images for 5 seconds at ~5 FPS (≈25 images per session), automatically saving frames in folders labeled by letter (A, B, C… Z). This workflow reduces unwanted variations and generates consistent batches, making model training and validation easier.

---

<iframe width="560" height="315" src="https://www.youtube.com/embed/TgO9D8Wy_Oc?si=t5lWB6ZhXNbIljzb" title="YouTube video player" frameborder="0"></iframe>

---

### Data Structure and Organization

- Images are saved per letter (A–Z) inside the selected directory.
- JPG files use a fixed prefix and timestamp (e.g., `frame_YYYYMMDD_HHMMSS_micro_000123.jpg`).
- It is recommended to record session metadata (JSON alongside images): letter, timestamp, save_fps, duration, camera_index, preview_on, subject_id (if applicable), and environment notes (lighting, distance).

---

### How to Use for Dataset Collection

1. Choose the destination directory (dataset root).
2. Select the letter (A–Z); the folder is created if it does not exist.
3. Select the camera and optionally enable preview.
4. Click **Start Capture**: the same window shows the circle + countdown (5 s) and then records (5 s).
5. Repeat for all letters and multiple participants/sessions to ensure diversity.

---

### Best Practices for Collection (Quality and Generalization)

- **Controlled environment:** neutral background and even lighting (avoid strong shadows).
- **Framing:** hand inside the circle, not cut off, filling most of the target area.
- **Consistency:** similar distance/orientation; avoid accessories that may confuse the model.
- **Diversity:** different people, skin tones, hand sizes, both right and left hands, slight variations in lighting/clothing.
- **Balancing:** similar number of images per letter; reinforce visually similar letters.

---

### Dataset Size and Planning

- Each session/letter: ~25 images (5 s × 5 FPS).
- Baseline: 500–1,000 images per letter (across participants/sessions) ⇒ 13–26k total images.
- Split into train/validation/test by subject (do not mix the same participant across splits) to avoid data leakage.

---

### Annotation and Augmentations

- Class is inferred from the folder name; metadata can include dominant hand, conditions, etc.
- Moderate augmentations: rotation ±10°, slight brightness/contrast, subtle blur, small cutout. Avoid changes that distort the gesture.
- For detection/landmarks, annotate a smaller sample initially and expand progressively.

---

### Scalability and Evolution

- **Horizontal scaling:** multiple machines collecting in parallel, later consolidation A–Z.
- **Upload/ETL:** automatic upload to S3/GCS and metadata indexing (e.g., MongoDB).
- **Online quality checks:** simple checks (e.g., hand inside the circle) during collection.

## 2- System Architecture

### Layers and Modules

The system architecture is organized into well-defined layers, each responsible for a set of functionalities:

- **Presentation (GUI):**  
  - `ui.py` (Tkinter)  
    Handles the graphical interface. Collects user input (destination directory, letter A–Z, camera selection), starts/stops capture, and manages UI state.

- **Application (Orchestration):**  
  - `pipeline.py`  
    Manages the complete workflow in a single OpenCV window: displays the pre-capture guide (central circle and countdown), runs timed recording, and cleans up resources at the end.

- **Domain (Capture Logic):**  
  - `precapture.py`  
    - `PreCaptureGuide`: Shows the central circle and runs the countdown before capture.
  - `pipeline.py`  
    - `TimeSampler`: Controls frame sampling by time (≈5 FPS).

- **Infrastructure:**  
  - `video.py`  
    - `VideoSource`: Manages video capture (OpenCV VideoCapture), camera enumeration, and optionally camera names on Windows via pygrabber.
  - `storage.py`  
    - `FrameStorage`: Saves frames as JPG with timestamp and appropriate prefix.
  - `config.py`  
    - `CaptureConfig`: Manages settings such as save FPS, duration, preview, and file paths.
  - `tutorial.py`  
    - `TutorialViewer`: Displays reference images of the alphabet (A–Z) using Pillow.

---
```
ui.py ──▶ pipeline.py ──▶ precapture.py (PreCaptureGuide)
   │            │
   │            ├──▶ TimeSampler (5 FPS by time)
   │            ├──▶ video.py (VideoSource / OpenCV)
   │            └──▶ storage.py (FrameStorage / JPG)
   │
   └──▶ tutorial.py (Pillow, assets A–Z)
```

### Execution Flow

- UI receives: base directory, letter (A–Z), camera, preview.
- UI creates CaptureConfig and calls CapturePipeline.start().
- Pipeline opens camera + window; runs PreCaptureGuide.run_on(...) (circle + 5s countdown) in the same window.
- After the countdown, pipeline enters the recording loop (5s):
  - Reads frames from the camera;
  - Shows preview (if enabled) and allows ESC;
  - Uses TimeSampler to save ~5 images/sec via FrameStorage.save().
- Pipeline stops by time/ESC, releases camera, closes window, and UI syncs state.

### Concurrency and Windows

- Capture runs in a dedicated (daemon) pipeline thread; UI remains responsive.
- Single OpenCV window for pre-countdown and recording (avoids reopening webcam and flicker).
- UI schedules auto-stop (pre-countdown + recording) to keep button states consistent.

### Language, Patterns, and Scalability

- Language/stack: Python 3.9+, Tkinter, OpenCV, Pillow (pygrabber optional on Windows).
- Patterns: separation of layers (UI/Application/Domain/Infra), single responsibility per module, A–Z folder naming and structure.
- Scalability: horizontal execution on multiple stations; easy integration for S3/GCS upload and metadata in MongoDB; possible to switch from frames to video (MP4) and add online validations (e.g., hand inside circle) without breaking the architecture.

## 3 Language and Technologies

### Main Stack

- **Python 3.9+** — project language, easy to distribute, with a broad scientific ecosystem.
- **Tkinter** — Python’s native GUI; lightweight, no extra dependencies.
- **OpenCV (opencv-python)** — camera access, single window, drawing overlays, and frame capture.
- **Pillow (PIL)** — displays tutorial images (A–Z) with loading/resizing.
- **Threading** — capture runs in a dedicated thread; UI remains responsive.

### Dependencies (pip)

```bash
pip install opencv-python Pillow
# Optional on Windows, for friendly camera names:
pip install pygrabber
```

### Compatibility and OS

- Tested on Windows (with `cv2.CAP_DSHOW` by default); works on Linux/macOS using `cv2.CAP_ANY`.
- No GPU required; a regular CPU is sufficient. Requires a webcam compatible with OpenCV.

### Data Format and Organization

- Output in JPG with fixed prefix `frame_` + timestamp; organized into A–Z folders inside the selected directory.
- (Optional) Session metadata in JSON alongside images (e.g., letter, target FPS, duration, camera, participant).

### Rationale for Choices

- Tkinter + OpenCV provide a single window and real-time overlays (circle/countdown) with minimal friction.
- Pillow simplifies the tutorial viewer.
- pygrabber (optional) improves usability on Windows by showing camera device names.

## 4- Scalability, Extensibility, and Maintainability

### Scalability (Data & Operation)

- **Horizontal scaling:** Multiple stations can collect data in parallel and sync to a common root (e.g., NAS/S3). Each station follows the same A–Z folder convention and session metadata.
- **Predictable throughput:** Each session is 5 seconds at ~5 FPS ≈ 25 images/letter; plan storage per day (e.g., 26 letters × participants × sessions).
- **Efficient I/O:** Sequential disk writing; if needed, use an asynchronous queue (producer/consumer) to save frames without blocking camera reads.

### Extensibility (Easy Evolutions)

- **Switch frames to video:** Add a VideoWriter to the pipeline without changing the UI (same window/loop).
- **Online quality checks:** Insert validations (e.g., hand detected inside the circle) before starting recording.
- **Upload/ETL:** Post-process to package session (images + metadata JSON) and upload to S3/GCS; in Mongo/SQL, save an index (letter, subject, timestamp, path).
- **Collection protocols:** Repeat N attempts per letter, add timer/feedback, randomize order, or use guides with reticles/zones.

### Maintainability (Architecture & Code)

- **Separation of concerns:** ui (presentation), pipeline (orchestration), precapture (guide), video (device), storage (persistence), config (parameters), tutorial (visual aid).
- **Centralized config:** CaptureConfig allows changing save_fps, duration, camera, preview, and directories without scattering constants.
- **Testability:** Mock VideoCapture and FrameStorage for tests; structured logs (INFO/WARN/ERROR levels) for auditing.

### Operation & DevOps

- **Packaging:** PyInstaller onedir (fast startup) or onefile (simple distribution) with --add-data for assets.
- **Observability:** Image counter per session, start/end times, error codes (camera unavailable, write failure).
- **CI/CD (optional):** lint/format (flake8/black), basic pipeline tests, automated .exe build.

### Dataset Governance

- **Session metadata (JSON):** letter, save_fps, duration, camera, subject/consent, lighting/environment.
- **Splits by subject** (train/val/test) to avoid leakage.
- **Privacy/consent:** Clear terms; anonymization when applicable; access control for the data repository.

## 5- How to Use

### Opening the Application

- **Via code:**  
  Run from the project root:  
  ```bash
  python -m scr.main
  ```
- **Via executable (.exe):**  
  If packaged, open `PyFrameCollector.exe`.

### Configuring the Session

1. Click **Choose folder…** and select the dataset root.
2. In **Folder (A–Z)**, choose the letter to be recorded.
3. Select the desired camera and optionally check **Show preview**.
4. (Optional) Open the **Tutorial** and select the letter to view the reference image.

### Capturing Images

1. Click **Start Capture**.
2. The OpenCV window will show a central circle and a 5-second countdown.
3. Position your hand inside the circle. After the countdown, the system records for 5 seconds at approximately 5 FPS (~25 images).
4. To stop early, press **ESC** or click **Stop** in the interface.

### Repeating and Organizing

- After automatic completion, the status returns to **Stopped**.
- Change the letter and repeat the process for all letters (A–Z) and desired participants.

### Output Structure on Disk (example)

```
 ├─ A/ frame_2025-09-12_12-00-01_000001.jpg ...
 ├─ B/ ...
 └─ Z/ ...
```