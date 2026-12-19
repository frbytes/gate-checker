FROM python:3.14-slim
RUN apt-get update && apt-get upgrade -y && rm -rf /var/lib/apt/lists/*

WORKDIR /gate-checker

COPY requirements-docker.txt .
RUN RUN python -m pip install --upgrade pip \
    && python -m pip install -r requirements-docker.txt

COPY . .

CMD ["python3", "checker_gate.py", "sites.yaml"]
