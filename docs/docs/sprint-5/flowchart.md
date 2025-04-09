---
title: Flowchart
sidebar_position: 2
---

# Introduction to the User Flow in the Libras Project
This project aims to facilitate the learning of Brazilian Sign Language (Libras) through an interactive technological solution. The user journey has been structured with the support of resources such as computer vision, voice recognition, natural language processing, and real-time visual feedback. Each step of the process is supported by specific technology, making the experience accessible, seamless, and effective for both beginners and more advanced users.

The proposal goes beyond merely presenting content: it allows the user to interact with the system, receive automatic corrections on their gestures, and understand Libras signs more efficiently. This integration of usability and computational intelligence ensures an active, practical, and inclusive learning experience.

# How the System Works (User)

![](../assets/imagemFluxo.png)

When using the system, the user begins by activating the device's camera, allowing movements to be captured. Next, they choose a word or phrase to learn, either by speaking directly into the microphone or typing in the chat. From there, the system processes the received information and displays the corresponding Libras signs on the screen.

The user then performs the signs with their hands in front of the camera. The system analyzes in real-time whether the movements are correct and provides visual feedback with indicators of success or error. This allows the user to adjust their execution, learn more accurately, and improve their mastery of Libras.

This dynamic is essential to make learning more interactive, efficient, and accessible. Additionally, it contributes to digital inclusion and values communication with the deaf community, fostering empathy and respect for linguistic diversity.

![](../assets/fluxograma.jpg)

## User Steps

Step 1 – Camera Activation  
The user clicks on the camera icon to activate image capture. This allows the system to identify and analyze the user's hand movements in real time.

Step 2 – Choosing the Word or Phrase to Learn  
The user can choose between two input methods:  

- Clicking on the microphone icon and speaking the desired word/phrase, or  
- Typing the desired word/phrase directly into the chat text field.  

Step 3 – Input Processing  
The system processes the received input, whether by voice or text, and converts this information into Brazilian Sign Language (Libras) signs.

Step 4 – Displaying the Signs  
A list of signs corresponding to the word/phrase is displayed on the screen, allowing the user to clearly see the movements they need to reproduce.

Step 5 – Performing the Signs  
With the camera activated, the user performs the indicated movements. The system captures these signs and analyzes whether each one was performed correctly.

Step 6 – Movement Feedback  
The system provides visual feedback on which signs were performed correctly and which need adjustments, using graphical indicators of success and error to facilitate understanding.

# How the System Works (Technical)

## Technical Operation of the System

![](../assets/fluxogramaTechParte1.jpg)
![](../assets/fluxogramaTechParte2.jpg)

When using the system, all user input — whether text or audio — is sent directly to the backend, which identifies and routes the data to the most appropriate service. In the case of audio, the content is transcribed by an LLM (language model), converting speech into text. This text is then forwarded to a service responsible for translating it into Libras, which generates or retrieves the corresponding sign images from a repository.

These images are sent back to the frontend, where the user can view and attempt to reproduce the signs. The device's camera is activated to capture movements in real time, and the visual data is sent to a recognition service that identifies the signs performed by the user. The system then compares these signs with the correct ones and provides precise feedback, indicating which gestures were performed correctly and which need adjustment.

This robust architecture, composed of multiple integrated services, enables a seamless flow between input, processing, and response. The combination of artificial intelligence, computer vision, and language processing makes the system highly effective, promoting not only practical learning of Libras but also digital inclusion and communication accessibility.

## Technical System Steps

Step 1 – Receiving User Input  
The system starts when the user sends input via audio or text. This data is sent from the frontend to the backend.

Step 2 – Identifying the Input Type  
The backend routes the received data to the correct endpoint:  

- If it is audio, proceed to Step 2.1, where the backend sends the audio to an LLM (language model) service.  
- Step 2.2: The LLM service processes the audio and transcribes it into text.  
- Step 2.3: The text extracted from the audio is returned to the backend.  

If it is typed text, it proceeds directly to the next step.

Step 3 – Sending to the Libras Translation Service  
With the text identified, it is sent to the service responsible for translating it into Brazilian Sign Language (Libras).

Step 4 – Translating into Signs  
The translation service processes the text and performs one of two possible tasks:  

- Step 6 (Version 1): Dynamically generating images of the signs.  
- Step 6 (Version 2): Accessing a bucket to retrieve existing images based on the words.  

Step 5 – Backend Intermediation  
The backend receives the text and sends it to the translation service, which responds with the sign images.

Step 7 – Returning Images to the Backend  
The generated or retrieved images are sent back to the backend.

Step 8 – Sending Images to the Frontend  
The backend forwards the list of images to the frontend, which prepares the interface for the user to perform the signs.

Step 9 – Capturing User Execution  
The frontend activates the camera and starts capturing the signs performed by the user based on the received images.

Step 10 – Sending the Video for Analysis  
The captured video is sent to the backend, which forwards it to the sign recognition service.

Step 11 – Processing the Signs  
The recognition service analyzes the video frames and returns a list of recognized signs.

Step 12 – Preparing the Response  
The backend receives the identified signs and prepares the result for comparison.

Step 13 – Comparing with the Original Input  
The system compares the signs performed by the user with the original text input for verification.

Step 14 – Final Feedback to the User  
The frontend displays which signs were performed correctly and which need adjustments, based on the processing results.

