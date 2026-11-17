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
    """recebe um arquivo YAML, le e devolve um dict"""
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
        return montar_resultado(url, status=h.response, erro=f"Erro de HTTP: {str(h)}")

    except requests.exceptions.RequestException as e:
        return montar_resultado(url, status=None, erro=f"Erro de requisição: {str(e)}")

    return montar_resultado(url, status, erro=None)


def salvar_json(resultados, caminho):
    """recebe um dict yaml, e retorna salvando ele em 'resultado.json'"""
    lido = le_yaml(resultado)
    with open("resultado.json", mode="w", encoding="utf-8") as f:
       f.write(json.dumps(lido, indent=4))

def montar_resultado(url, status=None, erro=None):
    """recebe uma url e um status e devolve um dict com url, status, erro e ok (boolean)"""
    r = {
    "url": url,
    "status": status,
    "ok": status is not None and status < 400,
    "erro": erro
    }

    return r



#def main():
#    argparse.ArgumentParser(prog="GATE PYTHON", description="Lê um file YAML que contenha um dict 'sites' com urls, realiza requests dos sites, salvando em resultado.json")

 #   parser.add_argument("file_yaml", help="Arquivo YAML")
  #  parser.add_argument("-o", "--outro", help="Outro local para guardar o resultado")

   # args = parser.parse_args()
    
    #try:
     #   le_yaml(args.file_yaml)








