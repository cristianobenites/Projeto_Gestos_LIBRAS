---
title: Application Workflow
sidebar_position: 2
---

# Application Workflow

## 1. Functional and Non-Functional Requirements
### Functional Requirements
- Capture the user's hand movements through the camera in real time.
- Interpret the captured gestures and compare them with Libras signs.
- Provide real-time feedback on the correctness of the performed gesture.
- Convert words typed by the user into Libras sign animations.

### Non-Functional Requirements
- Gesture recognition accuracy must be at least 70%.
- The system must respond to gestures within 5 seconds (performance).
- User data must be stored in buckets for feedback and improvement.
- The interface should be simple, accessible, and intuitive (usability).


## 2. First Interaction

In the first interaction, the user is presented with a single screen that includes a chat area, a video (camera) section similar to a video call, and a horizontal bar where gesture sequences are displayed as animations. The main steps for the first interaction are:
1. Enter an input (text/word) via chat;
2. Wait for the AI to indicate that the images have been generated;
3. Wait for the countdown timer to start the activity;
4. Position your hands and repeat the gesture according to the sequential order shown;
5. Wait for system feedback through color signals on the images, symbols, and text (chat) after completing the entire sequence.

Each image is ordered, and there is a time interval between each image during which the gesture must be repeated.
![Screen1](../assets/plataforma1.png)


## 3. Feedbacks
There are three types of feedback:
1. Analysis/Loading feedback: indicated by the orange color and the message “Analyzing gesture/positioning” or “Loading/generating…”
![Tela2](../assets/Plataforma2.png)

In the case of positioning analysis, this feedback may appear in certain situations where detection is difficult, such as low lighting, poor camera quality, or when the system is taking longer to identify the performed sign. This feedback can also appear when the system does not detect anything or has difficulty "seeing," for example, if gestures are performed out of frame (outside the camera view) or not centered in the capture area, as shown below:

![Tela3](../assets/plataforma3.png)

In this example, it is recommended to perform the gesture within this frame for better identification.
2. Approval feedback: if the gesture/sign is performed correctly, a checkmark appears and the gesture in the sequence turns green, indicating it is correct.

![Tela4](../assets/plataforma4.png)

3. Error feedback: when the gesture is performed incorrectly, an “X” symbol is shown. The user has two chances to repeat the gesture; if they make a mistake on the second attempt, the image in the sequence is marked as incorrect and turns red. This indicator also applies if the sign is not performed within the allotted time. Any gesture that is not performed correctly after two attempts is moved to the end of the sequence, to be repeated later along with all other incorrectly performed gestures.
![Tela5](../assets/plataforma5.png)

