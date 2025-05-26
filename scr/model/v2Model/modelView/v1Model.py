import cv2
import numpy as np
import mediapipe as mp
import tensorflow as tf
from sklearn.preprocessing import LabelEncoder
import joblib
import matplotlib.pyplot as plt
from collections import deque

# Carregar modelo e label encoder
model = tf.keras.models.load_model("./weights/modelo_libras_lstm.h5")
le = joblib.load("./weights/label_encoder_libras.pkl")

# MediaPipe Hands e Drawing
mp_hands = mp.solutions.hands
mp_drawing = mp.solutions.drawing_utils
hands = mp_hands.Hands(static_image_mode=False,
                       max_num_hands=1,
                       min_detection_confidence=0.7)

# Função para extrair os keypoints e landmarks
def extract_keypoints_and_draw(frame):
    frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    result = hands.process(frame_rgb)

    keypoints = None
    if result.multi_hand_landmarks:
        for hand_landmarks in result.multi_hand_landmarks:
            # Desenhar landmarks na imagem (pose estimation visual)
            mp_drawing.draw_landmarks(frame, hand_landmarks, mp_hands.HAND_CONNECTIONS)

            # Extrair keypoints para o modelo
            keypoints = []
            for lm in hand_landmarks.landmark:
                keypoints.extend([lm.x, lm.y, lm.z])
            break  # Só pega uma mão

    return keypoints, frame

# Captura da webcam
cap = cv2.VideoCapture(1)

sequence = deque(maxlen=15)
predictions = []

print("📹 Iniciando captura da webcam. Pressione 'q' para sair.")

while cap.isOpened():
    ret, frame = cap.read()
    if not ret:
        break

    keypoints, annotated_frame = extract_keypoints_and_draw(frame)
    if keypoints:
        sequence.append(keypoints)

        if len(sequence) == 15:
            input_seq = np.expand_dims(sequence, axis=0)
            pred = model.predict(input_seq, verbose=0)
            pred_class = np.argmax(pred)
            pred_label = le.inverse_transform([pred_class])[0]
            predictions.append(pred_label)

            # Exibe a predição na imagem
            cv2.putText(annotated_frame, f"Letra: {pred_label}", (10, 50),
                        cv2.FONT_HERSHEY_SIMPLEX, 1.5, (0, 255, 0), 3)

    cv2.imshow("Reconhecimento de Libras + Pose Estimation", annotated_frame)

    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

# Liberação de recursos
cap.release()
cv2.destroyAllWindows()

# Exibir histórico de predições
print("🔤 Predições registradas:")
print(predictions)

# Exibir gráfico
plt.figure(figsize=(12, 3))
plt.plot(predictions, marker='o')
plt.xticks(rotation=45)
plt.title("Sequência de Predições (Tempo Real)")
plt.xlabel("Janela de sequência")
plt.ylabel("Classe prevista")
plt.grid(True)
plt.show()

if predictions:
    print(f"✅ Última letra identificada: {predictions[-1]}")
