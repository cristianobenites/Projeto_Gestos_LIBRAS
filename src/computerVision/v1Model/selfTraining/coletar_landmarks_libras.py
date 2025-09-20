import cv2
import mediapipe as mp
import pandas as pd
import os

# Configurações iniciais
mp_hands = mp.solutions.hands
mp_drawing = mp.solutions.drawing_utils
hands = mp_hands.Hands(static_image_mode=False,
                       max_num_hands=1,
                       min_detection_confidence=0.7)

# Lista para armazenar os dados
dados = []

# Inicializa webcam
cap = cv2.VideoCapture(1)
print("PRESSIONE UMA TECLA (A-Z) PARA SALVAR O GESTO. Pressione 'ESC' para sair.")

while True:
    ret, frame = cap.read()
    if not ret:
        continue

    frame = cv2.flip(frame, 1)
    imagem_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    resultado = hands.process(imagem_rgb)

    if resultado.multi_hand_landmarks:
        for hand_landmarks in resultado.multi_hand_landmarks:
            mp_drawing.draw_landmarks(frame, hand_landmarks, mp_hands.HAND_CONNECTIONS)

            # Prepara os dados do frame
            frame_dados = []
            for lm in hand_landmarks.landmark:
                frame_dados.extend([lm.x, lm.y, lm.z])  # 3 coordenadas por ponto

    cv2.imshow("Coletor de Libras", frame)

    key = cv2.waitKey(1) & 0xFF
    if key == 27:  # ESC para sair
        break
    elif resultado.multi_hand_landmarks and chr(key).upper() in "ABCDEFGHIJKLMNOPQRSTUVWXYZ":
        letra = chr(key).upper()
        print(f"[INFO] Gesto '{letra}' salvo!")
        frame_dados.append(letra)
        dados.append(frame_dados)

# Salva os dados em um CSV
cap.release()
cv2.destroyAllWindows()
hands.close()

df = pd.DataFrame(dados)
colunas = [f"x{i}" if i % 3 == 0 else f"y{i//3}" if i % 3 == 1 else f"z{i//3}" for i in range(63)]
colunas.append("label")
df.columns = colunas

os.makedirs("dados_libras", exist_ok=True)
df.to_csv("dados_libras/landmarks_libras.csv", index=False)
print("✅ Dados salvos em: dados_libras/landmarks_libras.csv")
