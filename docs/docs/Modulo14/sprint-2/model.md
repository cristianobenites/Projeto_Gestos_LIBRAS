---
title: Computer Vision Model
sidebar_position: 1
---

# Computer Vision Model

The computer vision model is a crucial component of the project, responsible for processing and analyzing images to extract meaningful information. This document outlines the architecture, training process, and evaluation metrics used in the model.
The model is designed to detect and classify objects in images, providing valuable insights for various applications. The architecture is based on a convolutional neural network (CNN) that has been trained on a large dataset of labeled images.
The model is capable of identifying multiple classes of objects, making it suitable for a wide range of tasks, including image classification, object detection, and segmentation.

<iframe width="560" height="315" src="https://www.youtube.com/embed/aiB8lnUhGfI?si=4E37yUUrp8dP3mN-" title="YouTube video player" frameborder="0" allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture; web-share" referrerpolicy="strict-origin-when-cross-origin" allowfullscreen></iframe>

## Fisrt Model
This first version of the system aims to implement a functional prototype for hand gesture recognition using the MediaPipe library. The initial focus was to apply this recognition in a classic "Rock, Paper, Scissors" game as a way to validate the capture and classification of hand signals, with a view toward future application in a Brazilian Sign Language (Libras) translation system.

### System Workflow

1. Image capture via webcam.

2. Hand landmark detection using MediaPipe Hands.

3. Gesture classification into one of the following: Rock, Paper, Scissors, Thumbs Up, or Other.

4. Comparison between the user's move and a randomly generated computer move.

5. Display of the result on screen, with the option to restart via gesture.

### Technologies Used

- Language: Python

- Libraries:

    - OpenCV – video capture and visual interface display

    - MediaPipe – hand detection and tracking

    - random, time – game logic and timing

    ### Gesture Recognition

    The `detectar_dedos()` function analyzes the hand landmarks and determines which fingers are raised based on the relative positions of the reference points. Next, the `classificar_gesto()` function interprets the detected finger pattern and maps it to a specific gesture.

    Defined rules:

| Detected Gesture | Finger Pattern (binary) | Description                      |
| ---------------- | ---------------------- | -------------------------------- |
| Rock             | [0, 0, 0, 0, 0]        | All fingers closed               |
| Paper            | [1, 1, 1, 1, 1]        | All fingers extended             |
| Scissors         | [*, 1, 1, 0, 0]        | Index and middle fingers raised  |
| Thumbs Up        | [1, 0, 0, 0, 0]        | Only the thumb raised            |
| Other            | Any other pattern       | Not classified                   |

### Timer and Game Logic

- The system starts a 3-second countdown for the user to show their gesture.

- After the countdown, the user's gesture is captured and compared with a randomly generated move by the computer.

- The result (win, lose, or draw) is displayed.

- To restart the round, the user must show the Thumbs Up gesture 3 seconds after the result.

### Visual Interface

The interface displayed via OpenCV includes:

- Countdown timer for gesture input

- Hand landmarks connected and drawn on the screen

- Game result display

- Detected gesture of the user and the computer

- Instruction for restarting the round

### Resultados e Considerações Iniciais

- The model proved effective for detecting basic gestures and enabled the structuring of the capture and recognition logic.

- It serves as a proof of concept for capturing hand signals with sufficient accuracy for more complex applications.

- The use of simple and distinct gestures helped validate the system's real-time response.

## Second Model - Recognition of the Libras Alphabet with Landmarks and Machine Learning

### Objective

After the first version with simple gestures (Rock, Paper, Scissors), the project now evolves into a system capable of recognizing letters of the Libras alphabet. This transition requires greater precision in detecting static hand gestures, as well as a structured pipeline for data collection, training, and prediction using hand landmarks.

The main goal is to develop a letter classifier using the 21 hand landmarks extracted with MediaPipe, structuring a vectorized dataset to feed machine learning models.

### Approach Used: Landmarks + Classification

The chosen strategy leverages the detection of 21 hand landmarks provided by the MediaPipe library, converting these points into a numerical vector that represents the hand pose. This vector is then classified by a machine learning model to determine which letter is being signed.

### System Pipeline
- 1. Data Collection with MediaPipe

    - Each webcam frame is analyzed using MediaPipe Hands.

    - 63 values are extracted per frame: 21 hand landmarks, each with (x, y, z) coordinates.

    - Each captured example is labeled with the corresponding letter.

Example row in the dataset (`landmarks_libras.csv`):
```csv
[x1, y1, z1, x2, y2, z2, ..., x21, y21, z21, label: "A"]
```

- 2. Model Training (KNN)

A supervised learning pipeline was implemented to train a KNN classifier using the collected data:

```python
from sklearn.neighbors import KNeighborsClassifier
```

Main steps:

- Filtering out classes with too few examples (minimum of 2 samples per letter).

- Encoding the labels (letters) with `LabelEncoder`.

- Stratified train/test split to maintain class balance.

- Training with KNN (k=1).

- Saving the model and encoder with `joblib`.

### Generated Files

| File Name                     | Content Description                          |
| ----------------------------- | -------------------------------------------- |
| `landmarks_libras.csv`        | Dataset with hand landmarks and letter label |
| `modelo_knn_libras.joblib`    | Trained KNN model                           |
| `label_encoder_libras.joblib` | Label encoder for letter classes             |

### Performance Evaluation

The model is evaluated using:

- Confusion matrix

- Classification report with metrics such as precision, recall, and F1-score.

```python
from sklearn.metrics import classification_report, confusion_matrix
```
#### Example Output

```text
              precision    recall  f1-score   support

           A       1.00      1.00      1.00         2
           B       1.00      1.00      1.00         2
           ...

    accuracy                           1.00        20
```

The confusion matrix is plotted using `seaborn.heatmap`.

### Real-Time Prediction (In Development)

To recognize the letter in real time:

1. The webcam captures the hand landmarks.

2. The vector `[x1, y1, z1, ..., x21, y21, z21]` is extracted.

3. This vector is passed to the trained `KNN` model.

4. The result is converted back to the corresponding letter using the `LabelEncoder`.



``` python	
vetor = []
for lm in hand_landmarks.landmark:
    vetor.extend([lm.x, lm.y, lm.z])

letra_predita = modelo.predict([vetor])[0]
```	

### Technologies Used

- **MediaPipe**: Hand landmark extraction.

- **OpenCV**: Real-time video capture.

- **Scikit-learn**: KNN model, preprocessing, and metrics.

- **Pandas/Numpy**: Data manipulation.

- **Matplotlib/Seaborn**: Results visualization.

- **Joblib**: Model and encoder persistence.

### Current Status

- Data collection and preprocessing pipeline completed.

- Initial model training (KNN) with artifact saving.

- Real-time prediction in the implementation phase.

- Collecting more examples to balance the dataset and improve accuracy.

- Testing with new models (MLP, SVM, or lightweight CNN).

### Next Steps

| Step                        | Description                                              |
| --------------------------- | ------------------------------------------------------- |
| ✅ Landmark collection       | Completed with structured `.csv` dataset                |
| ✅ Training with KNN         | Executed with high accuracy                             |
| 🔄 Real-time capture         | Implement script for webcam prediction                  |
| 🔄 Dataset balancing         | Collect more examples for each letter                   |
| 🔜 Training with MLP         | Explore more robust models                              |
| 🔜 Performance evaluation    | Test with advanced metrics and visualizations           |

## Third Model

As part of the transition from simple gesture recognition to the detection of Brazilian Sign Language (Libras) signals, the focus of this initial version is the recognition of the Libras manual alphabet. This is achieved by extracting hand landmarks with MediaPipe and applying machine learning models such as KNN to classify static gestures.

Despite the initial success in recognizing the Libras alphabet, it is important to highlight a structural limitation of this approach:

```
Libras is not naturally communicated through spelling (i.e., letter by letter). In real contexts, Libras consists mainly of dynamic gestures involving movement over time, facial expressions, and body context.
```

Each letter of the Libras alphabet is a static gesture, which works well for spelling words. However, in fluent communication, signs are expressed with movement and continuity, making the static landmark approach insufficient for true language translation.

### How to Address: Dynamic Gesture Detection with CNN + Videos

To overcome this limitation, a new approach will be implemented focusing on dynamic gestures, based on convolutional neural networks (CNNs) and temporal analysis using videos.

**Video-Based Data Collection**
- Each dynamic gesture will be represented by a video of approximately 3 seconds.
- At a rate of 30 frames per second (fps), each gesture will have 90 frames.

**Extraction of Temporal Coordinates**
- For each frame, the positions of the 21 hand landmarks will be extracted.
- Each frame will be represented as a row with 63 coordinates (x, y, z for 21 points).
- Thus, each video will generate a temporal vector of 90 rows × 63 columns, representing the evolution of the gesture over time.

**Example of input format:**

```csharp
[
  [x1_1, y1_1, z1_1, ..., x21_1, y21_1, z21_1],  # Frame 1
  [x1_2, y1_2, z1_2, ..., x21_2, y21_2, z21_2],  # Frame 2
  ...
  [x1_90, y1_90, z1_90, ..., x21_90, y21_90, z21_90]  # Frame 90
]
```

### Training with a Robust Model

- The goal is to train a CNN-based model (or a hybrid CNN+LSTM) with sequential landmark input over time.

- Each video will serve as a training sample associated with a dynamic sign.

- The model will learn temporal patterns across frames to correctly classify gestures.

Expected data:

- 100 videos per gesture

- 90 frames per video

- Training with a CNN (or hybrid CNN+LSTM) architecture using `TensorFlow` or `PyTorch`.

### Advantages of the New Approach

- Recognition of real, dynamic Libras gestures.
- Model capable of capturing movement, not just static positions.
- Greater alignment with the natural way Libras is communicated.
- Scalable for future expansion to complete phrases and contextual expressions.

## Conclusion

The second version of this project marks an important transition: we moved from a model based on simple static gestures (such as "Rock, Paper, Scissors") to a more sophisticated and realistic approach focused on translating Libras signs — a language rich in movement, context, and expressiveness.

While recognizing the Libras alphabet using static hand landmarks is a great starting point, it is not sufficient to represent fluent Libras communication, which relies heavily on dynamic gestures. This led us to design a new architecture that captures temporal sequences from videos and frames, enabling a model capable of learning motion patterns over time.

By combining MediaPipe, CNNs, and a solid dataset of annotated videos, we are moving toward a system that better reflects real-world usage, with strong potential for applications in education, accessibility, and social inclusion.

This advancement represents not only a technical improvement but also a commitment to the social impact that technology can bring — making Libras more accessible and digitally recognized.