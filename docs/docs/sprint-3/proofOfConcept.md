---
title: Proof of Concept
sidebar_position: 1
---
# Proof of Concept

## Start of Development

The start of development focused on two fronts. The first was the creation of a computer vision model for recognizing the alphabet in Libras, and the second was the introduction of open-source software for translating text to Libras.


### Computer Vision Model
The computer vision model was developed using the OpenCV library and the Python programming language. The development process involved several stages, from data collection and preparation to model training and evaluation.

#### Data Collection and Preparation
To train the model, we used a [dataset](https://universe.roboflow.com/elainesilva/alfabeto-em-libras-qrvnw/dataset/6) of images of the alphabet in Libras. This dataset contains images of different letters of the alphabet in Libras, captured under various lighting conditions and angles. Data preparation included normalizing the images and splitting the dataset into training and testing sets.
#### Model Training
The model training was conducted on Google Colab, utilizing the available GPU (T4) to accelerate the process. The model was trained for 10 epochs, with an image size of 640x640 pixels. During the training, the model was evaluated using the test set. The model achieved an accuracy of 65% in recognizing the letters of the alphabet in Libras.

#### Next Steps
To improve the model's accuracy, we plan to increase the dataset with more images and explore transfer learning techniques using pre-trained models. Additionally, we intend to optimize the model's hyperparameters and use more advanced computational resources for more extensive training.

In summary, the development of the computer vision model for recognizing the alphabet in Libras is an important step in creating a tool that can assist in the communication and inclusion of deaf individuals. We will continue to work on improving the model's accuracy and efficiency.

#### Demonstration Video
To see the computer vision model in action, watch the demonstration video below:

<iframe width="560" height="315" src="https://www.youtube.com/embed/xjw4E3x1T0c?si=mAJ2_xO8p7M0Gipd" title="YouTube video player" frameborder="0" allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture; web-share" referrerpolicy="strict-origin-when-cross-origin" allowfullscreen></iframe>

### Text Translation to Libras

For text translation to Libras, we used the open-source software called VLibras. VLibras is a tool that allows automatic translation of texts to Libras, facilitating communication between deaf and hearing people.

#### VLibras Features
VLibras offers several features to facilitate communication in Libras, including:
- Libras Avatar: An animated avatar that translates text to Libras.
- Libras Dictionary: An online dictionary with Libras signs.
- Text Translation: Automatic translation of texts to Libras.

However, VLibras has some limitations. We tried to create an input to be translated by VLibras, but it was not possible due to software restrictions. The software does not accept text inputs directly; it only reads what is written on the screen.

This limitation can be addressed with some changes to the software's source code. We are looking for alternatives for text translation to Libras without the need to modify VLibras' code, such as creating software that performs text translation to Libras similarly to VLibras.
