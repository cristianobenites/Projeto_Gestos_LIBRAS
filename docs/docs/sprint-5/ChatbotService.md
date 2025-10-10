---
title: Chatbot Service
sidebar_position: 1
---

# Chatbot Service

## 1. Visao Geral

O ChatBot Service é um microserviço responsável por processar mensagens textuais enviadas pelo usuário e normalizá-las linguisticamente, transformando o texto em uma estrutura detalhada que facilita etapas posteriores de interpretação semântica e busca de imagens.

Seu principal papel dentro da arquitetura é receber frases e palavras do usuário, realizar o pré-processamento de linguagem natural (NLP) e retornar uma resposta estruturada contendo:

1. Texto normalizado em formato neutro.

2. Lista de tokens (palavras).

3. Contagem de palavras e letras.

3. Separação detalhada das letras de cada token.

Esse processamento é essencial para alimentar o serviço subsequente de ImageSearch, responsável por buscar imagens relacionadas aos gestos de Libras correspondentes às palavras.

## 2. Arquitetura

O ChatBot Service faz parte de uma arquitetura modular baseada em microserviços, seguindo o padrão Clean Architecture / MVC.

**Fluxo de Comunicação**

1. Frontend (ChatBotMessage) envia um POST com o texto do usuário.

2. O backend recebe e encaminha o texto ao ChatBot Service.

3. O ChatBot Service processa a mensagem, normaliza o texto e retorna a estrutura JSON.

4. O backend envia a resposta ao serviço de ImageSearch, que utiliza as palavras processadas para buscar imagens correspondentes.

```
Frontend  →  Backend  →  ChatBot Service  →  Backend  →  ImageSearch
```

**Diagrama Simplificado**

```
User → ChatBotMessage → ChatBotService
                         ↓
                 Normalization Engine
                         ↓
             JSON estruturado com tokens e letras

```

## 3. Requisitos Técnicos

### 3.1.Requisitos Funcionais

1. Receber mensagens textuais em múltiplos idiomas (inicialmente Português).

2. Normalizar o texto removendo acentos, pontuações e conjugação verbal (ex: “amei” → “amar”).

3. Converter a frase em tokens (palavras separadas).

4. Gerar metadados sobre a mensagem, incluindo:

- Quantidade de palavras.

- Quantidade de letras.

- Letras que compõem cada palavra.

5. Retornar todos os dados em formato JSON padronizado.

### 3.2. Requisitos Não Funcionais

1. Desempenho: O serviço deve processar mensagens curtas (até 300 caracteres) com latência inferior a 100 ms.

2. Escalabilidade: Deve ser possível executar múltiplas instâncias em contêineres (Docker/Kubernetes).

3. Confiabilidade: Em caso de erro de entrada (mensagem vazia, tipo incorreto), retornar status 400 com mensagem explicativa.

4. Internacionalização: Suporte inicial para `lang: pt-BR`, podendo ser expandido para `en-US` e `es-ES`.

5. Observabilidade: Logging estruturado em JSON com nível de detalhe configurável.

6. Padrão RESTful: Comunicação via HTTP POST com Content-Type `application/json`.

### 3.3. Tecnologias Utilizadas

| Categoria          | Tecnologia              | Descrição                                                   |
| ------------------ | ----------------------- | ----------------------------------------------------------- |
| **Framework Web**  | FastAPI                 | Criação das rotas REST e documentação automática (Swagger). |
| **Linguagem**      | Python 3.12+            | Linguagem base do microserviço.                             |
| **Servidor**       | Uvicorn                 | Servidor ASGI de alto desempenho.                           |
| **NLP**            | SpaCy / NLTK            | Tokenização, lematização e normalização morfológica.        |
| **Infraestrutura** | Docker                  | Empacotamento e implantação padronizada.                    |
| **Logs**           | Python Logging / Loguru | Registro de eventos e erros estruturados.                   |

### 3.4. Tratamento de Erros

| Código  | Descrição                   | Exemplo                                            |
| ------- | --------------------------- | -------------------------------------------------- |
| **200** | Sucesso                     | Requisição processada corretamente.                |
| **400** | Erro de Payload             | `{"error": "Campo 'message' ausente ou inválido"}` |
| **415** | Tipo de mídia não suportado | Quando o body não é JSON.                          |
| **500** | Erro interno                | Falha inesperada durante a normalização.           |

## 4. Payloads (Exemplo de Requisição e Resposta)

### 4.1. POST /chatbot/message

**BODY**
```
{
  "message": "Eu amei comer isso.",
  "lang": "pt-BR"
}
```
**RESPONSE**

```
{
  "status": "ok",
  "statusCode": 200,
  "normalization": {
    "neutralText": "eu amar comer isso",
    "tokens": ["eu", "amar", "comer", "isso"],
    "lengthWords": 4,
    "lengthLetters": 14,
    "lettersByToken": [
      ["e","u"],
      ["a","m","a","r"],
      ["c","o","m","e","r"],
      ["i","s","s","o"]
    ]
  }
}
```

## 5. Comportamento Esperado

O comportamento do ChatBot Service segue uma sequência lógica de etapas internas, desde o recebimento da mensagem até a entrega da resposta final normalizada. Cada etapa tem uma função específica, garantindo consistência, clareza e estrutura padronizada no retorno.

### 5.1. Etapas Internas do Processamento

1. Recepção da Requisição

- O serviço recebe um corpo JSON com o campo message e, opcionalmente, lang.

- Valida o formato e o tipo dos dados. Caso o campo esteja ausente, retorna erro 400.

2. Pré-processamento do Texto

- Remove pontuações, acentos e caracteres especiais.

- Converte todas as letras para minúsculas para padronização.

Exemplo:

```
Entrada: "Eu amei comer isso."
Saída: "eu amei comer isso"
```

3. Normalização Linguística (Lematização)

- O texto é convertido para sua forma neutra, substituindo verbos conjugados pela forma infinitiva:

  - “amei” → “amar”

  - “gostando” → “gostar”

  - “falei” → “falar”

- Resultado: "eu amar comer isso"

4. Tokenização

- Divide o texto em palavras (tokens) para permitir análises mais específicas:
```
["eu", "amar", "comer", "isso"]
```

5. Análise Estatística da Frase

- Calcula o total de palavras (lengthWords) e letras (lengthLetters).

Exemplo:
```
lengthWords = 4  
lengthLetters = 14
```

6. Separação Detalhada de Letras por Token

- Cada token é dividido letra a letra, retornando uma lista aninhada:
```
[["e","u"], ["a","m","a","r"], ["c","o","m","e","r"], ["i","s","s","o"]]
```

7. Construção da Resposta Final

- Todos os resultados são encapsulados em um JSON padronizado com status HTTP 200 e metadados do processamento.

## 6. Próximos Passos e Extensões Futuras

1. Adicionar suporte multilíngue com detecção automática de idioma.

2. Integração com APIs de NLP externas (AWS Comprehend, Gemini, OpenAI).

3. Implementar logs com rastreamento distribuído (trace ID).

4. Adicionar testes unitários e de integração com JUnit4/Pytest.

5. Suporte a fila assíncrona (RabbitMQ / Redis Streams) para mensagens de alta frequência.