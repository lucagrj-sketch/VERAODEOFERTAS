# Gerador de vídeos de achadinhos (Python, sem voz)

Gera vídeos verticais 9:16 (1080x1920, 30 fps) prontos para TikTok, Reels, Shorts e Shopee Vídeo.
A trilha sai muda: a música é escolhida no próprio app na hora de postar
(ou passe `--musica faixa.mp3` para embutir uma música licenciada).

## Formatos

| Formato | Duração | Roteiro |
|---|---|---|
| `caiu` | ~18 s | gancho "CAIU X%" → detalhes e avaliações → gráfico do histórico de preço → antes/hoje → "o link tá no canal" |
| `top5` | ~27 s | "5 achados que caíram de preço" → contagem 5 → 1 (maior queda por último) → chamada |
| `post` (`gerar_post.py`) | 8–15 s | fundo branco estilo post: perfil + gancho com emoji + **vídeo do anúncio** embaixo, com marca d'água |

## Formato "post" com o vídeo do anúncio

```bash
python avaliar_video.py video.mp4            # nota 0-100, motivos e melhor trecho
python gerar_post.py exemplo/posts-teste.json  # avalia, corta o melhor trecho e monta
```

- O avaliador reprova vídeo parado (carrossel de foto), escuro, borrado, curto ou de baixa resolução (nota mínima 60).
- O corte pega a janela com mais movimento (até `duracao_max`, padrão 12 s); vídeo curto entra em loop.
- O gancho vem do campo `gancho` ou de um molde ("NÃO mostre isso para quem ama {paixao}! 😱", "POV: ...",
  "Todo {persona} vai querer isso 🔥"...), usando `paixao` e `persona` do produto.
- Sem selo de verificado: só foto de perfil, nome e @.
- Use só o vídeo do próprio anúncio. Vídeo de outro criador ou com marca d'água de outra rede dá denúncia de direitos.

## Como usar

```bash
pip install pillow        # e ter o ffmpeg instalado
python gerar_video.py exemplo/produtos-teste.json --formato todos --produto tapete
```

Os vídeos (e uma capa .jpg) saem em `saida/`.

## Formato do JSON

```json
{
  "marca": "RADAR DO ACHADO",
  "produtos": [
    {
      "id": "tapete",
      "nome": "Tapete Boho Geométrico 1,20 x 1,80 m",
      "imagens": ["imagens/tapete_1.jpg", "imagens/tapete_2.jpg"],
      "preco_atual": 169.90,
      "historico": [289.9, 285.9, "... um preço por dia, o último é hoje"],
      "nota": 4.8,
      "vendidos": "2,3 mil",
      "beneficios": ["Esquenta a sala na hora", "Pelo baixo: fácil de limpar"]
    }
  ]
}
```

Sem `historico`, o script inventa um a partir de `preco_normal` (só para teste).
Em produção o histórico vem do coletor de preços.

## Créditos das imagens de teste

As fotos em `exemplo/imagens/` são do **Amazon Berkeley Objects (ABO)**, licença CC BY 4.0
(https://amazon-berkeley-objects.s3.amazonaws.com/index.html). Nomes, preços, notas e históricos
do exemplo são inventados. Fontes: Inter (SIL Open Font License).
