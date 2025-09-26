---
title: Architecture
sidebar_position: 2
---

# Architecture

## 1. Introduction to Architecture

This section presents an initial overview of the solution's architecture, defining the problem, the technical objectives, and the principles guiding design decisions. The solution was designed to operate end-to-end, from data capture and processing (computer vision and/or content generation) to front-end functionality delivery, while maintaining performance, security, and scalability in both academic and corporate use cases.

At the conceptual level, the architecture integrates: (i) a client application layer (web and/or mobile) responsible for the user interface; (ii) a services layer (APIs) that orchestrates business rules, authentication/authorization, and integration with specialized components; (iii) AI/Computer Vision modules for real-time inference (e.g., hand detection, gesture/handwriting recognition, and validations); (iv) data layers (transactional and object storage) for persisting events, results, and artifacts; and (v) observability and governance (logs, metrics, auditing, security, and compliance). This composition allows for isolating responsibilities, facilitating independent component evolution, and supporting varying traffic volumes without perceptible degradation to the end user.


Architectural objectives (summary):

1. Reliability and performance: low inference latency and responsive APIs under variable load.

2. Scalability: horizontal scalability where it makes sense (services and inferences), with edge and cloud support.

3. Security and compliance: data protection, audit trails, and LGPD compliance.

4. Scalability: decoupling between UI, services, and models, enabling rapid improvement cycles.

From an architectural perspective, we adopt a modular, service-oriented approach (REST/gRPC where applicable) and clean/hexagonal architecture practices in the backends, allowing provider replacement (e.g., object storage or queue swapping) without impacting the domain. The data and AI pipeline is designed to support both synchronous (real-time) and asynchronous (batch/event processing) inference, depending on the use case.


Regarding constraints and assumptions, we consider (a) the need to operate in heterogeneous environments (from edge devices to public clouds), (b) varying network availability and latency, and (c) maintaining predictable costs, which guides decisions such as result caching, circuit breakers, and rate limiting for critical services.

To anchor the technical narrative to the high-level diagram, Figure 1 presents the composition and relationships between the main architectural blocks. In the following sections, each block will be detailed, always listing its responsibilities, technologies employed, and data flows.

![alt text](<../assets/Arquitectura Web.png>)
Figura 1

## 2. Architectural Overview

The proposed architecture is organized into well-defined layers and domains, comprising an ecosystem that ranges from the user interface to AI inference and data persistence. At a high level, the solution consists of: (i) Client Application (Web/Mobile), which captures interactions and provides real-time feedback; (ii) Business Services exposed via APIs (authentication, session management, content, and metrics); (iii) AI/Computer Vision Service, responsible for frame processing, landmark extraction, and temporal classification; (iv) Data Layer (relational database, object storage, and cache); and (v) Observability and Security, ensuring operational reliability, auditability, and compliance with the LGPD. This arrangement favors loose coupling, horizontal scalability, and independent component evolution.

The Client Application communicates with the APIs via HTTP/REST for control operations (login, session start/end, history query) and via WebSocket for reactive channels (inference feedback and video annotations). When capturing locally (device camera), frames are preprocessed on the client (resizing, normalization, frame skipping) and sent to the AI/Vision Service in temporal batches. When capturing on an edge node (e.g., a Raspberry Pi or dedicated workstation), that node performs the same preprocessing and publishes events to the inference service, mitigating network latency and freeing up client resources.


The AI/Computer Vision Service implements a three-stage pipeline: detection/extraction (e.g., hand landmarks), temporal sequence aggregation, and classification (e.g., LSTM/TCN for recognizing letters/gestures). This service exposes two interfaces: a synchronous one for immediate return of results (real time) and an asynchronous one, mediated by a queue or event stream, for batch processing and further analysis. The outputs (predicted class, confidence, timestamps, optional heatmaps) are sent to the client via the WebSocket channel and recorded in the data layer for traceability, accuracy metrics, and analytics.

The Business Services Layer adopts a clean/hexagonal architecture: use cases encapsulate domain rules (session creation, model versioning, retention policies), while adapters implement integrations (repositories, storage providers, messaging providers). An API Gateway/BFF can mediate calls, consolidating responses and applying rate limiting, circuit breakers, and caching policies per client profile. This design simplifies application consumption and allows for optimized payloads, reducing perceived latency.

The Data Layer combines a relational database for business entities (users, sessions, inference events, content catalogs) with object storage for media and artifacts (images, videos, model checkpoints, reports). An in-memory cache (e.g., for tokens, feature flags, recent results) reduces database load and improves throughput. Every relevant change generates audit trails and telemetry (structured logs, performance metrics, distributed traces), consumed by observability dashboards and SRE alerts.


From a deployment perspective, services are containerized and run in Orchestrator (production environment) or Compose (development/lab environment). Scalability decisions are granular: the AI ​​layer scales based on GPU/CPU demand, the API layer scales based on RPS/latency, and the data layer scales based on read replicas and partitioning when applicable. The model lifecycle (version, canary rollout, rollback) is controlled by metadata and feature flags, without interrupting operations.

![alt text](../assets/request.png)

## 2. Architecture Layers (with API Contracts)

Below, we describe the main layers and their external contracts. We begin with the Backend/Gateway (BFF/API Gateway), which exposes unique routes to the frontend and orchestrates calls to the ChatBot Service, Image Search, and Computer Vision microservices. Where applicable, we indicate where to insert figures from the diagram to aid in reading.

### 2.1 Backend / Gateway (BFF)

The Gateway consolidates authentication, validation, rate-limiting, caching, and response translation, reducing the coupling of the front end with internal services.

![alt text](../assets/backend.png)

**(a)** Analyze message and separate by letters

Request: `POST /api/v1/message`
Headers: Content-Type: application/json
Body (exemplo):

```
{ "message": "amor" }
```

- Response 200 (exemplo):

```
{ "message": ["a", "m", "o", "r"] }
```
- Erros: `400` (payload inválido), `500` (erro interno).

**(b)** Search images by list of letters

Request: `POST /api/v1/images/search`
Body (exemplo):

```
{ "list_of_letters": ["a", "m", "o", "r"] }
```

- Response 200 (exemplo):

```
{
  "image_url": [
    "bucketImage1",
    "bucketImage2",
    "bucketImage3"
  ]
}
```
- Erros: `400`, `404` (nenhum resultado), `500`.

**(c)** Start/Capture Vision Service Capture

Request: `POST /api/v1/capture`
Body (exemplo):

```
{ "action": "start" }   // valores aceitos: "start" | "stop"
```

- Response 200 (exemplo):

```
{ "status": "ok" }
```
- Erros: `409` (já em execução), 500.

**(d)** Video/frame stream (real time)
Request: `GET /api/v1/stream`
Resposta: fluxo contínuo (ex.: `multipart/x-mixed-replace` MJPEG ou WebSocket/SSE, conforme implementação).

Erros: `503` (serviço indisponível).

**(e)** Current prediction (label + trust)
Request: `GET /api/v1/predict`
Response 200 (exemplo):

```
{
  "status": "ok",
  "prediction": {
    "label": "letra_identificada",
    "confidence": 0.92
  },
  "message": "Foi identificado a letra \"letra_identificada\" com confiança 92%"
}
```

- Erros: 204 (sem predição no momento), 500.

### 2.2 Chatbot Service

Service responsible for tokenize the user message in letters, applying standardization (accents, folding case) and domain rules.

![alt text](../assets/chatbot.png)

**(a)** Endpoint interno

Request: `POST /chatbot/message`
Body (exemplo):

```
{ "message": "amor" }
```

- Response 200 (exemplo):

```
{ "message": "amor" }
```

- Response 200 (exemplo):

```
{ "message": ["a", "m", "o", "r"] }
```

- Erros: `422` (validação), `500`.

### 2.3 Image Search

Receives the list of letters and returns handles or corresponding image urls in the bucket (useful for composing teaching material/feedback).

![alt text](../assets/Image.png)

**(a)** Endpoint interno

equest: `POST /image-search`
Body (exemplo):

```
{ "list_of_letters": ["a", "m", "o", "r"] }
```

- Response 200 (exemplo):

```
{
  "image_url": [
    "bucketImage1",
    "bucketImage2",
    "bucketImage3"
  ]
}
```

- Response 200 (exemplo):

```
{
  "image_url": [
    "bucketImage1",
    "bucketImage2",
    "bucketImage3"
  ]
}

```

- Erros: `404` (validação), `500`.

### 2.4 Computer Vision

Responsible for the capture, processing and classification of frames (eg Landmarks extraction, temporal aggregation and prediction of letters/gestures). Exposes endpoints for capture control, video stream and predictions.

![alt text](../assets/visoin.png)

**(a)** Capture control

Request: `POST /vision/stream/capture`  
Body (exemplo):

```
{ "action": "start" }   // valores aceitos: "start" | "stop"
```

- Response 200 (exemplo):

```
{ "status": "ok" }
```
- Erros: `409` (já em execução), `500`.

**(b)** Video Stream/Frames

Request: `GET /vision/stream`  
Answer: Continuous flow (eg MJPEG, Websocket or SSE).

- Erros: `503` (serviço indisponível).

**(c)** Current prediction

Request: `GET /vision/predict`  
Response 200 (exemplo):

```
{
    "status": "ok",
    "prediction": {
        "label": "letra_identificada",
        "confidence": 0.87
    },
    "message": "Foi identificado a letra \"letra_identificada\" com confiança 87%"
}
```
- Errors: `204` (no prediction at the moment),` 500`.

## 3. Data Flow in the Architecture

This section describes, end-to-end, how data moves through the ecosystem, from the user's interaction to the response presented in the interface. We've organized it into two macro-flows: (A) Text → Letters → Images and (B) Real-Time Computer Vision. In both, the Backend/Gateway acts as the orchestrator, standardizing contracts, appending a correlation_id to requests, and applying security policies, rate limiting, and caching.

**Flow A — Text → Letters → Images**

The front-end calls POST /api/v1/capture with ` {"action":"start"}`. The Gateway orchestrates the Computer Vision service to transition from the idle state to the capturing state. Subsequently, the front-end opens a GET /api/v1/stream request to receive annotated frames (e.g., via MJPEG, SSE, or WebSocket) and, in parallel, polls GET /api/v1/predict to obtain the current prediction (label and confidence score).

The vision service executes the processing pipeline (detection/landmarks → temporal aggregation → classification), updates the prediction buffer, and publishes the output. If the user terminates the session, a POST /api/v1/capture request with `{"action":"stop"}` transitions the service back to the idle state.

In the absence of detectable hands/gestures, the service returns a status message without a label, allowing the front-end to display feedback to the user without interrupting the video stream.

| Step | Actor               | Action and Route           | Description                                                                                     |
|-------|---------------------|----------------------------|-------------------------------------------------------------------------------------------------|
| 1     | Front-end           | POST /api/v1/message       | Sends the word/phrase provided by the user to the Gateway.                                      |
| 2     | Gateway             | -                          | Validates the payload, attaches a correlation_id, and forwards the request to the ChatBot Service. |
| 3     | ChatBot Service     | -                          | Normalizes the input text (removes accents, case folding).                                      |
| 4     | ChatBot Service     | RESPONSE                   | Returns the list of characters (e.g., [a, m, o, r]) to the Gateway.                             |
| 5     | Gateway             | POST /api/v1/images/search | Triggers the Image Search Service with the list of letters to search for images.                |
| 6     | Image Search Service| -                          | Returns the handles/URLs of the images (stored in the bucket) corresponding to each letter.     |
| 7     | Gateway             | RESPONSE                   | Sends the list of letters and the image URLs to the Front-end.                                  |
| 8     | Front-end           | -                          | Assembles the display (gallery, carousel) with the received images.                             |                            

**Flow B — Real-Time Computer Vision.**

Front-end chama POST /api/v1/capture com `{"action":"start"}`. O Gateway orquestra o Computer Vision para transitar do estado idle para capturing. Em seguida, o Front-end abre GET /api/v1/stream para receber frames anotados (ex.: MJPEG, SSE ou WebSocket) e, em paralelo, consulta GET /api/v1/predict para obter a predição corrente (rótulo e confiança). O serviço de visão executa o pipeline (detecção/landmarks → agregação temporal → classificação), atualiza o buffer de predições e publica a saída. Se o usuário encerrar, POST /api/v1/capture com `{"action":"stop"}` conduz o serviço ao estado idle. Em ausência de mãos/gestos detectáveis, o serviço retorna uma mensagem de status sem rótulo, permitindo ao Front-end exibir feedback ao usuário sem interromper o stream.

| Step | Actor | Action and Route | Description |
|-------|------|-------------|-----------|
| 1 | Front-end | `POST /api/v1/capture {"action":"start"}` | Starts the capture session. Gateway orchestrates Computer Vision to transition to `capturing` state. |
| 2 | Front-end | `GET /api/v1/stream` | Opens a streaming channel (MJPEG, SSE or WebSocket) to receive annotated video frames. |
| 3 | Front-end | `GET /api/v1/predict` | Queries in parallel the endpoint to receive the current prediction result (label and confidence). |
| 4 | Computer Vision | Pipeline Execution | Executes detection (→ temporal aggregation → classification). |
| 5 | Computer Vision | Output Publication | Updates the prediction buffer and returns the current prediction in `GET /predict`. If no hand is detected, returns status without label (e.g., 204). |
| 6 | Front-end | Feedback | Displays immediate gesture feedback (e.g., "Accuracy: 75%"). |
| 7 | Front-end | `POST /api/v1/capture {"action":"stop"}` | Ends the capture session. Gateway leads the service to `idle` state. |

## 5. Scalability and Maintenance
The architecture prioritizes elasticity with lightweight, stateless services where possible, enabling independent horizontal scaling by domain: BFF by RPS/latency, ChatBot and Image Search by throughput, and Computer Vision by CPU/GPU demand and FPS. Orchestration with containers (Kubernetes/Compose) uses autoscaling based on application and infrastructure metrics, plus short-term caches to reduce internal pressure. Observability (structured logs, metrics, tracing, SLOs, and runbooks) supports secure growth and operational response.

Evolutionary maintenance occurs via CI/CD with automated tests (unit/contract/load), canary/blue-green deploys, model versioning, and feature flags, allowing rollout/rollback without downtime. Resilience is reinforced by retries with jitter, idempotence in control operations, graceful degradation, and a DR plan (backups, read replicas, artifact versioning). Operational security includes secret rotation, IAM policies, rate limiting, and circuit breakers. Finally, cost-performance is optimized with on-demand GPU scaling, controlled pre-warming, and migration of intensive loads to asynchronous pipelines during cheaper windows.

## 6. Final Considerations

The described architecture solidifies a modular, scalable, and observable solution for real-time experiences involving computer vision and supporting services (text tokenization and image search). The separation between the Frontend, Backend/Gateway, and specialized microservices (ChatBot Service, Image Search, and Computer Vision) reduces coupling, facilitates independent evolution, and allows for domain-specific scaling decisions (RPS/latency for APIs; CPU/GPU and FPS for inference). The data and AI pipeline was designed to operate in both synchronous mode (low latency, continuous feedback) and asynchronous mode (higher-cost processing), preserving interface responsiveness even under traffic peaks.

From a non-functional quality perspective, the solution addresses the pillars of performance, security, and reliability: the Gateway enforces authentication/authorization, rate limiting, and caching; observability (structured logs, metrics, and distributed tracing) offers end-to-end traceability via a correlation_id; and the resilience plan includes retries with jitter, idempotence in control operations, and graceful degradation when no hands are detected or when vision services are warming up. LGPD (Brazil's General Data Protection Law) is considered from the outset, with minimization of personal data, controlled retention, and versioning of artifacts (models and media) in object storage.

Evolutionary maintenance is supported by CI/CD with automated tests and low-risk deployment strategies (canary, blue-green), in addition to model versioning and feature flags for selective activation of new behaviors. This arrangement fosters a continuous improvement cycle: it is possible to iterate on the classifier (e.g., temporal sequence adjustments, fine-tuning), introduce new services (e.g., pedagogical recommendation), and swap infrastructure providers without impacting the domain, thanks to the use of ports and adapters (clean/hexagonal architecture).

In summary, the architecture offers a robust and extensible foundation for the gesture/letter recognition use case and adjacent functionalities, maintaining portability (edge/cloud), cost control (on-demand GPU scaling), and operational governance (SLOs and runbooks). The prioritized next steps include: (i) deepening MLOps with model registry and continuous accuracy evaluation in production; (ii) expanding load testing and chaos engineering to validate reliability limits; and (iii) evolving the data catalog and monitoring bias/representativeness of the vision dataset.