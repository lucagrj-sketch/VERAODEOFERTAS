#!/usr/bin/env python3
"""
Formato "post": fundo branco com cabeçalho de perfil, gancho com emoji e o vídeo do anúncio embaixo.
(estilo dos canais de achadinhos com vídeo do produto em uso)

Fluxo por produto:
  1. avalia o vídeo do anúncio (avaliar_video.py) -> reprova vídeo ruim
  2. corta o melhor trecho (8-15 s, onde tem mais movimento)
  3. escreve o gancho (do JSON ou de um molde, pelo público do produto)
  4. monta o quadro 9:16 e codifica (áudio mudo: a música entra no app)

Uso:
  python gerar_post.py exemplo/posts-teste.json
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
from functools import lru_cache
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from avaliar_video import avaliar
from gerar_video import FPS, H, W, fonte

AQUI = Path(__file__).resolve().parent
BRANCO, PRETO, CINZA = (255, 255, 255), (20, 20, 20), (120, 120, 120)

# zonas: topo ~210 coberto pelo app; texto do gancho entre 380 e ~640; vídeo dali até embaixo
TOPO = 230
LADO = 60
RAIO = 30

MOLDES = [
    "NÃO mostre isso para quem ama {paixao}! 😱",
    "POV: você ama {paixao} e descobriu isso 😍",
    "Todo {persona} vai querer isso 🔥",
    "Tragam um prêmio pra quem inventou isso 🏆😳",
    "Eu não sabia que precisava disso até ver 👀",
    "O presente perfeito pra quem ama {paixao} não exis... 🎁😮",
]

FONTES_EMOJI = [AQUI / "fontes" / "NotoColorEmoji.ttf", Path("/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf")]


def gancho_por_molde(prod: dict, indice: int) -> str:
    dados = {"paixao": prod.get("paixao", "casa bonita"), "persona": prod.get("persona", "mundo")}
    moldes = [m for m in MOLDES if all("{" + k + "}" not in m or prod.get(k) for k in dados)] or MOLDES[3:5]
    return moldes[indice % len(moldes)].format(**dados)


# ----------------------------------------------------------------------------- emoji + texto
def e_emoji(ch: str) -> bool:
    cp = ord(ch)
    return cp >= 0x1F000 or 0x2600 <= cp <= 0x27BF or cp in (0x2B50, 0x2B55, 0x231A, 0x23F0, 0x203C, 0x2049)


def e_modificador(ch: str) -> bool:
    cp = ord(ch)
    return cp in (0xFE0F, 0x200D) or 0x1F3FB <= cp <= 0x1F3FF


@lru_cache(maxsize=128)
def emoji_img(seq: str, tam: int) -> Image.Image | None:
    for caminho in FONTES_EMOJI:
        if caminho.exists():
            f = ImageFont.truetype(str(caminho), 109)  # fonte bitmap: só existe no tamanho 109
            break
    else:
        return None
    im = Image.new("RGBA", (180, 140), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((10, 5), seq, font=f, embedded_color=True)
    caixa = im.getbbox()
    if not caixa:
        return None
    im = im.crop(caixa)
    return im.resize((max(1, round(im.width * tam / im.height)), tam), Image.LANCZOS)


def pedacos(palavra: str):
    """Separa uma palavra em trechos de texto e de emoji (com modificadores/ZWJ juntos)."""
    out, atual, emo = [], "", False
    for ch in palavra:
        if e_modificador(ch) and emo:
            atual += ch
            continue
        este = e_emoji(ch)
        if atual and este != emo:
            out.append((atual, emo))
            atual = ""
        if este and atual and not e_modificador(atual[-1]):  # cada emoji é um bloco
            out.append((atual, True))
            atual = ""
        atual += ch
        emo = este
    if atual:
        out.append((atual, emo))
    return out


def largura_palavra(palavra: str, f: ImageFont.FreeTypeFont, tam_emoji: int) -> float:
    w = 0.0
    for txt, emo in pedacos(palavra):
        if emo:
            im = emoji_img(txt, tam_emoji)
            w += (im.width if im else 0) + 4
        else:
            w += f.getlength(txt)
    return w


def desenhar_gancho(base: Image.Image, texto: str, y0: int, largura: int, tam=54, max_linhas=3) -> int:
    """Desenha o gancho centralizado com emoji colorido. Retorna o y final."""
    while True:
        f = fonte("semi", tam)
        tam_emoji = int(tam * 1.05)
        esp = f.getlength(" ")
        linhas, atual, w_atual = [], [], 0.0
        for p in texto.split(" "):
            wp = largura_palavra(p, f, tam_emoji)
            if atual and w_atual + esp + wp > largura:
                linhas.append((atual, w_atual))
                atual, w_atual = [p], wp
            else:
                w_atual = w_atual + (esp if atual else 0) + wp
                atual.append(p)
        if atual:
            linhas.append((atual, w_atual))
        if len(linhas) <= max_linhas or tam <= 34:
            break
        tam -= 4

    d = ImageDraw.Draw(base)
    alt_linha = int(tam * 1.32)
    y = y0
    for palavras, w in linhas:
        x = (W - w) / 2
        base_y = y + int(tam * 0.95)
        for i, p in enumerate(palavras):
            if i:
                x += esp
            for txt, emo in pedacos(p):
                if emo:
                    im = emoji_img(txt, tam_emoji)
                    if im:
                        base.alpha_composite(im, (int(x + 2), int(base_y - tam_emoji * 0.86)))
                        x += im.width + 4
                else:
                    d.text((x, base_y), txt, font=f, fill=PRETO, anchor="ls")
                    x += f.getlength(txt)
        y += alt_linha
    return y


# ----------------------------------------------------------------------------- quadro fixo
def avatar(caminho: str | None, nome: str, lado: int) -> Image.Image:
    if caminho and Path(caminho).exists():
        im = Image.open(caminho).convert("RGB")
        m = min(im.size)
        im = im.crop(((im.width - m) // 2, (im.height - m) // 2, (im.width + m) // 2, (im.height + m) // 2))
        im = im.resize((lado, lado), Image.LANCZOS).convert("RGBA")
    else:  # avatar provisório: círculo escuro com ícone de radar
        s = 4
        im = Image.new("RGBA", (lado * s, lado * s), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        d.ellipse((0, 0, lado * s - 1, lado * s - 1), fill=(24, 22, 20))
        c = lado * s / 2
        for r, wd in ((0.30, 3), (0.17, 3)):
            rr = lado * s * r
            d.ellipse((c - rr, c - rr, c + rr, c + rr), outline=(255, 205, 46), width=wd * s)
        d.ellipse((c - 3 * s, c - 3 * s, c + 3 * s, c + 3 * s), fill=(255, 205, 46))
        d.line([(c, c), (c + lado * s * 0.26, c - lado * s * 0.18)], fill=(255, 205, 46), width=3 * s)
        im = im.resize((lado, lado), Image.LANCZOS)
    mascara = Image.new("L", (lado * 4, lado * 4), 0)
    ImageDraw.Draw(mascara).ellipse((0, 0, lado * 4 - 1, lado * 4 - 1), fill=255)
    im.putalpha(mascara.resize((lado, lado), Image.LANCZOS))
    return im


def fundo_fixo(perfil: dict, gancho: str, topo: int = TOPO) -> tuple[Image.Image, tuple[int, int, int, int]]:
    base = Image.new("RGBA", (W, H), BRANCO + (255,))
    lado = 96
    av = avatar(perfil.get("avatar"), perfil["nome"], lado)
    f_nome, f_arroba = fonte("bold", 36), fonte("medium", 30)
    w_txt = max(f_nome.getlength(perfil["nome"]), f_arroba.getlength(perfil["arroba"]))
    x0 = int((W - (lado + 22 + w_txt)) / 2)
    base.alpha_composite(av, (x0, topo))
    d = ImageDraw.Draw(base)
    d.text((x0 + lado + 22, topo + 44), perfil["nome"], font=f_nome, fill=PRETO, anchor="ls")
    d.text((x0 + lado + 22, topo + 84), perfil["arroba"], font=f_arroba, fill=CINZA, anchor="ls")

    y_fim = desenhar_gancho(base, gancho, topo + lado + 60, W - 2 * LADO - 40)
    caixa_video = (LADO, y_fim + 30, W - LADO, H - 40)
    return base, caixa_video


def marca_dagua(texto: str, w: int, h: int) -> Image.Image:
    camada = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    f = fonte("semi", 30)
    d = ImageDraw.Draw(camada)
    d.text((w - 28, h * 0.62), texto, font=f, fill=(255, 255, 255, 110), anchor="rs", stroke_width=2,
           stroke_fill=(0, 0, 0, 40))
    return camada


# ----------------------------------------------------------------------------- render
def renderizar_post(perfil: dict, prod: dict, base_dir: Path, saida: Path, indice=0, forcar=False) -> bool:
    video = base_dir / prod["video"]
    nota = avaliar(str(video), float(prod.get("duracao_max", 12)))
    print(f"[{prod['id']}] nota {nota.nota}/100 {'APROVADO' if nota.aprovado else 'REPROVADO'} {nota.motivos or ''}")
    if not nota.aprovado and not forcar:
        return False

    gancho = prod.get("gancho") or gancho_por_molde(prod, indice)
    fundo, (x0, y0, x1, y1) = fundo_fixo(perfil, gancho)
    bw, bh = x1 - x0, y1 - y0
    # não esticar vídeo deitado/quadrado num quadro alto: a altura acompanha o formato (corta no máx. ~20% dos lados)
    bh = min(bh, int(bw * nota.altura / nota.largura * 1.2))
    sobra = (1500 - TOPO) - (y0 + bh - TOPO)  # vídeo baixo: centraliza o bloco na área visível
    if sobra > 0:
        fundo, (x0, y0, x1, _) = fundo_fixo(perfil, gancho, TOPO + sobra // 2)
    bw -= bw % 2
    bh -= bh % 2
    fundo_rgb = fundo.convert("RGB")
    mascara = Image.new("L", (bw, bh), 0)
    ImageDraw.Draw(mascara).rounded_rectangle((0, 0, bw - 1, bh - 1), RAIO, fill=255)
    wm = marca_dagua(perfil["arroba"], bw, bh)
    wm_rgb, wm_a = wm.convert("RGB"), wm.getchannel("A")

    dur = min(float(prod.get("duracao_max", 12)), max(nota.duracao, 6.0))
    loop = ["-stream_loop", "-1"] if nota.duracao < dur else []
    inicio = nota.melhor_inicio if not loop else 0.0
    dec = subprocess.Popen(
        ["ffmpeg", "-v", "error", *loop, "-ss", f"{inicio:.2f}", "-t", f"{dur:.2f}", "-i", str(video), "-vf",
         f"scale={bw}:{bh}:force_original_aspect_ratio=increase,crop={bw}:{bh},fps={FPS}", "-f", "rawvideo",
         "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
    saida.parent.mkdir(parents=True, exist_ok=True)
    enc = subprocess.Popen(
        ["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
         "-i", "-", "-f", "lavfi", "-i", "anullsrc=r=44100:cl=stereo", "-map", "0:v", "-map", "1:a", "-c:a", "aac",
         "-shortest", "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p",
         "-movflags", "+faststart", str(saida)], stdin=subprocess.PIPE)

    tam = bw * bh * 3
    n, capa = 0, None
    while True:
        bruto = dec.stdout.read(tam)
        if len(bruto) < tam:
            break
        q = Image.frombytes("RGB", (bw, bh), bruto)
        q.paste(wm_rgb, (0, 0), wm_a)
        quadro = fundo_rgb.copy()
        quadro.paste(q, (x0, y0), mascara)
        enc.stdin.write(quadro.tobytes())
        if n == int(FPS * 1.0):
            capa = quadro
        n += 1
    dec.wait()
    enc.stdin.close()
    if enc.wait() != 0:
        sys.exit("ffmpeg falhou")
    if capa:
        capa.save(saida.with_suffix(".jpg"), quality=90)
    print(f"ok -> {saida} ({n / FPS:.1f}s) gancho: {gancho}")
    return True


def main():
    ap = argparse.ArgumentParser(description="Vídeos no formato 'post' com o vídeo do anúncio.")
    ap.add_argument("dados", type=Path)
    ap.add_argument("--saida", type=Path, default=AQUI / "saida")
    ap.add_argument("--forcar", action="store_true", help="gera mesmo se o vídeo for reprovado")
    a = ap.parse_args()
    d = json.loads(a.dados.read_text(encoding="utf-8"))
    for i, prod in enumerate(d["produtos"]):
        renderizar_post(d["perfil"], prod, a.dados.parent, a.saida / f"post-{prod['id']}.mp4", i, a.forcar)


if __name__ == "__main__":
    main()
