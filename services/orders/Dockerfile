FROM python:3.12-slim AS builder
WORKDIR /build

COPY services/orders/pyproject.toml ./
COPY services/orders/orders ./orders
COPY services/accounts /build/accounts

RUN pip install --no-cache-dir --prefix=/install /build/accounts
RUN pip install --no-cache-dir --prefix=/install .

FROM python:3.12-slim

RUN useradd --create-home --uid 1000 app

COPY --from=builder /install /usr/local

WORKDIR /app

COPY services/orders/orders ./orders

USER app

EXPOSE 8000

CMD ["uvicorn", "orders.main:app", "--host", "0.0.0.0", "--port", "8000"]
