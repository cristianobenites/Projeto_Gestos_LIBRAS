---
title: Computer Vision Model V2
sidebar_position: 2
---

## About

Description of the first version for identification/classification of the Brazilian Sign Language (Libras) alphabet using computer vision. The following sections detail each step of the process up to the identification stage.

## Dataset
The chosen dataset is called "Detecção de Sinais em Libras" (Detection of Signs in Libras), sourced from Kaggle and available at: https://www.kaggle.com/code/allanpardinho/detec-o-de-sinais-em-libras.

In this dataset, each letter of the alphabet has between 500 and 600 images. However, during training, it was observed that there is little diversity among the images. The lack of diversity—such as different hand angles, mirrored images, signals captured from varying distances, and issues with quality (lighting and pixelation)—results in less accurate detection, with delays in identification, letter confusion, and often failure to detect or classify the sign, even when performed correctly.

This realization highlighted the need to seek out more varied datasets and even consider contributing our own images to enrich the dataset, thereby making the model more accurate.

## Model and Training

### Required Resources
The following resources and architecture/algorithms were used:
* Google Colab running on CPU
* Mediapipe (classification library) using Pose Estimation (KeyPoints)
* OpenCV (computer vision library)
* RNN model with Long Short Term Memory (LSTM) architecture

### RNN Model
The trained RNN model was architecturally "simple," using the following configuration:

```python
model = Sequential([
    Dense(128, activation='relu', input_shape=(X.shape[1],)),
    Dense(64, activation='relu'),
    Dense(y_categorical.shape[1], activation='softmax')
])
model.compile(optimizer='adam', loss='categorical_crossentropy', metrics=['accuracy'])
model.fit(X_train, y_train, epochs=100, validation_data=(X_test, y_test))
```

This model was sufficient and essential for detection. The training was saved in a `.h5` file with an encoder in `.pkl` format. These files are available in the "weights" folder in modelView. Saving these files made the testing and improvement process easier, as it avoids retraining, which is time-consuming.

Training with the architecture mentioned above and the dataset containing over 500 images per letter (A-Z) took more than 1 hour on Google Colab using a CPU. The trained model was then exported to run locally, enabling integration with a real-time camera.

### Sign Detection with Webcam
A webcam was used to ensure better camera quality, which facilitates detection when the Libras sign is performed. Below is a link showing how the model is currently performing.

<iframe width="560" height="315" src="https://www.youtube.com/embed/2CPCxpRo4M8?si=s8t9uC3MjK6WNnfA" title="YouTube video player" frameborder="0" allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture; web-share" referrerpolicy="strict-origin-when-cross-origin" allowfullscreen></iframe>

Link: https://www.youtube.com/watch?v=2CPCxpRo4M8

When watching the video, it is possible to notice small delays and confusion between letters when the sign is changed abruptly.

Before this final model, other approaches were tested, such as image-based identification, where 15 images with the same sign (letter) had to be input for later processing and prediction. In this case, a hand pose estimation algorithm was used, and later it was tested with video, which was soon changed to real-time processing (camera and local execution). The notebook below contains the test code and also the RNN model that was saved and used in this current version:
https://colab.research.google.com/drive/1X0Q6D6ThWacqXZmpuHZ2Hfp2apYim7qE?usp=sharing

## Next Steps
It is observed that many improvements are still needed to enhance the model's performance. During testing, significant effort is required for the signs to be detected. Therefore, the following steps have been mapped out to achieve a more robust model and better identification of Libras:
* Diversify the dataset (include different angles and positions);
* Test with models such as CNN and implement a more robust approach with Hand Pose Estimation;
* In addition to the alphabet, work with a small vocabulary of words for testing purposes.
