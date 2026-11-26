FROM python:3.14.4-slim

WORKDIR /gate-checker

COPY requirements-docker.txt .
RUN pip install -r requirements-docker.txt

COPY . .

CMD ["python3", "checker_gate.py", "sites.yaml"]
