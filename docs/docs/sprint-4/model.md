---
title: Computer Vision Model with CNN
sidebar_position: 2


---




### Métricas de desempenho
| Modelo | Acurácia | F1-Score |
|--------|----------|----------|
| MLP    | 0.996     | X    |
| RNN    | 0.994     | X    | 
| CNN    | 0.976     | A implementar    |


### Configurações dos modelos
| Modelo | Camadas Ocultas | Neurônios por Camada | Função de Ativação | Otimizador |
|--------|------------------|-----------------------|---------------------|-------------|
| MLP    | 2                | 128 (1ª camada), 64 (2ª camada)                   | ReLU (1ª e 2ª camada)                | Adam        |
| RNN    | 2 (LSTM)         | 64                    | tanh                | RMSprop     |
| CNN    | 3 (Conv2D + Pool)| 32, 64, 128           | ReLU                | Adam        |

