---
title: Computer Vision Model V2
sidebar_position: 2
---

## Sobre

Descrição da primeira versão de identificação/classificação de alfabeto de libras com visão computacional. As seções a seguir descrevem com detalhamento cada etapa do processo até a identificação.

## Dataset
Foi escolhido o dataset chamado "Detecção de Sinais em Libras", oriundo do Kaggle, disponível em: https://www.kaggle.com/code/allanpardinho/detec-o-de-sinais-em-libras.

Nesta fonte, cada letra do alfabeto possui entre 500 e 600 imagens. Porém, ao realizar o treinamento com este dataset, foi verificado pouca diversidade entre as imagens. A ausencia de diversidade como angulações diferentes das mãos, imagens invertidas, sinal com as mãos com captura longe e perto, falta de qualidade (iluminação e pixelagem aparente) faz com que a detecção não seja extremamente precisa, tendo demora de identificação, confusões de letras e muitas vezes a não detecção e classificação do sinal, por mais que esteja feito de maneira correta.

Este deslumbre foi importante para recorrer a datasets mais variados e até mesmo planos de contribuição com imagens próprias para tornar o dataset mais rico, logo, tornando o modelo mais preciso.

## Modelo e treinamento

### Recursos necessários
Foi utilizado os seguintes recursos e arquitetura/algoritmos:
* Google Colab com rodagem em CPU
* Mediapipe (biblioteca de classificação) que utiliza Pose Estimation (KeyPoints)
* OpenCV (biblioteca de visão computacional)
* Modelo de RNN com arquitetura Long Short Term Memory (LSTM)

### Modelo de RNN
O modelo de RNN treinado foi um modelo "simples" de modo arquitectural, pois utiliza-se as configurações abaixo:

``` model = Sequential([ Dense(128, activation='relu', input_shape=(X.shape[1],)), ```
``` Dense(64, activation='relu')Dense(y_categorical.shape[1], activation='softmax')]) ``` 
``` model.compile(optimizer='adam', loss='categorical_crossentropy', metrics=['accuracy']) model.fit(X_train, y_train, epochs=100, validation_data=(X_test, y_test))``` |

Este modelo foi suficiente e essencial para a detecção. O treinamento foi salvo em um harquivo .h5 com enconder .pkl. Esses arquivos estão disponíveis na pasta "weights" em modelView. Salvar estes arquivos facilitou o processo de teste e melhoria, visto que evita o processo de treinar mais de uma vez, o que leva muito tempo.
O treinamento com o modelo de arquitetura citado anteriormente e com o dataset que contém mais de 500 imagens por letra de A-Z, exigiu mais de 1 hora via Google Colab com uso de CPU. O modelo de treinamento foi então exportado para ser rodado localmente para possibilitar a integração com câmera em tempo real.

### Detecção de sinais com webcam
Foi utilizado webcam para garantir uma melhor qualidade da câmera que facilita a detecção no momento em que o sinal em libras é feito. Abaixo está o link de como o modelo está performando atualmente.

<iframe width="560" height="315" src="https://www.youtube.com/embed/2CPCxpRo4M8?si=s8t9uC3MjK6WNnfA" title="YouTube video player" frameborder="0" allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture; web-share" referrerpolicy="strict-origin-when-cross-origin" allowfullscreen></iframe>

Link: https://www.youtube.com/watch?v=2CPCxpRo4M8

Ao assistir o vídeo, é possível notar que há pequenos delays e confusões com letras quando o sinal é mudado bruscamente.

Antes deste modelo final, foi testado outros meios, como identificação por imagem em que 15 imagens com o mesmo sinal (letra) deveria ser inputada para posteriormente ser processada e prevista. Neste caso foi utilizado algoritmo de pose estimation a mão e posteriormente foi testado com vídeo que logo foi alterado para ser em tempo real (câmera e rodagem local). O notebook abaixo refere-se aos códigos de teste e é onde encontra-se também o modelo de RNN que foi salvo e utilizado nesta versão atual:
https://colab.research.google.com/drive/1X0Q6D6ThWacqXZmpuHZ2Hfp2apYim7qE?usp=sharing

## Próximos passos
É observado que muitas melhorias ainda devem ser feitas para melhorar a perfomance do modelo, durante as gravações percebe-se muito esforço para que os sinais sejam detectados. Desse modo, os passos abaixo foram mapeados para alcançar um modelo mais robusto e melhor identificação de libras.
* Diversificar o dataset (incluir diferentes ângulações e posições);
* Teste com modelos como CNN e aplicação mais robusta com Hand Pose Estimation;
* Além do alfabeto, trabalhar com um vocabulário com poucas palavras para intuito de testes
