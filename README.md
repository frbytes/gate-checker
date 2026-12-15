# gate-checker
# Linha para o push da branch
[![Tests](https://github.com/frbytes/gate-checker/actions/workflows/tests.yml/badge.svg)](https://github.com/frbytes/gate-checker/actions/workflows/tests.yml)

A small command-line tool that checks whether a list of websites is up and saves the results to a JSON file.

It reads the sites from a YAML file, sends an HTTP request to each one and records the status code, whether the check passed and, when it failed, why it failed (timeout, connection error or HTTP error).

This is the first piece of a learning project: the same tool will grow step by step through Docker, CI/CD, Kubernetes, cloud (AWS + Terraform) and observability.

Docker image: [`frbytes/gate-checker`](https://hub.docker.com/r/frbytes/gate-checker)

## How it works

First, the checker reads the YAML file with the `le_yaml` function. Then, for each site, `checa_url` sends a request and uses `montar_resultado` to build the result. Finally, `salvar_json` saves all the results to `resultado.json`.

## Input: `sites.yaml`

```yaml
timeout: 5
sites:
  - nome: exemplo
    url: https://example.com
  - nome: inexistente
    url: https://example.com/naoexiste
  - nome: invalido
    url: https://dominio-que-nao-existe-12345.invalid
```

| Key | Required | Meaning |
|---|---|---|
| `timeout` | no | Seconds to wait for each site (default: 5) |
| `sites` | yes | List of sites to check |
| `sites[].nome` | yes | A name for the site, copied to the result |
| `sites[].url` | yes | The URL to check |

## Output: `resultado.json`

```json
[
    {
        "nome": "exemplo",
        "url": "https://example.com",
        "status": 200,
        "ok": true,
        "erro": null
    },
    {
        "nome": "inexistente",
        "url": "https://example.com/naoexiste",
        "status": 404,
        "ok": false,
        "erro": "Erro de HTTP: 404 Client Error: Not Found for url: https://example.com/naoexiste"
    },
    {
        "nome": "invalido",
        "url": "https://dominio-que-nao-existe-12345.invalid",
        "status": null,
        "ok": false,
        "erro": "Erro de conexão"
    }
]
```

`ok` is `true` only when the site answered with a status code below 400. When there is no answer at all (timeout or connection error), `status` is `null`.

## Run with Docker

You only need Docker installed. The image already contains an example `sites.yaml`, so this works out of the box:

```bash
docker run --rm frbytes/gate-checker:v2
```

The results are written inside the container and are deleted with it (`--rm`). To use your own `sites.yaml` and keep `resultado.json` on your disk, mount both files with `-v host_path:container_path`:

```bash
touch resultado.json   # the file must exist first, or Docker creates a folder with that name

docker run --rm \
  -v "$(pwd)/sites.yaml:/gate-checker/sites.yaml" \
  -v "$(pwd)/resultado.json:/gate-checker/resultado.json" \
  frbytes/gate-checker:v2

cat resultado.json
```

## Run locally (without Docker)

Requires Python 3.14 (the version used in the image).

```bash
git clone https://github.com/frbytes/gate-checker.git
cd gate-checker
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt

python3 checker_gate.py sites.yaml
python3 checker_gate.py sites.yaml -o other-file.json   # custom output path
python3 checker_gate.py --help
```

## Tests

```bash
pytest test_gate.py -v
```

The tests check the `ok` rule in `montar_resultado`: status 399 is `ok`, status 400 is not, and a missing status comes with an error message.

The tests run automatically with GitHub Actions on every push and pull request to `main`.

## Exit codes

| Code | When |
|---|---|
| `0` | All sites were checked and the JSON was saved (even if some sites are down: see `ok` in the output) |
| `1` | The YAML file is missing, invalid, has no `sites` list, or a site has no `url` |

## Project structure

```
gate-checker/
├── checker_gate.py           # the tool
├── test_gate.py              # tests (pytest)
├── sites.yaml                # example input
├── requirements.txt          # dependencies for local development
├── requirements-docker.txt   # pinned dependencies for the image
├── Dockerfile
└── .dockerignore             # keeps venv, .git, tests and caches out of the image
```

## Design decisions

- **Each function has only one responsibility:** `le_yaml` only reads, `checa_url` only sends the request, and `salvar_json` only saves to JSON.
- **I used a `-slim` base image in the Dockerfile** (`python:3.14.4-slim`), so the image is small.

## Known limitations

- The exit code is `0` even when every site is down. A monitoring job would need a non-zero code to raise an alert.
- A site without `nome` stops the run with a Python error instead of a clear message.
- The requests run one after another, so a long list with slow sites takes a while.

## Roadmap

- [x] Python CLI: read YAML, check sites, save JSON
- [x] Docker image published on Docker Hub
- [x] CI: GitHub Actions runs the tests on every push
- [ ] CD: build and push the image on every push, scan it with Trivy
- [ ] Kubernetes: run it in a local cluster (kind or minikube)
- [ ] AWS + Terraform: the same environment created by code
- [ ] Observability: Prometheus and Grafana with metrics and alerts
