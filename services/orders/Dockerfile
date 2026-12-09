FROM python:3.12
WORKDIR /app

COPY services/accounts /app/accounts
COPY services/orders/orders /app/orders
COPY services/orders/pyproject.toml /app/pyproject.toml

RUN pip install /app/accounts
RUN pip install /app

CMD ["uvicorn", "orders.main:app", "--host", "0.0.0.0", "--port", "8000"]
