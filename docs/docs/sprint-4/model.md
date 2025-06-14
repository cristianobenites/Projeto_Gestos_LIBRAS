---
title: Computer Vision Model with CNN
sidebar_position: 2


---




### Métricas de desempenho
| Modelo | Acurácia | F1-Score |
|--------|----------|----------|
| MLP    | 0.996     | x    |
| RNN    | 0.994     | x    | 
| CNN    | 0.976     | A implementar    |


### Configurações gerais dos modelos

#### Camadas
Multilayer Perceptron (MLP)
| Camada          | Tipo    | Nº de Neurônios    | Função de Ativação |
| --------------- | ------- | ------------------ | ------------------ |
| 1ª Oculta       | Dense | 128                | ReLU             |
| 2ª Oculta       | Dense | 64                 | ReLU             |
| Camada de Saída | Dense | N classes (ex: 26) | Softmax          |


Recurrent Neural Network (RNN)
| Camada          | Tipo      | Nº de Neurônios | Função de Ativação             |
| --------------- | --------- | --------------- | ------------------------------ |
| 1ª Oculta       | LSTM    | 128             | interna (tanh + sigmoid gates) |
| 2ª Oculta       | Dropout | taxa de 0.3     | x                             |
| 3ª Oculta       | LSTM    | 64              | interna (tanh + sigmoid gates) |
| 4ª Oculta       | Dense   | 32              | ReLU                           |
| Camada de Saída | Dense   | N classes       | Softmax                        |

Convolutional Neural Network (CNN)
| Camada          | Tipo           | Nº de Filtros / Neurônios | Função de Ativação |
| --------------- | -------------- | ------------------------- | ------------------ |
| 1ª Oculta       | Conv1D       | 64 filtros, kernel 3      | ReLU               |
| 2ª Oculta       | MaxPooling1D | pool\_size = 2            | x                  |
| 3ª Oculta       | Conv1D      | 128 filtros, kernel 3     | ReLU               |
| 4ª Oculta       | MaxPooling1D | pool\_size = 2            | x                  |
| 5ª Oculta       | Flatten      | -                         | x                  |
| 6ª Oculta       | Dense      | 64 neurônios              | ReLU               |
| 7ª Oculta       | Dropout      | taxa = 0.5                | x                  |
| Camada de Saída | Dense       | N classes (ex: 26)        | Softmax            |

#### Configurações Gerais
| Configuração         | **MLP**                                      | **RNN (LSTM)**                             | **CNN**                                   |
| -------------------- | -------------------------------------------- | ------------------------------------------ | ----------------------------------------- |
| **Tipo de Modelo**   | Perceptron Multicamadas (Dense)            | Rede Recorrente com LSTM                   | Rede Neural Convolucional (Conv1D)      |
| **Entrada**          | Vetor de 63 floats (21 landmarks × 3 coords) | Sequência temporal de vetores de keypoints | Vetor de 63 floats (reshape para (63, 1)) |
| **Função de Perda**  | categorical_crossentropy                   | sparse_categorical_crossentropy          | categorical_crossentropy                |
| **Otimizador**       | adam                                       | adam                                     | adam                                    |
| **Épocas**           | 100                                          |  100     | 100   |
| **Métrica**          | accuracy                                  | accuracy                                 | accuracy                                |

**Observação**: o ambiente de treinamento utilizado foi a GPU A100 por ser mais potente e rápida que as demais GPUs.

Futuramente, será implementado métricas como F1-Score e técnicas como data augmentation que complementam o modelo. Modelos como MLP e RNN, logo nas primeiras rodagens apresentaram possíveis Overfitting, pois a acurácia de ambos apresentavam 99%, mas não conseguiam identificar corretamente os sinais. Além disso, por serem modelos mais simples comparado a CNN que obteve resultados melhores apesar da acurácia menor, foi um detalhe que explica a menor qualidade na identificação dos sinais. Esses aspectos foram levantados após pesquisas de artigos científicos e comparação entre modelos diferentes, indo além da prática de implementar e treinar no Google Colab. Desse modo, foi feita a seguinte tabela comparativa:
| Modelo               | Pontos Fracos no Contexto                                                                                                                          | Resultado comparativo                                                                                                                   |
| -------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------- |
| **MLP** (Perceptron) | Trata os dados como vetores planos. Ignora a **estrutura espacial** entre os pontos da mão e não capta relações locais.                             | CNNs exploram **padrões espaciais locais** (ex: dedo curvado, dedo aberto), mesmo com dados vetoriais, quando reshape para (63,1).            |
| **RNN (LSTM)**       | É ótima para sequências **temporais**, mas neste caso os dados são **estáticos** (uma imagem = um frame). | CNNs são melhores para **dados espaciais e estruturados**, mesmo quando 1D. Enquanto isso, o RNN pode supercomplicar e aprender padrões. |
| **CNN**              | Consegue extrair relações locais entre os landmarks ao aplicar filtros convolucionais.                      | É o mais apropriado ao identificar **padrões espaciais** em estruturas regulares como mãos, mesmo quando os dados são em formato 1D (reshape).          |

Portanto, a CNN é o modelo que será adotado por apresentar excelentes resultados, tendo uma arquitetura mais robusta e apropriada para o propósito do projeto, além de demonstrar maior potencial ao olhar para um modelo mais avançado que vá além da identificação de letras do alfabeto, como palavras/frases.