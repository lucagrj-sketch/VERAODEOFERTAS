#!/usr/bin/env python3
"""
Gerador de vídeos verticais (9:16) de achadinhos — 100% Python, sem voz.

Formatos:
  caiu  -> "Caiu de preço": 1 produto, ~18 s (gancho, detalhes, gráfico do histórico, preço, chamada)
  top5  -> "Top 5 que caíram de preço": 5 produtos, ~27 s (contagem regressiva 5 -> 1)

O vídeo sai com trilha muda: a música é colocada no próprio TikTok/Reels na hora de postar
(ou passe --musica arquivo.mp3 para embutir uma faixa sua/licenciada).

Uso:
  python gerar_video.py exemplo/produtos-teste.json --formato todos
  python gerar_video.py exemplo/produtos-teste.json --formato caiu --produto tapete
  python gerar_video.py dados.json --formato top5 --ids luminaria,almofada,vaso,arandela,quadro

Requisitos: Python 3.9+, Pillow (pip install pillow) e ffmpeg no PATH.
"""
from __future__ import annotations

import argparse
import json
import random
import statistics
import subprocess
import sys
from functools import lru_cache
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

# ----------------------------------------------------------------------------- base
W, H, FPS = 1080, 1920, 30
AQUI = Path(__file__).resolve().parent

FUNDO = (246, 241, 234)
TINTA = (28, 25, 22)
CINZA = (128, 119, 110)
VERDE = (16, 150, 86)
VERMELHO = (214, 64, 69)
AMARELO = (255, 205, 46)
BRANCO = (255, 255, 255)
LINHA = (225, 217, 207)

# Zonas que a interface do TikTok/Reels cobre: topo ~200 px, base ~420 px, botões à direita.
TOPO = 210
BASE = 1500
MARGEM = 72
DIREITA = 940
FOTO_ALT = 980
PAINEL_Y = 930
TRANSICAO = 0.30  # segundos de crossfade entre cenas

FONTES = {
    "black": "InterDisplay-Black.otf",
    "xbold": "InterDisplay-ExtraBold.otf",
    "bold": "Inter-Bold.otf",
    "semi": "Inter-SemiBold.otf",
    "medium": "Inter-Medium.otf",
}


@lru_cache(maxsize=256)
def fonte(peso: str, tam: int) -> ImageFont.FreeTypeFont:
    nome = FONTES[peso]
    for pasta in (AQUI / "fontes", Path("/usr/share/fonts/opentype/inter")):
        if (pasta / nome).exists():
            return ImageFont.truetype(str(pasta / nome), max(8, int(tam)))
    return ImageFont.load_default(size=max(8, int(tam)))


def limitar(x, a=0.0, b=1.0):
    return a if x < a else b if x > b else x


def sai(x):  # ease-out cúbico
    x = limitar(x)
    return 1 - (1 - x) ** 3


def suave(x):  # ease-in-out
    x = limitar(x)
    return x * x * (3 - 2 * x)


def fase(t, inicio, dur):
    return limitar((t - inicio) / dur) if dur > 0 else float(t >= inicio)


def reais(v: float) -> str:
    s = f"{v:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
    return f"R$ {s}"


# ----------------------------------------------------------------------------- dados
def historico_teste(normal: float, atual: float, semente: str, dias: int = 60) -> list[float]:
    """Histórico INVENTADO para teste: oscila em torno do preço normal, 2 promoções curtas, queda no fim."""
    rnd = random.Random(semente)
    precos, v = [], normal
    promos = {rnd.randint(8, 22): rnd.uniform(0.86, 0.92), rnd.randint(32, 48): rnd.uniform(0.84, 0.9)}
    promo_ate, fator = -1, 1.0
    for d in range(dias - 2):
        if d in promos:
            promo_ate, fator = d + rnd.randint(2, 4), promos[d]
        v = limitar(v * rnd.uniform(0.985, 1.015), normal * 0.95, normal * 1.05)
        p = v * (fator if d <= promo_ate else 1.0)
        precos.append(round(p) - 0.10)
    precos += [atual, atual]
    return precos


class Produto:
    def __init__(self, d: dict, base: Path):
        self.id = d.get("id", "produto")
        self.nome = d["nome"]
        self.imagens = [carregar_foto(base / caminho) for caminho in d["imagens"]]
        self.atual = float(d["preco_atual"])
        self.historico = d.get("historico") or historico_teste(float(d["preco_normal"]), self.atual, self.id)
        self.historico = [float(x) for x in self.historico]
        self.referencia = statistics.median(self.historico[-31:-1])  # mediana dos 30 dias antes de hoje
        self.queda = max(0, round((1 - self.atual / self.referencia) * 100))
        self.minimo = self.atual <= min(self.historico[:-1])
        self.dias = len(self.historico)
        self.nota = d.get("nota")
        self.vendidos = d.get("vendidos")
        self.beneficios = d.get("beneficios", [])[:2]

    def foto(self, i: int) -> Image.Image:
        return self.imagens[i % len(self.imagens)]


@lru_cache(maxsize=64)
def carregar_foto(caminho: Path) -> Image.Image:
    im = Image.open(caminho).convert("RGB")
    im.thumbnail((1800, 1800), Image.LANCZOS)
    return im


# ----------------------------------------------------------------------------- desenho
def ken_burns(img: Image.Image, bw: int, bh: int, p: float, z0=1.0, z1=1.1, foco0=(0.5, 0.5), foco1=(0.5, 0.5)):
    """Recorte 'cover' com zoom/pan suave. p de 0 a 1."""
    iw, ih = img.size
    z = z0 + (z1 - z0) * suave(p)
    cw = min(iw, ih * bw / bh) / z
    ch = cw * bh / bw
    fx = foco0[0] + (foco1[0] - foco0[0]) * suave(p)
    fy = foco0[1] + (foco1[1] - foco0[1]) * suave(p)
    x0 = limitar(fx * iw - cw / 2, 0, iw - cw)
    y0 = limitar(fy * ih - ch / 2, 0, ih - ch)
    return img.resize((bw, bh), Image.BILINEAR, box=(x0, y0, x0 + cw, y0 + ch))


def texto(base: Image.Image, xy, s: str, f, cor, alpha=1.0, ancora="ls", dy=0.0):
    """Texto com transparência e deslocamento vertical (para animar entrada)."""
    if alpha <= 0.01:
        return
    x, y = xy[0], xy[1] + dy
    if alpha >= 0.99:
        ImageDraw.Draw(base).text((x, y), s, font=f, fill=cor, anchor=ancora)
        return
    l, t, r, b = f.getbbox(s, anchor=ancora)
    camada = Image.new("RGBA", (r - l + 4, b - t + 4), (0, 0, 0, 0))
    ImageDraw.Draw(camada).text((-l + 2, -t + 2), s, font=f, fill=cor + (int(255 * alpha),), anchor=ancora)
    base.alpha_composite(camada, (int(x + l - 2), int(y + t - 2)))


def caixa(base: Image.Image, box, raio, cor, alpha=1.0):
    if alpha <= 0.01:
        return
    x0, y0, x1, y1 = [int(v) for v in box]
    camada = Image.new("RGBA", (x1 - x0, y1 - y0), (0, 0, 0, 0))
    ImageDraw.Draw(camada).rounded_rectangle((0, 0, x1 - x0 - 1, y1 - y0 - 1), raio, fill=cor + (int(255 * alpha),))
    base.alpha_composite(camada, (x0, y0))


def pilula(base, x, y, s, f, fundo, cor, alpha=1.0, dy=0.0, pad=(26, 14)):
    l, t, r, b = f.getbbox(s, anchor="lt")
    w, h = r - l + pad[0] * 2, b - t + pad[1] * 2
    caixa(base, (x, y + dy, x + w, y + dy + h), h // 2, fundo, alpha)
    texto(base, (x + pad[0] - l, y + pad[1] - t), s, f, cor, alpha, "lt", dy)
    return w, h


def quebrar(s: str, f, largura: int, max_linhas=2) -> list[str]:
    linhas, atual = [], ""
    s = s.replace(" x ", "\u00a0x\u00a0")  # não separar medidas tipo "1,20 x 1,80"
    for palavra in s.split(" "):
        teste = f"{atual} {palavra}".strip()
        if f.getlength(teste) <= largura or not atual:
            atual = teste
        else:
            linhas.append(atual)
            atual = palavra
    linhas.append(atual)
    if len(linhas) > max_linhas:
        linhas = linhas[:max_linhas]
        while f.getlength(linhas[-1] + "…") > largura and " " in linhas[-1]:
            linhas[-1] = linhas[-1].rsplit(" ", 1)[0]
        linhas[-1] += "…"
    return linhas


def caber(s: str, peso: str, tam: int, largura: int):
    while tam > 20 and fonte(peso, tam).getlength(s) > largura:
        tam -= 2
    return fonte(peso, tam)


def estrela(d: ImageDraw.ImageDraw, cx, cy, r, cor):
    import math

    pts = []
    for i in range(10):
        ang = -math.pi / 2 + i * math.pi / 5
        rr = r if i % 2 == 0 else r * 0.45
        pts.append((cx + rr * math.cos(ang), cy + rr * math.sin(ang)))
    d.polygon(pts, fill=cor)


def check(base, cx, cy, r, alpha):
    caixa(base, (cx - r, cy - r, cx + r, cy + r), r, VERDE, alpha)
    if alpha > 0.5:
        d = ImageDraw.Draw(base)
        d.line([(cx - r * 0.45, cy), (cx - r * 0.1, cy + r * 0.38), (cx + r * 0.5, cy - r * 0.35)], fill=BRANCO, width=max(3, r // 4))


def selo_marca(base, marca: str, alpha=1.0):
    f = fonte("bold", 28)
    l, t, r, b = f.getbbox(marca, anchor="lt")
    w, h = r - l + 92, 58
    x, y = MARGEM, TOPO
    caixa(base, (x, y, x + w, y + h), h // 2, (20, 18, 16), 0.72 * alpha)
    # ícone de radar
    d = ImageDraw.Draw(base)
    cx, cy = x + 34, y + h // 2
    for rr in (16, 9):
        d.ellipse((cx - rr, cy - rr, cx + rr, cy + rr), outline=AMARELO, width=3)
    d.ellipse((cx - 3, cy - 3, cx + 3, cy + 3), fill=AMARELO)
    d.line([(cx, cy), (cx + 14, cy - 10)], fill=AMARELO, width=3)
    texto(base, (x + 62, y + (h - (b - t)) // 2 - t), marca, f, BRANCO, alpha, "lt")


def quadro_produto(img, p_kb, marca, kb=dict()):
    """Foto no topo + painel claro por cima (layout padrão das cenas de produto)."""
    base = Image.new("RGBA", (W, H), FUNDO + (255,))
    base.paste(ken_burns(img, W, FOTO_ALT, p_kb, **kb), (0, 0))
    ImageDraw.Draw(base).rounded_rectangle((0, PAINEL_Y, W, H + 80), 56, fill=FUNDO)
    selo_marca(base, marca)
    return base


def grafico(base, prod: Produto, box, p: float):
    """Card com o histórico de preço desenhado progressivamente (supersample 2x p/ antialias)."""
    x0, y0, x1, y1 = box
    caixa(base, box, 34, BRANCO)
    f_tit = fonte("semi", 30)
    texto(base, (x0 + 34, y0 + 56), f"últimos {prod.dias} dias", f_tit, CINZA)

    s = 2
    cw, ch = (x1 - x0) * s, (y1 - y0) * s
    camada = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
    d = ImageDraw.Draw(camada)
    gx0, gx1, gy0, gy1 = 40 * s, cw - 150 * s, 100 * s, ch - 50 * s
    hist = prod.historico
    lo, hi = min(hist), max(hist)
    lo, hi = lo - (hi - lo) * 0.12, hi + (hi - lo) * 0.08

    def px(i, v):
        return gx0 + (gx1 - gx0) * i / (len(hist) - 1), gy1 - (gy1 - gy0) * (v - lo) / (hi - lo)

    # linha tracejada da média (referência)
    _, ym = px(0, prod.referencia)
    xx = gx0
    while xx < gx1:
        d.line([(xx, ym), (min(xx + 14 * s, gx1), ym)], fill=LINHA + (255,), width=3 * s)
        xx += 26 * s
    # linha do preço até o ponto atual da animação
    n = max(2, int(round(1 + (len(hist) - 1) * sai(p))))
    pts = [px(i, v) for i, v in enumerate(hist[:n])]
    d.line(pts, fill=TINTA + (255,), width=5 * s, joint="curve")
    if n >= len(hist) - 2:
        d.line(pts[-3:], fill=VERDE + (255,), width=7 * s, joint="curve")
    camada = camada.resize((x1 - x0, y1 - y0), Image.LANCZOS)
    base.alpha_composite(camada, (x0, y0))

    f_m = fonte("medium", 26)
    texto(base, (x1 - 140, y0 + ym / s + 9), "média", f_m, CINZA, ancora="ls")
    texto(base, (x1 - 140, y0 + ym / s + 38), reais(prod.referencia).replace("R$ ", "R$"), f_m, CINZA, ancora="ls")

    if p >= 0.98:
        fx, fy = px(len(hist) - 1, hist[-1])
        fx, fy = x0 + fx / s, y0 + fy / s
        pulso = (p - 0.98) * 50 % 1.0
        d = ImageDraw.Draw(base)
        rr = 14 + 18 * pulso
        anel = Image.new("RGBA", (int(rr * 2 + 4),) * 2, (0, 0, 0, 0))
        ImageDraw.Draw(anel).ellipse((2, 2, rr * 2 + 2, rr * 2 + 2), outline=VERDE + (int(200 * (1 - pulso)),), width=4)
        base.alpha_composite(anel, (int(fx - rr - 2), int(fy - rr - 2)))
        d.ellipse((fx - 12, fy - 12, fx + 12, fy + 12), fill=VERDE, outline=BRANCO, width=4)
        f_h = fonte("black", 34)
        rotulo = f"hoje {reais(prod.atual)}"
        w = f_h.getlength(rotulo) + 40
        bx = min(fx + 20, x1 - 14) - w
        caixa(base, (bx, fy - 92, bx + w, fy - 34), 29, VERDE)
        texto(base, (bx + 20, fy - 50), rotulo, f_h, BRANCO)


def mini_grafico(base, prod: Produto, box, p: float):
    x0, y0, x1, y1 = box
    caixa(base, box, 26, BRANCO)
    s = 2
    cw, ch = (x1 - x0) * s, (y1 - y0) * s
    camada = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
    d = ImageDraw.Draw(camada)
    hist = prod.historico
    lo, hi = min(hist), max(hist)
    gx0, gx1, gy0, gy1 = 24 * s, cw - 30 * s, 58 * s, ch - 20 * s
    n = max(2, int(round(1 + (len(hist) - 1) * sai(p))))
    pts = [(gx0 + (gx1 - gx0) * i / (len(hist) - 1), gy1 - (gy1 - gy0) * (v - lo) / (hi - lo or 1)) for i, v in enumerate(hist[:n])]
    d.line(pts, fill=TINTA + (255,), width=4 * s, joint="curve")
    if n >= len(hist) - 2:
        ex, ey = pts[-1]
        d.ellipse((ex - 9 * s, ey - 9 * s, ex + 9 * s, ey + 9 * s), fill=VERDE + (255,))
    base.alpha_composite(camada.resize((x1 - x0, y1 - y0), Image.LANCZOS), (x0, y0))
    rot = f"menor preço em {prod.dias} dias" if prod.minimo else f"histórico de {prod.dias} dias"
    texto(base, (x0 + 24, y0 + 42), rot, fonte("semi", 26), VERDE if prod.minimo else CINZA)


def linha_nota(base, prod: Produto, x, y, alpha=1.0, cor=TINTA, tam=36):
    if prod.nota is None:
        return
    d = ImageDraw.Draw(base)
    if alpha > 0.5:
        estrela(d, x + 16, y - tam * 0.36, tam * 0.5, AMARELO)
    s = f"{prod.nota:.1f}".replace(".", ",")
    if prod.vendidos:
        s += f"  ·  {prod.vendidos} vendidos"
    texto(base, (x + 44, y), s, fonte("semi", tam), cor, alpha)


# ----------------------------------------------------------------------------- cenas
class Cena:
    def __init__(self, dur, desenhar):
        self.dur, self.desenhar = dur, desenhar


def cena_chamada(prod: Produto, marca: str, dur=3.0):
    def d(t):
        base = Image.new("RGBA", (W, H), TINTA + (255,))
        a = sai(fase(t, 0.0, 0.5))
        lado = 560
        x, y = (W - lado) // 2, 300 + int(40 * (1 - a))
        foto = ken_burns(prod.foto(0), lado, lado, t / dur, 1.05, 1.15).convert("RGBA")
        m = Image.new("L", (lado, lado), 0)
        ImageDraw.Draw(m).rounded_rectangle((0, 0, lado - 1, lado - 1), 44, fill=int(255 * a))
        base.paste(foto, (x, y), m)
        f = fonte("black", 34)
        rot = reais(prod.atual)
        w = f.getlength(rot) + 48
        caixa(base, (x + lado - w + 20, y + lado - 50, x + lado + 20, y + lado + 16), 33, VERDE, a)
        texto(base, (x + lado - w + 44, y + lado - 4), rot, f, BRANCO, a)

        b = sai(fase(t, 0.25, 0.5))
        fb = fonte("black", 104)
        texto(base, (W // 2, 1080), "O LINK TÁ", fb, BRANCO, b, "ms", 30 * (1 - b))
        texto(base, (W // 2, 1195), "NO CANAL", fb, AMARELO, b, "ms", 30 * (1 - b))
        c = sai(fase(t, 0.6, 0.5))
        pul = 1 + 0.04 * abs(((t * 1.6) % 2) - 1) if t > 1.1 else 1
        fs = fonte("bold", int(44 * pul))
        texto(base, (W // 2, 1300), "toque no perfil e entre grátis", fs, BRANCO, c, "ms")
        texto(base, (W // 2, 1470), "link de afiliado · preço pode mudar a qualquer hora", fonte("medium", 28), CINZA, c, "ms")
        selo_marca(base, marca, c)
        return base

    return Cena(dur, d)


def video_caiu(prod: Produto, marca: str) -> list[Cena]:
    cenas = []

    def gancho(t):
        base = quadro_produto(prod.foto(0), t / 3.0, marca, dict(z0=1.0, z1=1.12))
        a = sai(fase(t, 0.1, 0.4))
        rot = f"MENOR PREÇO EM {prod.dias} DIAS" if prod.minimo else "CAIU DE PREÇO"
        pilula(base, MARGEM, 975, rot, fonte("bold", 30), VERDE, BRANCO, a, 20 * (1 - a))
        b = sai(fase(t, 0.2, 0.4))
        texto(base, (MARGEM, 1170), "CAIU", fonte("black", 120), TINTA, b, "ls", 30 * (1 - b))
        n = round(prod.queda * sai(fase(t, 0.0, 0.45)))
        texto(base, (MARGEM - 6, 1395), f"{n}%", fonte("black", 250), VERDE, b, "ls", 30 * (1 - b))
        c = sai(fase(t, 0.7, 0.4))
        texto(base, (MARGEM, 1466), quebrar(prod.nome, fonte("semi", 40), DIREITA - MARGEM, 1)[0], fonte("semi", 40), CINZA, c)
        return base

    cenas.append(Cena(3.0, gancho))

    def detalhes(t):
        base = quadro_produto(prod.foto(1), t / 3.6, marca, dict(z0=1.12, z1=1.0, foco0=(0.4, 0.5), foco1=(0.6, 0.5)))
        f = fonte("xbold", 60)
        linhas = quebrar(prod.nome, f, DIREITA - MARGEM, 2)
        for i, l in enumerate(linhas):
            a = sai(fase(t, 0.05 + 0.08 * i, 0.4))
            texto(base, (MARGEM, 1040 + 72 * i), l, f, TINTA, a, "ls", 24 * (1 - a))
        y = 1040 + 72 * len(linhas) + 30
        a = sai(fase(t, 0.35, 0.4))
        linha_nota(base, prod, MARGEM, y + 20, a)
        for i, ben in enumerate(prod.beneficios):
            a = sai(fase(t, 0.8 + 0.45 * i, 0.4))
            yy = y + 105 + 82 * i
            check(base, MARGEM + 24, yy - 16, 24, a)
            texto(base, (MARGEM + 66, yy), ben, caber(ben, "semi", 42, DIREITA - MARGEM - 66), TINTA, a, "ls", 16 * (1 - a))
        return base

    cenas.append(Cena(3.6, detalhes))

    def historico(t):
        base = quadro_produto(prod.foto(2), t / 5.0, marca, dict(z0=1.0, z1=1.08))
        a = sai(fase(t, 0.0, 0.4))
        texto(base, (MARGEM, 1040), "Histórico de preço", fonte("xbold", 60), TINTA, a, "ls", 20 * (1 - a))
        grafico(base, prod, (MARGEM, 1075, DIREITA, 1475), fase(t, 0.35, 2.6))
        return base

    cenas.append(Cena(5.0, historico))

    def preco(t):
        base = quadro_produto(prod.foto(3), t / 3.4, marca, dict(z0=1.1, z1=1.0))
        a = sai(fase(t, 0.0, 0.4))
        texto(base, (MARGEM, 1035), "Média dos últimos 30 dias", fonte("semi", 40), CINZA, a)
        f_old = fonte("xbold", 72)
        antes = reais(prod.referencia)
        texto(base, (MARGEM, 1120), antes, f_old, CINZA, a)
        k = sai(fase(t, 0.45, 0.35))
        if k > 0:
            w = f_old.getlength(antes)
            ImageDraw.Draw(base).line([(MARGEM - 6, 1094), (MARGEM - 6 + (w + 12) * k, 1094)], fill=VERMELHO, width=8)
        b = sai(fase(t, 0.7, 0.4))
        texto(base, (MARGEM, 1200), "Hoje", fonte("semi", 40), VERDE, b)
        texto(base, (MARGEM - 4, 1350), reais(prod.atual), caber(reais(prod.atual), "black", 150, DIREITA - MARGEM), VERDE, b, "ls", 30 * (1 - b))
        c = sai(fase(t, 1.0, 0.35))
        pilula(base, MARGEM, 1390, f"-{prod.queda}%", fonte("black", 44), AMARELO, TINTA, c, 16 * (1 - c))
        texto(base, (MARGEM + 200, 1440), "preço de hoje · pode mudar", fonte("medium", 30), CINZA, c)
        return base

    cenas.append(Cena(3.4, preco))
    cenas.append(cena_chamada(prod, marca, 3.0))
    return cenas


def video_top5(prods: list[Produto], marca: str, titulo: str, subtitulo: str) -> list[Cena]:
    ordem = sorted(prods, key=lambda p: p.queda)  # nº 5 = menor queda ... nº 1 = maior queda
    cenas = []
    teto = max(p.atual for p in prods)

    def intro(t):
        base = Image.new("RGBA", (W, H), FUNDO + (255,))
        pos = [(72, 300, 300, 330), (390, 300, 300, 330), (708, 300, 300, 330), (231, 650, 300, 330), (549, 650, 300, 330)]
        for i, (x, y, w, h) in enumerate(pos):
            a = sai(fase(t, 0.08 * i, 0.45))
            if a <= 0:
                continue
            foto = ken_burns(ordem[i].foto(0), w, h, t / 3.0, 1.0, 1.08).convert("RGBA")
            m = Image.new("L", (w, h), 0)
            ImageDraw.Draw(m).rounded_rectangle((0, 0, w - 1, h - 1), 30, fill=int(255 * a))
            base.paste(foto, (x, int(y + 60 * (1 - a))), m)
        selo_marca(base, marca)
        b = sai(fase(t, 0.45, 0.45))
        f = fonte("xbold", 84)
        texto(base, (MARGEM, 1120), titulo, caber(titulo, "xbold", 84, DIREITA - MARGEM), TINTA, b, "ls", 30 * (1 - b))
        texto(base, (MARGEM, 1220), "que caíram de preço", caber("que caíram de preço", "xbold", 84, DIREITA - MARGEM), VERDE, b, "ls", 30 * (1 - b))
        c = sai(fase(t, 0.85, 0.4))
        texto(base, (MARGEM, 1310), subtitulo or f"todos até {reais(teto)}", fonte("semi", 42), CINZA, c)
        texto(base, (MARGEM, 1380), "fica até o nº 1", fonte("bold", 42), TINTA, c)
        return base

    cenas.append(Cena(3.0, intro))

    for pos, prod in zip(range(len(ordem), 0, -1), ordem):

        def item(t, prod=prod, pos=pos):
            base = quadro_produto(prod.foto(0), t / 4.2, marca, dict(z0=1.0, z1=1.1))
            # selo do número com "pop"
            k = sai(fase(t, 0.0, 0.35))
            esc = 0.6 + 0.4 * k + 0.08 * (1 - abs(1 - 2 * fase(t, 0.15, 0.3)))
            r = int(78 * esc)
            cx, cy = MARGEM + 78, TOPO + 175
            caixa(base, (cx - r, cy - r, cx + r, cy + r), r, AMARELO, k)
            texto(base, (cx, cy + 4), f"{pos}", fonte("black", int(96 * esc)), TINTA, k, "mm")

            f = fonte("xbold", 56)
            linhas = quebrar(prod.nome, f, DIREITA - MARGEM, 2)
            for i, l in enumerate(linhas):
                a = sai(fase(t, 0.1 + 0.06 * i, 0.4))
                texto(base, (MARGEM, 1030 + 66 * i), l, f, TINTA, a, "ls", 20 * (1 - a))
            y = 1030 + 66 * (len(linhas) - 1)
            b = sai(fase(t, 0.35, 0.4))
            fp = caber(reais(prod.atual), "black", 112, 520)
            texto(base, (MARGEM - 4, y + 150), reais(prod.atual), fp, VERDE, b, "ls", 24 * (1 - b))
            xo = MARGEM + fp.getlength(reais(prod.atual)) + 30
            antes = reais(prod.referencia)
            fo = fonte("semi", 40)
            texto(base, (xo, y + 92), antes, fo, CINZA, b)
            if b > 0.9:
                ImageDraw.Draw(base).line([(xo - 4, y + 78), (xo + fo.getlength(antes) + 4, y + 78)], fill=VERMELHO, width=5)
            pilula(base, int(xo), int(y + 108), f"-{prod.queda}%", fonte("black", 36), AMARELO, TINTA, b, pad=(20, 10))
            c = sai(fase(t, 0.6, 0.4))
            if c > 0:
                mini_grafico(base, prod, (MARGEM, y + 190, 560, min(y + 330, BASE)), fase(t, 0.7, 1.6))
                linha_nota(base, prod, 594, y + 255, c, TINTA, 34)
            return base

        cenas.append(Cena(4.2, item))

    cenas.append(cena_chamada(ordem[-1], marca, 3.0))
    return cenas


# ----------------------------------------------------------------------------- render
def renderizar(cenas: list[Cena], saida: Path, musica: Path | None = None, rapido=False):
    saida.parent.mkdir(parents=True, exist_ok=True)
    inicios, t = [], 0.0
    for c in cenas:
        inicios.append(t)
        t += c.dur
    total = t
    n_quadros = int(round(total * FPS))

    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-"]
    if musica:
        cmd += ["-i", str(musica), "-map", "0:v", "-map", "1:a", "-c:a", "aac", "-b:a", "192k", "-shortest",
                "-af", f"afade=t=out:st={max(0, total - 1.2):.2f}:d=1.2"]
    else:  # trilha muda: alguns apps exigem faixa de áudio; a música entra no app
        cmd += ["-f", "lavfi", "-i", "anullsrc=r=44100:cl=stereo", "-map", "0:v", "-map", "1:a", "-c:a", "aac", "-shortest"]
    cmd += ["-c:v", "libx264", "-preset", "ultrafast" if rapido else "medium", "-crf", "20", "-pix_fmt", "yuv420p",
            "-movflags", "+faststart", str(saida)]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)

    capa = None
    for q in range(n_quadros):
        tg = q / FPS
        i = max(k for k, s in enumerate(inicios) if s <= tg + 1e-9)
        tl = tg - inicios[i]
        quadro = cenas[i].desenhar(tl)
        if i > 0 and tl < TRANSICAO:  # crossfade com a cena anterior
            anterior = cenas[i - 1].desenhar(cenas[i - 1].dur + tl)
            quadro = Image.blend(anterior, quadro, suave(tl / TRANSICAO))
        rgb = quadro.convert("RGB")
        if capa is None and tg >= 1.4:
            capa = rgb.copy()
        proc.stdin.write(rgb.tobytes())
        if q % (FPS * 3) == 0:
            print(f"  {saida.name}: {tg:4.1f}s / {total:.1f}s", flush=True)
    proc.stdin.close()
    if proc.wait() != 0:
        sys.exit("ffmpeg falhou")
    if capa is not None:
        capa.save(saida.with_suffix(".jpg"), quality=90)
    print(f"ok -> {saida}  ({total:.1f}s)")


def main():
    ap = argparse.ArgumentParser(description="Gera vídeos 9:16 de achadinhos (sem voz).")
    ap.add_argument("dados", type=Path, help="JSON com marca e lista de produtos")
    ap.add_argument("--formato", choices=["caiu", "top5", "todos"], default="todos")
    ap.add_argument("--produto", help="id do produto para o formato 'caiu' (padrão: o de maior queda)")
    ap.add_argument("--ids", help="ids separados por vírgula para o top5 (padrão: os 5 de maior queda)")
    ap.add_argument("--titulo", default="5 achados de casa")
    ap.add_argument("--subtitulo", default="")
    ap.add_argument("--musica", type=Path, help="mp3/m4a opcional para embutir (só música licenciada)")
    ap.add_argument("--saida", type=Path, default=AQUI / "saida")
    ap.add_argument("--rapido", action="store_true", help="codifica mais rápido (prévia)")
    a = ap.parse_args()

    dados = json.loads(a.dados.read_text(encoding="utf-8"))
    marca = dados.get("marca", "RADAR DO ACHADO").upper()
    prods = [Produto(p, a.dados.parent) for p in dados["produtos"]]
    por_id = {p.id: p for p in prods}

    usados = set()
    if a.formato in ("caiu", "todos"):
        prod = por_id[a.produto] if a.produto else max(prods, key=lambda p: p.queda)
        usados.add(prod.id)
        renderizar(video_caiu(prod, marca), a.saida / f"caiu-{prod.id}.mp4", a.musica, a.rapido)
    if a.formato in ("top5", "todos"):
        if a.ids:
            sel = [por_id[i] for i in a.ids.split(",")]
        else:
            sel = sorted((p for p in prods if p.id not in usados), key=lambda p: -p.queda)[:5]
        if len(sel) < 5:
            print("aviso: menos de 5 produtos para o top5; usando", len(sel))
        renderizar(video_top5(sel, marca, a.titulo, a.subtitulo), a.saida / "top5.mp4", a.musica, a.rapido)


if __name__ == "__main__":
    main()
