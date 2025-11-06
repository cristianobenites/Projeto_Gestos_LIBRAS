---
title: Bucket Service
sidebar_position: 1
---

# Bucket Service

## 1. Overview


Libras Bucket Service receives a normalization payload (language, type, and letter tokens), resolves the corresponding media (images/gifs/videos) stored on Google Cloud Storage (GCS), and returns the media as Base64.

It supports two strategies:

- WORDS (`type = "text"`): fetch a media per word (e.g., `ptbr/words/eu.png`).

- LETTERS (`type = "letter"`): fetch a media per letter grouped by their word (e.g., `ptbr/letters/e.png`, …).

**Language folders**

- `pt-br → ptbr/`

- `en-us → enus/`

**Folder layout**

```
<bucket>/
  ptbr/
    words/
      eu.png
      voce.png
    letters/
      a.png
      b.png
      ...
  enus/
    words/
    letters/

```

## 2. Architecture (Hexagonal)

**application/**

- `config/GcpConfig` — builds a `Storage` bean using a JSON Service Account file path (no OS env required).

- `controller/MediaController` — HTTP endpoints.

**domain/**

- `model/` — DTOs: `IncomingPayload`, `ResolveResponse`, `WordBlock`, `WordLetter`, `ItemResult`, enums `Strategy`, `Kind`.

- `service/ResolveMediaService` — core resolution logic (normalize lang/tokens, try extensions, group response).

**repository/**

- `MediaRepository` — port.

- `gcs/GcsMediaRepository` — adapter (uses the injected `Storage`).

**common/**

- `error/` — domain exceptions (e.g., `BadRequestException`, `NotFoundException`) and error handling.

## 3. Configuration

### 3.1 .env (used by GcpConfig via Dotenv)

Use either classpath: or an absolute path for the JSON credentials.

```
SERVER_PORT=8080
GCP_PROJECT_ID=libras-cloud-project
GCP_CREDENTIALS_PATH=classpath:credentials/libras-cloud-project.json
GCS_BUCKET=libras-bucket
RESOLVER_EXTENSIONS=png,jpg,jpeg,webp,gif,mp4,webm

```

## 4. Data Contracts

### 4.1 Request (IncomingPayload)

```json
{
  "status": "ok",
  "statusCode": 200,
  "langage": "pt-br",
  "type": "text",
  "normalization": {
    "neutralText": "eu gostar voce",
    "tokens": ["eu","gostar","voce"],
    "lengthWords": 3,
    "lengthLetters": 12,
    "lettersByToken": [
      ["e","u"],
      ["g","o","s","t","a","r"],
      ["v","o","c","e"]
    ]
  }
}

```

- `langage`: pt-br or en-us.

- `type`: "text" (WORDS strategy) or "letter" (LETTERS strategy).

- `lettersByToken`: grouped letters per word (order preserved).

### 4.2 Response (ResolveResponse)

When type = "letter", each word returns a list of letters with their media.
When type = "text", each word returns a single “pseudo-letter” representing the word media (keeps the same structure for the front).

```json
{
  "status": "ok",
  "statusCode": 200,
  "request": { "langage": "pt-br", "type": "letter" },
  "resolution": {
    "strategy": "LETTERS",
    "basePath": "ptbr/letters",
    "responseMode": "grouped-by-token"
  },
  "counts": { "requested": 7, "found": 7, "missing": 0 },
  "words": [
    {
      "token": "eu",
      "letters": [
        {
          "char": "e",
          "storageKey": "gs://libras-bucket/ptbr/letters/e.png",
          "mediaType": "image/png",
          "encoding": "base64",
          "sizeBytes": 14550,
          "data": "<BASE64…>"
        },
        {
          "char": "u",
          "storageKey": "gs://libras-bucket/ptbr/letters/u.png",
          "mediaType": "image/png",
          "encoding": "base64",
          "sizeBytes": 13900,
          "data": "<BASE64…>"
        }
      ]
    },
    {
      "token": "gostar",
      "letters": [ /* g, o, s, t, a, r … */ ]
    },
    {
      "token": "voce",
      "letters": [ /* v, o, c, e … */ ]
    }
  ],
  "missing": null
}

```

Notes

- status is "ok" or "partial" (206) when some tokens are missing.

- storageKey is always `gs://<bucket>/<objectName>`.

- Base64 is produced directly from GCS bytes (no re-encoding), so it’s stable across calls for the same object.

## 5. Resolution Rules

- 1. Language normalization

- `pt-br / ptbr / pt_br → ptbr`

- `en-us / enus / en_us → enus`

- 2. Token normalization

- lowercase, strip diacritics, remove non-alphanumeric:
`Á/ã/ç` → `a`, `voçê` → `voce`.

-  3. Path building

- `WORDS`: `{lang}/words/{wordToken}.{ext}`

- `LETTERS`: `{lang}/letters/{letterToken}.{ext}`

- 4. Extensions

- Tries in order from `assets.try-extensions`.

- 5. Case sensitivity

- GCS is case-sensitive. The service tries lowercase and UPPERCASE variants (e.g., `a.png` then `A.PNG`).

## 6. Endpoints
`POST /resolve`

- Resolves media according to `type` and returns the grouped payload above.

**Success codes**

- `200 OK` — all tokens found

- `206 Partial Content` — some tokens missing (see `missing` list)

**Error codes**

- `400 Bad Request` — invalid `langage` or `type`

- `404 Not Found` — no media found at all

- `500 Internal Server Error` — unexpected failure (credentials, network, etc.)

## 7. Example Calls
### 7.1 Postman / cURL (letters)

```
curl -X POST http://localhost:8080/resolve \
  -H "Content-Type: application/json" \
  -d '{
    "langage": "pt-br",
    "type": "letter",
    "normalization": {
      "lettersByToken": [["e","u"], ["v","o","c","e"]]
    }
  }'

```

### 7.2 Postman / cURL (words)
```
curl -X POST http://localhost:8080/resolve \
  -H "Content-Type: application/json" \
  -d '{
    "langage": "pt-br",
    "type": "text",
    "normalization": {
      "lettersByToken": [["e","u"], ["v","o","c","e"]]
    }
  }'
```