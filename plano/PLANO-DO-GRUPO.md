# ☀️ Plano do grupo Verão de Ofertas

Grupo de ofertas no WhatsApp que ganha comissão com links de afiliado da Shopee, Mercado Livre, Amazon, Magalu e outras lojas.

---

## 1. Posicionamento

**Promessa:** "As promoções do verão chegam antes no seu celular. Poucas, conferidas e sem spam."

**Diferencial:** muitos grupos de oferta mandam dezenas de links por hora e as pessoas silenciam ou saem. O Verão de Ofertas aposta no contrário:

- **poucas ofertas por dia** (6 a 10), em horários fixos;
- **toda oferta conferida** (histórico de preço, avaliação da loja/vendedor);
- **foco no tema do verão**, que dá identidade e assunto para divulgar.

**Categorias principais:** moda praia, ventiladores e climatizadores, protetor solar e beleza, praia e piscina (cadeira, guarda-sol, cooler, boia), viagem (mala, organizadores), eletrônicos (fone, caixa de som, power bank). Fora do verão, o grupo continua como "ofertas do dia" e o tema muda com as datas do calendário.

## 2. Estrutura no WhatsApp

| Formato | Para quê | Observações |
|---|---|---|
| **Comunidade** com grupo de **Avisos** (recomendado) | Grupo principal das ofertas | Só admins postam nos Avisos. O número dos membros fica escondido dos outros participantes da comunidade. Dá para criar grupos extras (ex.: "Moda praia", "Eletrônicos") dentro dela quando crescer. |
| Grupo comum | Se quiser começar mais simples | Limite de 1.024 pessoas por grupo. Configure **"Somente admins podem enviar mensagens"**. Quando lotar, crie o "Verão de Ofertas 2". |
| Canal do WhatsApp | Complemento para alcance | Sem limite de seguidores, ninguém vê o número de ninguém. O bot deste repositório **não** posta em canal: poste manualmente com o gerador. |

**Configurações do grupo:**
- Somente admins enviam mensagens e editam dados do grupo.
- Foto: logo com ☀️ e o nome. Descrição: ver `mensagens-prontas.md`.
- Link de convite fixo no site (`docs/config.js`).
- Use um **chip exclusivo** para o grupo (principalmente se for usar o bot).

## 3. Programas de afiliados

Cadastre-se em todos; cada um tem regras próprias que **você precisa ler e seguir** (alguns proíbem certos tipos de divulgação ou exigem que o preço exibido esteja atualizado).

| Programa | Onde se cadastrar | Observações |
|---|---|---|
| Shopee Afiliados | Painel de afiliados da Shopee | Gera link curto pelo painel ou pelo app. Bom para achadinhos baratos e cupons. |
| Mercado Livre | Programa de Afiliados do Mercado Livre | Gera link pela barra de afiliado ao navegar logado no site. |
| Amazon Associados | associados.amazon.com.br | A conta precisa fazer vendas nos primeiros meses para ser aprovada de vez. Leia as regras sobre exibição de preço. |
| Magalu | Parceiro Magalu | Monta uma "loja" com seus links. |
| AliExpress | AliExpress Portals | Bom para eletrônicos e acessórios baratos; avise sobre prazo de entrega. |

**Dica:** quando o programa permitir, use **IDs de rastreamento diferentes** para o WhatsApp, o Instagram e o site. Assim você sabe de onde vêm as vendas.

## 4. Curadoria: como escolher uma oferta

Antes de postar, a oferta precisa passar neste checklist:

- [ ] **O desconto é real?** Confira o histórico de preço em comparadores (Zoom, Buscapé) e, na Amazon, em extensões de histórico de preço. "De R$ 500 por R$ 250" em produto que sempre custou R$ 260 não entra.
- [ ] **Loja/vendedor confiável?** Loja oficial, MercadoLíder, ou vendedor com boas avaliações e muitas vendas.
- [ ] **Avaliação do produto** de pelo menos ~4,3 estrelas, com várias avaliações.
- [ ] **O link funciona e o cupom está ativo?** Teste o link de afiliado antes.
- [ ] **Faz sentido para o público?** Tema do verão, utilidade, preço que chama atenção.

**Onde garimpar:** página de ofertas do dia de cada loja, cupons do painel de afiliados, campanhas das lojas (datas como 12.12), "mais vendidos" de cada categoria.

## 5. Rotina de postagem

| Horário | Por quê | Sugestão de conteúdo |
|---|---|---|
| 09:00 | Começo do dia | Oferta forte do dia (a melhor) |
| 12:30 | Almoço, celular na mão | Achadinhos baratos, cupons |
| 18:30 | Saída do trabalho | Casa, eletrônicos |
| 21:00 | Noite, mais tempo para comprar | Moda, beleza, itens mais caros |

- **2 ofertas por horário** (8 por dia) é um bom começo. Ajuste olhando quem sai do grupo.
- **Oferta relâmpago** muito boa pode sair fora do horário, com moderação.
- **Domingo:** pode postar menos, ou um "resumo da semana".
- O bot deste repositório faz isso sozinho (`bot/config.json`).

**Fluxo diário (30-40 min):**
1. Garimpar 10-15 ofertas e passar no checklist.
2. Gerar os links de afiliado.
3. Montar cada post no **gerador** (`docs/gerador.html`) e adicionar à fila.
4. Baixar o `ofertas.json` e importar no bot (ou copiar e colar no grupo, se for manual).

## 6. Calendário do verão 2026/2027

O verão começa em **21 de dezembro** e vai até **20 de março**. Datas para planejar campanhas:

| Data | Oportunidade |
|---|---|
| **12/12** | Campanha 12.12 (forte na Shopee e outras lojas). **Vale lançar o grupo antes disso.** |
| Até ~20/12 | Presentes de Natal (último prazo de entrega) |
| 26/12 a 31/12 | Ano Novo: roupa branca, praia, viagem, festa |
| Janeiro | Férias: viagem, praia, piscina, ventilador e climatizador no auge do calor |
| Fim de jan. a fev. | Volta às aulas: material escolar, mochilas, notebook |
| Começo de fevereiro | Carnaval: fantasias, glitter, protetor, power bank, pochete |
| 15/03 | Dia do Consumidor: muitas lojas fazem promoções grandes |
| Março | Fim do verão: liquidação de moda praia e ventiladores |

## 7. Crescimento

**Semana 1, lançamento:**
- Convide família, amigos e colegas (mensagem pronta em `mensagens-prontas.md`). Peça para cada um chamar mais 2 pessoas.
- Poste o link nos seus **status** do WhatsApp todo dia com a melhor oferta.
- Publique o site (`docs/`) no GitHub Pages e use o link na bio.

**Semanas 2 a 4:**
- **Instagram/TikTok:** vídeos curtos "achadinhos do verão até R$ 50", "testei o ventilador mais vendido". O link da bio leva para o site, e o site leva para o grupo.
- **Prova de economia:** quando alguém do grupo comprar e mandar foto ou print, peça autorização e use na divulgação.
- **Parcerias:** troque divulgação com outros grupos/perfis de nichos parecidos (maternidade, fitness, universitários da sua cidade).
- **Indicação:** de vez em quando, uma mensagem pedindo para encaminhar o link a quem gosta de promoção.

**Não faça:** adicionar pessoas sem permissão, comprar listas de números ou mandar mensagem no privado para desconhecidos. Isso dá ban, irrita as pessoas e pode violar a LGPD.

## 8. Métricas para acompanhar (toda semana)

| Métrica | Onde ver | Sinal de alerta |
|---|---|---|
| Membros (entradas e saídas) | Info do grupo | Muita saída depois de um horário: postando demais ou ofertas fracas |
| Cliques por link | Painel de cada afiliado | Categoria que ninguém clica: postar menos dela |
| Vendas e comissão | Painel de cada afiliado | Muitos cliques e poucas vendas: preço ou loja ruim |
| Ofertas que mais venderam | Painéis | Repetir o tipo de produto e o horário |

Anote numa planilha simples: data, membros, cliques, vendas, comissão por loja.

## 9. Cuidados legais e de reputação

- **Transparência:** deixe claro (descrição do grupo, site, regras) que os links são de afiliado e que você pode ganhar comissão. O CONAR orienta identificar quando há publicidade.
- **Preço pode mudar:** sempre avise (o gerador já coloca o aviso no final de cada post).
- **Privacidade (LGPD):** não exporte, venda nem use os números dos membros para outra coisa.
- **Regras de cada programa** de afiliados e **termos do WhatsApp**: leia e siga. Automação não oficial pode levar ao banimento do número.
- **Golpes:** avise no grupo que vocês **nunca** chamam ninguém no privado pedindo pagamento ou dados. Golpistas copiam grupos de oferta.

## 10. Checklist de lançamento

- [ ] Chip exclusivo ativo com WhatsApp (de preferência WhatsApp Business)
- [ ] Cadastro nos programas de afiliados (Shopee, Mercado Livre, Amazon, Magalu, AliExpress)
- [ ] Logo/foto do grupo
- [ ] Comunidade/grupo criado, com "somente admins enviam mensagens"
- [ ] Descrição e mensagem fixada de regras (ver `mensagens-prontas.md`)
- [ ] Link de convite colocado em `docs/config.js`
- [ ] Site publicado no GitHub Pages
- [ ] Primeiras 10-15 ofertas garimpadas para o dia do lançamento
- [ ] (Opcional) Bot configurado e testado com `npm run agora`
- [ ] Convites enviados para os primeiros contatos
