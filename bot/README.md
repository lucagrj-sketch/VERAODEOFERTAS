# 🤖 Bot do Verão de Ofertas

Posta sozinho as ofertas da fila no grupo de WhatsApp, em horários fixos, com um intervalo aleatório entre uma oferta e outra.

> ⚠️ **Leia antes:** o bot usa o [Baileys](https://github.com/WhiskeySockets/Baileys), uma biblioteca **não oficial** que conecta como se fosse o "WhatsApp Web". O WhatsApp pode **banir o número** que usa automação. Para diminuir o risco:
> - use um **chip só para o grupo**, nunca o seu número pessoal;
> - poste **poucas ofertas por dia** (o padrão é 8) e só no seu grupo;
> - nunca use o bot para chamar pessoas no privado nem para adicionar gente em grupo.

## 1. Instalar

Precisa do [Node.js](https://nodejs.org) 20 ou mais novo.

```bash
cd bot
```

```bash
npm install
```

## 2. Conectar o número e descobrir o ID do grupo

1. Crie o grupo (ou a comunidade) no celular com o número do bot e deixe esse número como **administrador**.
2. Rode:

```bash
npm run grupos
```

3. Na primeira vez aparece um **QR Code** no terminal. No celular do bot: **WhatsApp > Configurações > Dispositivos conectados > Conectar dispositivo** e escaneie.
4. O comando lista os grupos com o ID de cada um (algo como `120363012345678901@g.us`).

O login fica salvo na pasta `bot/auth/`. **Não compartilhe essa pasta com ninguém**: ela dá acesso à conta. Ela já está no `.gitignore` para não subir para o GitHub.

## 3. Configurar

Copie o exemplo e edite:

```bash
cp config.example.json config.json
```

| Campo | O que é |
|---|---|
| `grupos` | Lista de IDs de grupo que vão receber as ofertas |
| `fusoHorario` | Fuso dos horários (`America/Sao_Paulo` serve para a maior parte do Brasil) |
| `horarios` | Horários das postagens, no formato `"HH:MM"` |
| `ofertasPorHorario` | Quantas ofertas sair em cada horário |
| `intervaloEntreOfertasSegundos` | Espera aleatória entre uma oferta e outra: `[mínimo, máximo]` |
| `enviarImagem` | Se a oferta tiver link de imagem, manda a foto com o texto embaixo |
| `avisoNoFinal` | Coloca "Preço e estoque podem mudar a qualquer momento" no fim |

## 4. Colocar ofertas na fila

Três jeitos:

- **Pelo gerador (mais fácil):** abra `docs/gerador.html`, vá clicando em **Adicionar à fila do bot**, depois em **Baixar ofertas.json**, e importe:

```bash
npm run importar -- ~/Downloads/ofertas.json
```

- **Pelo terminal**, respondendo perguntas:

```bash
npm run adicionar
```

- **Ver como está a fila:**

```bash
npm run fila
```

A fila fica em `bot/dados/fila.json`. Ofertas inválidas (sem link, sem preço) e links que já estão na fila são ignorados. As ofertas saem na ordem em que entraram.

## 5. Rodar

Deixa o bot ligado, postando nos horários:

```bash
npm start
```

Posta **a próxima oferta agora** e fecha (bom para testar):

```bash
npm run agora
```

Se a conexão cair, o bot reconecta sozinho. Se um envio falhar 3 vezes, a oferta fica marcada como `erro` e aparece em `npm run fila`.

### Deixar rodando 24h

O bot só posta enquanto estiver ligado. Opções:

- um computador que fica sempre ligado;
- uma VPS barata (Linux) com o [pm2](https://pm2.keymetrics.io) para manter o processo de pé e religar depois de reiniciar:

```bash
npm install -g pm2
```

```bash
pm2 start src/index.js --name verao-ofertas
```

```bash
pm2 save
```

Na VPS, faça o passo 2 (`npm run grupos`) pelo terminal da própria VPS para ler o QR Code lá.

## Testes

```bash
npm run teste
```

## Problemas comuns

- **"O WhatsApp desconectou este aparelho"**: apague a pasta `bot/auth` e rode `npm run grupos` para ler um QR Code novo.
- **"O bot foi aberto em outro lugar"**: tem duas cópias do bot rodando com a mesma sessão. Feche uma.
- **A imagem não vai**: o link precisa ser direto para a foto (terminando em `.jpg`, `.png` ou `.webp`, por exemplo). Se falhar, o bot manda só o texto.
- **Quer ver mais detalhes do que está acontecendo:** rode com `LOG_LEVEL=info npm start`.
