# Gerador de vídeos de achadinhos (Python, sem voz)

Gera vídeos verticais 9:16 (1080x1920, 30 fps) prontos para TikTok, Reels, Shorts e Shopee Vídeo.
A trilha sai muda: a música é escolhida no próprio app na hora de postar
(ou passe `--musica faixa.mp3` para embutir uma música licenciada).

## Formatos

| Formato | Duração | Roteiro |
|---|---|---|
| `caiu` | ~18 s | gancho "CAIU X%" → detalhes e avaliações → gráfico do histórico de preço → antes/hoje → "o link tá no canal" |
| `top5` | ~27 s | "5 achados que caíram de preço" → contagem 5 → 1 (maior queda por último) → chamada |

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
