---
title: Proof of Concept
sidebar_position: 1
---
# Proof of Concept

## Início do Desenvolvimento

O inicio do desenvolvimento foi focado em 2 frentes. A primeira foi a criaçcao de um modelo de visao computacional para reconhecimento do alfabeto em libras e a segunda foi a introduçao de um software open source para a traduçao de texto para libras.

### Modelo de Visao Computacional
O modelo de visão computacional foi desenvolvido utilizando a biblioteca OpenCV e a linguagem de programação Python. O processo de desenvolvimento envolveu várias etapas, desde a coleta e preparação dos dados até o treinamento e avaliação do modelo.

### Coleta e Preparação dos Dados
Para treinar o modelo, utilizamos um [dataset](https://universe.roboflow.com/elainesilva/alfabeto-em-libras-qrvnw/dataset/6) de imagens do alfabeto em libras. Este dataset contém imagens de diferentes letras do alfabeto em libras, capturadas em diversas condições de iluminação e ângulos. A preparação dos dados incluiu a normalização das imagens e a divisão do dataset em conjuntos de treinamento e teste.

### Treinamento do Modelo
O treinamento do modelo foi realizado no Google Colab, utilizando a GPU disponível (T4) para acelerar o processo. O modelo foi treinado por 10 épocas, com um tamanho de imagem de 640x640 pixels. Durante o treinamento. O modelo foi avaliado utilizando o conjunto de teste. O modelo alcançou uma acurácia de 65% no reconhecimento das letras do alfabeto em libras.

### Próximos Passos
Para melhorar a acurácia do modelo, planejamos aumentar o dataset com mais imagens e explorar técnicas de transferência de aprendizado utilizando modelos pré-treinados. Além disso, pretendemos otimizar os hiperparâmetros do modelo e utilizar recursos computacionais mais avançados para realizar um treinamento mais extensivo.

Em resumo, o desenvolvimento do modelo de visão computacional para reconhecimento do alfabeto em libras é um passo importante na criação de uma ferramenta que possa auxiliar na comunicação e inclusão de pessoas surdas. Continuaremos a trabalhar para melhorar a precisão e a eficiência do modelo.
### Vídeo Demonstrativo
Para visualizar o funcionamento do modelo de visão computacional, assista ao vídeo demonstrativo abaixo:

<iframe src="https://github.com/021Antonio/ComputerVisionForLibras/raw/refs/heads/main/docs/docs/assets/primeiroTesteDoModelo.mp4" width="640" height="480"></iframe>


