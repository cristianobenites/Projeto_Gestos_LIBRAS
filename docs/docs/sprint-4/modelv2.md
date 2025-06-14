---
title: Computer Vision Model V2
sidebar_position: 2
---

## About

Esta versão aprimorada do modelo de reconhecimento do alfabeto da Língua Brasileira de Sinais (Libras) utiliza visão computacional e aprendizado profundo para melhorar a acurácia na identificação de gestos. A V2 foi desenvolvida com base nas limitações encontradas na primeira versão do modelo, resultando em uma melhora significativa na identificação em tempo real, especialmente para gestos semelhantes.

<iframe width="560" height="315" src="https://www.youtube.com/embed/8nGLsjrdiNc?si=PzXuBeaOkCrnqwPU" title="YouTube video player" frameborder="0" allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture; web-share" referrerpolicy="strict-origin-when-cross-origin" allowfullscreen></iframe>


## Contextualização

A primeira versão do modelo RNN foi capaz de processar sequências de keypoints geradas pelo MediaPipe, mas apresentava dificuldades em diferenciar letras com gestos muito parecidos (como "M", "N" e "T"). Além disso, o uso de datasets públicos pouco variados limitava a generalização do modelo, resultando em baixa precisão ao vivo.

Na versão atual (V2), foi implementado um modelo mais robusto e eficiente, baseado em camadas densas (MLP/CNN híbrido), que aproveita os últimos keypoints capturados, com uma sequência de 15 frames para cada previsão. O modelo atinge agora mais de 60% de precisão em tempo real, uma melhoria considerável frente aos resultados anteriores.

## Dataset

O modelo ainda utiliza como base o dataset "Detecção de Sinais em Libras" do Kaggle (https://www.kaggle.com/code/allanpardinho/detec-o-de-sinais-em-libras), mas já sinaliza a necessidade urgente de criar um dataset próprio, com maior diversidade de amostras — incluindo ângulos diferentes, distâncias variadas, iluminação heterogênea e participantes diversos — para garantir generalização e acurácia superiores.

## Ferramentas Utilizadas

- **Google Colab (CPU)**
- **MediaPipe Hands**: extração de keypoints das mãos.
- **OpenCV**: manipulação de vídeo e captura da webcam.
- **TensorFlow/Keras**: implementação do modelo.
- **Matplotlib**: visualização das predições ao longo do tempo.
- **Scikit-learn (LabelEncoder)**: para codificação das classes.
- **Joblib**: serialização do encoder.

## Arquitetura do Modelo

Na versão atual, um modelo MLP/CNN simples foi utilizado com os seguintes parâmetros:

```python
model = Sequential([
    Dense(128, activation='relu', input_shape=(X.shape[1],)),
    Dense(64, activation='relu'),
    Dense(y_categorical.shape[1], activation='softmax')
])
model.compile(optimizer='adam', loss='categorical_crossentropy', metrics=['accuracy'])
```

Esse modelo foi treinado com as imagens convertidas em keypoints (sequências de landmarks extraídas via MediaPipe), considerando os últimos 15 frames para estabilizar a previsão.

## Treinamento do Modelo

O processo de treinamento do modelo V2 foi realizado utilizando sequências de keypoints extraídas de vídeos com sinais do alfabeto em Libras. Esses keypoints foram capturados com o MediaPipe e organizados em janelas de 15 frames, o que permitiu capturar a movimentação da mão ao longo do tempo — fundamental para diferenciar gestos visuais semelhantes.

### Estrutura dos Dados

Cada amostra de entrada para o modelo consiste em uma sequência de 15 vetores, onde cada vetor representa as coordenadas `(x, y, z)` dos pontos de referência (landmarks) da mão. Esses vetores foram achatados (flattened) para formar um único vetor de entrada para o MLP.

A saída (target) foi codificada com `LabelEncoder`, transformando as letras em valores numéricos e, posteriormente, em vetores one-hot com `to_categorical`.

### Configuração do Treinamento

- **Tamanho da janela de sequência**: 15 frames
- **Camadas do modelo**:
  - `Dense(128, relu)`
  - `Dense(64, relu)`
  - `Dense(num_classes, softmax)`
- **Função de perda**: `categorical_crossentropy`
- **Otimizador**: `Adam`
- **Épocas**: 100
- **Validação**: divisão entre treino e teste (80/20)

```python
model.fit(X_train, y_train, epochs=100, validation_data=(X_test, y_test))
```

## Resultados do Treinamento

- Acurácia de validação final próxima de 64%

- Tempo médio de treinamento: aproximadamente 45 minutos em CPU no Google Colab

- Arquivos gerados:

    - `modelo_libras_cnn.h5`: pesos do modelo treinado

    - `label_encoder_libras.pkl`: encoder para mapeamento das letras

Com o modelo treinado, foi possível utilizá-lo diretamente em tempo real na webcam, sem necessidade de reprocessamento ou reentreinamento, o que agilizou bastante a fase de testes.

## Considerações

Apesar dos bons resultados, foi notado que gestos muito semelhantes ainda geram confusão, o que reforça a limitação atual do dataset utilizado, além de gestos que precisam de movimentos como as letras J, X e Z. A precisão poderia ser ainda maior se houvesse maior diversidade nos dados de entrada, principalmente quanto a ângulos, iluminação e diferentes usuários.

O próximo passo será justamente coletar um dataset próprio, com foco na variedade real dos sinais e usuários, o que permitirá treinar modelos mais profundos (como CNNs 3D ou Transformers com embeddings temporais) com maior eficácia e generalização.

## Resultados

- Precisão superior a 60% em tempo real, com melhora evidente na diferenciação entre letras parecidas.

- Estabilidade nas previsões ao utilizar uma janela de 15 frames com deque.

- Integração com webcam usando OpenCV, permitindo testes reais com sinais em movimento.

- Detecção significativamente mais fluida em comparação ao modelo anterior baseado somente em RNN.

```
Limitação atual: ainda ocorrem erros quando há mudança brusca de sinais ou gestos muito semelhantes são realizados rapidamente. Esse problema será endereçado com a criação de um novo dataset mais robusto.
```

## Próximos Passos

- Criar um dataset próprio com maior variedade de pessoas, posições e condições de luz;

- Avaliar modelos mais complexos, como CNNs especializadas para gestos ou Transformer com embeddings espaciais;

- Ampliar a detecção para além do alfabeto, integrando palavras ou frases curtas;

- Trabalhar em feedback visual ao usuário, como mensagens ou acertos em tempo real durante o uso.

## Conclusão

A evolução do modelo para a V2 mostra um salto significativo na performance e robustez do sistema de reconhecimento de Libras, com especial atenção às dificuldades de diferenciação de letras semelhantes. A substituição da abordagem baseada exclusivamente em sequência (RNN) para um pipeline baseado em keypoints com janela deslizante, somado ao refinamento do treinamento, permitiu essa evolução. O próximo desafio será montar um dataset sob medida que reflita a diversidade do mundo real, garantindo a escalabilidade e aplicabilidade da solução.