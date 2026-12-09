// Mostra o resumo da fila.
import { lerFila } from './fila.js';
import { lerPreco, formatarReais } from './formatar.js';

const fila = lerFila();
const por = (s) => fila.filter((o) => o.status === s);
console.log(`\n📦 Pendentes: ${por('pendente').length}   ✅ Postadas: ${por('postada').length}   ❌ Com erro: ${por('erro').length}\n`);
for (const o of por('pendente').slice(0, 20)) {
  const p = lerPreco(o.precoNovo);
  console.log(`  • ${o.titulo}${p ? ` - ${formatarReais(p)}` : ''}`);
}
if (por('pendente').length > 20) console.log(`  ... e mais ${por('pendente').length - 20}`);
for (const o of por('erro')) console.log(`  ❌ ${o.titulo}: ${o.ultimoErro}`);
console.log('');
