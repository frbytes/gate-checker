FROM python:3.14-slim
RUN apt-get update && apt-get upgrade -y && rm -rf /var/lib/apt/lists/*

WORKDIR /gate-checker

COPY requirements-docker.txt .
RUN python -m pip install --no-cache-dir --upgrade pip "setuptools>=78.1.1" \
    && python -m pip install --no-cache-dir -r requirements-docker.txt \
    && python -m pip uninstall -y setuptools wheel || true

COPY . .

CMD ["python3", "checker_gate.py", "sites.yaml"]
