// Adiciona uma oferta à fila respondendo perguntas no terminal.
import readline from 'node:readline/promises';
import { stdin as input, stdout as output } from 'node:process';
import { adicionarOfertas } from './fila.js';
import { formatarOferta, LOJAS } from './formatar.js';

const rl = readline.createInterface({ input, output });
const perguntar = async (texto) => (await rl.question(texto)).trim();

const chaves = Object.keys(LOJAS);
console.log('\n☀️ Nova oferta (deixe em branco o que for opcional)\n');
const o = {};
o.titulo = await perguntar('Produto: ');
console.log(chaves.map((k, i) => `  ${i + 1}) ${LOJAS[k].nome || 'Outra'}`).join('\n'));
const n = Number(await perguntar('Loja (número): ')) - 1;
o.loja = chaves[n] || 'outra';
if (o.loja === 'outra') o.nomeLoja = await perguntar('Nome da loja: ');
o.precoAntigo = await perguntar('Preço "de" (opcional): ');
o.precoNovo = await perguntar('Preço "por": ');
o.cupom = await perguntar('Cupom (opcional): ');
o.parcelamento = await perguntar('Parcelamento (opcional): ');
o.frete = /^s/i.test(await perguntar('Frete grátis? (s/n): '));
o.observacao = await perguntar('Observação (opcional): ');
o.link = await perguntar('Link de afiliado: ');
o.imagem = await perguntar('Link da imagem (opcional): ');

console.log('\n----- Prévia -----\n' + formatarOferta(o) + '\n------------------\n');
if (/^s/i.test(await perguntar('Adicionar à fila? (s/n): '))) {
  const { adicionadas, ignoradas } = adicionarOfertas([o]);
  if (adicionadas.length) console.log('✅ Adicionada!');
  for (const i of ignoradas) console.log(`⚠️ Não adicionada: ${i.motivo}`);
} else {
  console.log('Cancelado.');
}
rl.close();
