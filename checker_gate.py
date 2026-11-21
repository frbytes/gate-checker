#le_yaml(caminho)                      -> devolve dict   (só lê; sem print, sem exit)
#montar_resultado(url, status, erro)   -> devolve dict com url, status, erro, ok
#checa_url(url, timeout)               -> devolve dict   (usa montar_resultado em todo caminho)
#salvar_json(resultados, caminho)      -> grava a lista em JSON (não lê YAML)
#main()                                -> argparse, valida o YAML, percorre os sites, salva, mostra erros

from pathlib import Path
import requests
import argparse
import sys
import yaml
import json


def le_yaml(caminho):
    """recebe um arquivo YAML, le e devolve um dict yaml"""
    p = Path(caminho)
    texto = p.read_text(encoding="utf-8")
    return yaml.safe_load(texto)

def checa_url(url, timeout):
    """recebe uma url, fazendo um request e rotornando um dict com o resultado montado"""
    try:
        resposta = requests.get(url, timeout=timeout)
        status = resposta.status_code
        resposta.raise_for_status()

    except requests.exceptions.Timeout:
        return montar_resultado(url, status=None, erro="Erro de timeout")

    except requests.exceptions.ConnectionError:
        return montar_resultado(url, status=None, erro=f"Erro de conexão")

    except requests.exceptions.HTTPError as h:
        return montar_resultado(url, status=h.response.status_code, erro=f"Erro de HTTP: {str(h)}")

    except requests.exceptions.RequestException as e:
        return montar_resultado(url, status=None, erro=f"Erro de requisição: {str(e)}")

    return montar_resultado(url, status, erro=None)


def salvar_json(resultados, caminho):
    """recebe um dict yaml, e retorna ele salvo em 'resultado.json'"""
    Path(caminho).write_text(json.dumps(resultados, indent=4, ensure_ascii=False), encoding="utf-8")

def montar_resultado(url, status=None, erro=None):
    """recebe uma url e um status e devolve um dict com url, status, erro e ok (boolean)"""
    r = {
    "url": url,
    "status": status,
    "ok": status is not None and status < 400,
    "erro": "Erro de conexão" if status == None else None
    }

    return r



def main():
    parser = argparse.ArgumentParser(prog="GATE PYTHON", description="Lê um file YAML que contenha um dict 'sites' com urls, realiza requests dos sites, salvando em resultado.json")

    parser.add_argument("arquivo", help="Arquivo YAML")
    parser.add_argument("-o", "--saida", default="resultado.json", help="Outro local para guardar o resultado")

    args = parser.parse_args()


    try:

        config = le_yaml(args.arquivo)

        if not isinstance(config, dict):
            print("O arquivo precisa ser um dict", file=sys.stderr)
            sys.exit(1)

        if "sites" not in config or not isinstance(config["sites"], list):
            print("A chave sites deve existir e ser uma lista", file=sys.stderr)
            sys.exit(1)

    except FileNotFoundError:
        print("Erro: Arquivo não encontrado", file=sys.stderr)
        sys.exit(1)

    except yaml.YAMLError:
        print("Erro: Arquivo YAML inválido", file=sys.stderr)
        sys.exit(1)

    else:
        resultado_json = []

        timeout = config.get("timeout", 5)

        for site in config["sites"]:
            if "url" not in site or not site["url"]:
                print("A lista site precisa conter um item url", file=sys.stderr)
                sys.exit(1)

            url = site["url"]
            url_checada = checa_url(url, timeout)
            nome = site["nome"]

            item_unificado = {
                "nome": nome,
                **url_checada
            }

            resultado_json.append(item_unificado)

        salvar_json(resultado_json, args.saida)


if __name__ == '__main__':
    main()








