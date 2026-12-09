# ☀️ Verão de Ofertas

Tudo para montar e tocar um grupo de ofertas no WhatsApp com links de afiliado (Magalu, Amazon, Mercado Livre, AliExpress e outras).

## O que tem aqui

| Pasta / arquivo | O que é |
|---|---|
| [`plano/PLANO-DO-GRUPO.md`](plano/PLANO-DO-GRUPO.md) | Estratégia: posicionamento, estrutura no WhatsApp, afiliados, curadoria, horários, calendário do verão, crescimento, métricas e checklist de lançamento |
| [`plano/mensagens-prontas.md`](plano/mensagens-prontas.md) | Descrição do grupo, boas-vindas, regras, convites, textos para status e bio |
| [`docs/index.html`](docs/index.html) | **Página de entrada** com o botão para entrar no grupo |
| [`docs/gerador.html`](docs/gerador.html) | **Gerador de posts**: preenche produto, preço, cupom e link; sai a mensagem pronta para o WhatsApp e a fila do bot |
| [`docs/config.js`](docs/config.js) | Nome, link do grupo e redes sociais usados pelo site |
| [`bot/`](bot/README.md) | **Bot** que posta as ofertas da fila no grupo em horários fixos |

## Começo rápido

1. Leia o [plano](plano/PLANO-DO-GRUPO.md) e siga o **checklist de lançamento** no final.
2. Crie o grupo/comunidade e cole o link de convite em [`docs/config.js`](docs/config.js).
3. Publique o site (abaixo) e use o link na bio e nos status.
4. Monte as ofertas no gerador e poste: manualmente (copiar e colar) ou com o [bot](bot/README.md).

## Publicar o site no GitHub Pages (grátis)

1. No GitHub, abra o repositório e vá em **Settings > Pages**.
2. Em **Build and deployment**, escolha **Deploy from a branch**.
3. Selecione o branch principal e a pasta **`/docs`**. Salve.
4. Em alguns minutos o site fica em `https://SEU-USUARIO.github.io/NOME-DO-REPOSITORIO/`.
   - Página de entrada: `.../`
   - Gerador: `.../gerador.html` (não aparece em buscadores, mas qualquer pessoa com o link abre; não tem nada secreto nele)

O site também funciona abrindo os arquivos `docs/index.html` e `docs/gerador.html` direto no navegador do computador.

## Usar o gerador

1. Abra `docs/gerador.html`.
2. Preencha produto, loja, preços, cupom e o **link de afiliado**. A prévia mostra a mensagem como vai aparecer no WhatsApp.
3. **Copiar mensagem**: cola no grupo. **Abrir no WhatsApp**: abre o WhatsApp com o texto pronto.
4. **Adicionar à fila do bot**: junta várias ofertas; depois clique em **Baixar ofertas.json** e importe no bot.

Exemplo de mensagem gerada:

```
🚨 *Ventilador de Mesa 40cm*

~De R$ 249,90~
✅ *Por R$ 139,90* (44% OFF)
🎟️ Cupom: *VERAO10*
🚚 Frete grátis

💛 Mercado Livre
👉 https://...

_Preço e estoque podem mudar a qualquer momento._
```

## Aviso importante sobre o bot

O bot usa uma biblioteca **não oficial** do WhatsApp. Existe risco de o número ser **banido**. Use um chip só para o grupo e poste em volume baixo. Detalhes no [README do bot](bot/README.md).
