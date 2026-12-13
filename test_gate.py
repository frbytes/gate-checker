import pytest
from checker_gate import montar_resultado
from checker_gate import checa_url

def test_status_399_ok():
    r = montar_resultado("x", 399)
    assert r["ok"] == False

def test_status_400_nao_ok():
    r = montar_resultado("x", 400)
    assert r["ok"] == False

def test_status_none_com_erro():
    r = montar_resultado("x", None, erro="erro")
    assert r["erro"] is not None





