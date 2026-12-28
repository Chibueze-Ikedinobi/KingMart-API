# KingMart API | Application Engineering

A Python HTTP service for a fictional store, extracted from the [KingMart flagship project](https://github.com/Chibueze-Ikedinobi/Kingmart). This is the canonical application source used by the companion container, CI and infrastructure labs.

## Design

```mermaid
flowchart LR
  Client[cURL or browser] --> API[Threaded Python HTTP server]
  API --> Catalogue[Product catalogue]
  API --> DB[(SQLite orders)]
  API --> Ops[Health and request metrics]
  Tests[Integration tests] --> API
```

- Standard-library Python; no third-party runtime packages.
- Parameterized SQLite inserts, per-operation connections and persistent order data.
- JSON request validation with a 1,024-byte limit, consistent error responses and legacy plain-text compatibility.
- Catalogue-only mode for stateless replicas; the order API is disabled in this mode.
- Synthetic data only. This service is a local lab, not a production storefront.

## Run locally

Requires Python 3.12 and a free port 8080.

```bash
python3 app.py
```

In another terminal:

```bash
curl -fsS http://127.0.0.1:8080/health
curl -fsS http://127.0.0.1:8080/products
curl -fsS -H 'Content-Type: application/json' -d '{"item":"Pen"}' http://127.0.0.1:8080/orders
curl -fsS http://127.0.0.1:8080/orders
python3 smoke.py
```

Stop the server with Ctrl+C.

## API contract

| Method | Path | Purpose |
| --- | --- | --- |
| GET | / | HTML catalogue |
| GET | /products | Product-price mapping, in cents |
| GET/POST | /orders | Read or create synthetic orders |
| GET | /health | Application and version status |
| GET | /metrics | Request and 5xx counters |
| HEAD | GET routes | Headers without response body |

The [OpenAPI document](docs/openapi.yaml) describes the principal JSON endpoints. Orders return HTTP 201 on creation and 400 for invalid input. Unsupported media returns 415; oversized bodies return 413. The original legacy bare-name form request remains supported.

## Configuration

| Variable | Default |
| --- | --- |
| HOST | 127.0.0.1 |
| DB_PATH | data/orders.db |
| VERSION | v1 |
| CATALOG_ONLY | unset; 1 disables order routes |
| FAIL_HEALTH | unset; 1 returns HTTP 503 at /health |

## Testing

```bash
python3 -m unittest -v
```

The existing integration suite covers concurrency, persistence, invalid framing, JSON and legacy requests, database failures, metrics and catalogue-only behavior. The new `smoke.py` provides black-box contract checks against a running instance.

## Portfolio evidence

See [verification notes](docs/verification.md) for checks run while preparing this split. When running your own test, record Python version, command, result and any fix you made. The API is not authenticated, rate-limited or designed for public production use.

## Development History

See the [KingMart API development timeline](docs/development-history.md)
for historical development milestones and subsequent improvements.

<!-- KINGMART-ENGINEERING-START -->

## Engineering Challenges, Troubleshooting and Lessons Learned

### API Development and Validation

#### Engineering challenge

The application needed to support structured JSON requests,
retain compatibility with legacy order requests and provide
consistent responses for invalid inputs and application errors.

#### Technical approach

I validated application behaviour using automated integration
tests, HTTP requests and SQLite-backed order storage.

Testing covered endpoint behaviour, input validation,
database operations and catalogue-only functionality.

#### Result

All 26 automated API integration tests passed in Ubuntu WSL.

#### Lessons learned

- Successful HTTP responses alone do not establish reliability.
- Invalid input and database failure scenarios require testing.
- Parameterised queries improve database query safety.
- Application health and business functionality must be
  validated independently.

### GitHub Repository Publishing

#### Problem

The initial attempt to push the standalone API repository
returned a repository-not-found error.

#### Result

The standalone repository was subsequently established
and the application and testing evidence were published.

#### Lessons learned

- A configured Git remote does not create a repository.
- Verify repository existence and authentication before pushing.
- Maintain implementation and validation evidence in Git.

[Read the complete KingMart engineering case studies](https://github.com/Chibueze-Ikedinobi/Kingmart/blob/main/docs/engineering-challenges.md).

<!-- KINGMART-ENGINEERING-END -->
