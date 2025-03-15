from ultralytics import YOLO
import cv2
import os
import time

# Path to the model
modelPath = "../weights/v1/best.pt"
modelAbsolutePath = os.path.abspath(modelPath)

# Load the model
try:
    model = YOLO(modelAbsolutePath)
except Exception as e:
    print(f"Error loading model: {e}")
    exit()

# Access the camera
camera = cv2.VideoCapture(1)

# Set camera resolution and FPS
camera.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
camera.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
camera.set(cv2.CAP_PROP_FPS, 30)

# Verify if the camera is opened
if not camera.isOpened():
    print("Could not open camera")
    exit()

print("Press 'q' to quit")

try:
    # Read the frames from the camera
    while True:
        start_time = time.time()
        ret, frame = camera.read()
        if not ret:
            print("Can't receive frame (stream end?). Exiting ...")
            break

        # Detect the pose in the frame
        results = model.predict(source=frame, save=False, conf=0.5)

        # Plot the pose in the frame
        annotatedImage = results[0].plot()

        # Display the annotated image
        cv2.imshow("Annotated Image", annotatedImage)

        # Calculate and display FPS
        end_time = time.time()
        fps = 1 / (end_time - start_time)
        print(f"FPS: {fps:.2f}")

        # Exit on 'q' key press
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break
except Exception as e:
    print(f"An error occurred: {e}")
finally:
    # Release the camera and close windows
    camera.release()
    cv2.destroyAllWindows()
