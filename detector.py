"""Detecta padrões de falhas em um CSV local; não faz conexões."""
import argparse
import csv
import json
from collections import defaultdict, deque
from pathlib import Path

SERVICOS = {"ftp", "web", "smb"}

def detectar(eventos, limite=5, janela=60):
    """Emite um alerta ao cruzar o limite de falhas consecutivas na janela."""
    if limite < 1 or janela < 1:
        raise ValueError("limite e janela devem ser positivos")
    historico = defaultdict(deque)
    alertas = []
    for segundo, servico, conta, resultado in sorted(eventos, key=lambda e: e[0]):
        chave = servico, conta
        if resultado == "sucesso":
            historico.pop(chave, None)
            continue
        fila = historico[chave]
        while fila and segundo - fila[0] > janela:
            fila.popleft()
        fila.append(segundo)
        if len(fila) == limite:
            alertas.append(dict(segundo=segundo, servico=servico, conta=conta, falhas=len(fila)))
    return alertas

def ler_csv(caminho):
    with Path(caminho).open(encoding="utf-8-sig", newline="") as arquivo:
        linhas = csv.DictReader(arquivo)
        if linhas.fieldnames != ["segundo", "servico", "conta", "resultado"]:
            raise ValueError("cabeçalho esperado: segundo,servico,conta,resultado")
        eventos = []
        for numero, linha in enumerate(linhas, 2):
            try:
                tempo = int(linha["segundo"])
                servico, conta, resultado = (linha[k].strip() for k in ("servico", "conta", "resultado"))
                if None in linha or tempo < 0 or servico not in SERVICOS or not conta or resultado not in {"falha", "sucesso"}:
                    raise ValueError
                eventos.append((tempo, servico, conta, resultado))
            except (ValueError, TypeError, AttributeError):
                raise ValueError(f"evento inválido na linha {numero}") from None
        return eventos

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv")
    parser.add_argument("--limite", type=int, default=5)
    parser.add_argument("--janela", type=int, default=60)
    args = parser.parse_args()
    try:
        saida = detectar(ler_csv(args.csv), args.limite, args.janela)
    except (OSError, ValueError) as erro:
        parser.error(str(erro))
    print(json.dumps(saida, ensure_ascii=False, indent=2))
