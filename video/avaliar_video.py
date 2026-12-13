#!/usr/bin/env python3
"""
Dá nota (0-100) ao vídeo de um anúncio e escolhe o melhor trecho para cortar.

Mede: resolução, duração, brilho, nitidez, quanto movimento tem (se "acontece algo"),
quanto do vídeo é parado (carrossel de fotos / tela estática) e quantos cortes de cena.
Reprova vídeo parado, escuro, borrado, curto ou de baixa resolução.

Uso:
  python avaliar_video.py video.mp4 [outro.mp4 ...]
"""
from __future__ import annotations

import json
import subprocess
import sys
from dataclasses import asdict, dataclass

import numpy as np

AMOSTRAS_POR_SEG = 4
LARGURA_AMOSTRA = 240
NOTA_MINIMA = 60


@dataclass
class Avaliacao:
    arquivo: str
    duracao: float
    largura: int
    altura: int
    brilho: float
    nitidez: float
    movimento: float
    parado: float
    cortes: int
    nota: int
    aprovado: bool
    motivos: list
    melhor_inicio: float
    melhor_duracao: float


def sondar(caminho: str) -> tuple[float, int, int]:
    out = subprocess.run(
        ["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height:format=duration",
         "-of", "json", caminho], capture_output=True, text=True, check=True).stdout
    d = json.loads(out)
    st = d["streams"][0]
    return float(d["format"]["duration"]), int(st["width"]), int(st["height"])


def amostrar(caminho: str, largura: int, altura: int) -> np.ndarray:
    h = int(round(altura * LARGURA_AMOSTRA / largura / 2)) * 2
    bruto = subprocess.run(
        ["ffmpeg", "-v", "error", "-i", caminho, "-vf", f"fps={AMOSTRAS_POR_SEG},scale={LARGURA_AMOSTRA}:{h},format=gray",
         "-f", "rawvideo", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(bruto, np.uint8).reshape(-1, h, LARGURA_AMOSTRA).astype(np.float32) / 255.0


def laplaciano_var(q: np.ndarray) -> float:
    lap = -4 * q[1:-1, 1:-1] + q[:-2, 1:-1] + q[2:, 1:-1] + q[1:-1, :-2] + q[1:-1, 2:]
    return float(lap.var())


def avaliar(caminho: str, alvo_seg: float = 12.0) -> Avaliacao:
    dur, w, h = sondar(caminho)
    q = amostrar(caminho, w, h)
    brilho = float(q.mean())
    nitidez = float(np.median([laplaciano_var(x) for x in q[:: max(1, len(q) // 20)]])) * 1000
    difs = np.abs(np.diff(q, axis=0)).mean(axis=(1, 2)) if len(q) > 1 else np.zeros(1)
    movimento = float(np.median(difs))
    parado = float((difs < 0.003).mean())
    limiar = max(0.08, float(difs.mean() + 4 * difs.std()))
    cortes = int((difs > limiar).sum())

    pontos, motivos = 0.0, []
    menor_lado = min(w, h)
    pontos += 20 * min(1.0, menor_lado / 720)
    if menor_lado < 480:
        motivos.append(f"resolução baixa ({w}x{h})")
    if 8 <= dur <= 90:
        pontos += 15
    elif dur >= 5:
        pontos += 7
        motivos.append(f"curto ({dur:.0f}s)")
    else:
        motivos.append(f"curto demais ({dur:.0f}s)")
    if 0.22 <= brilho <= 0.85:
        pontos += 15
    else:
        motivos.append("escuro" if brilho < 0.22 else "estourado/claro demais")
    pontos += 15 * min(1.0, nitidez / 4.0)
    if nitidez < 1.0:
        motivos.append("borrado")
    pontos += 30 * min(1.0, movimento / 0.03)
    if movimento < 0.006:
        motivos.append("quase sem movimento")
    if parado > 0.6:
        pontos -= 30
        motivos.append(f"{parado:.0%} do vídeo parado (parece carrossel/foto)")
    pontos += 5 if 1 <= cortes <= 12 else 0

    nota = int(max(0, min(100, round(pontos))))
    aprovado = nota >= NOTA_MINIMA and not any(m.startswith(("curto demais", "quase sem")) for m in motivos)

    # melhor trecho: janela com mais movimento (e sem começar num corte seco)
    janela = int(min(alvo_seg, dur) * AMOSTRAS_POR_SEG)
    inicio = 0.0
    if len(difs) > janela > 0:
        soma = np.convolve(difs, np.ones(janela), "valid")
        inicio = float(np.argmax(soma)) / AMOSTRAS_POR_SEG
    return Avaliacao(caminho, round(dur, 2), w, h, round(brilho, 3), round(nitidez, 2), round(movimento, 4),
                     round(parado, 3), cortes, nota, aprovado, motivos, round(inicio, 2), round(min(alvo_seg, dur), 2))


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    for arq in sys.argv[1:]:
        a = avaliar(arq)
        print(json.dumps(asdict(a), ensure_ascii=False, indent=2))
