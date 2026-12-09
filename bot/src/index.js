// Bot do Verão de Ofertas: posta as ofertas da fila nos horários do config.json.
//   npm start      -> fica rodando e posta nos horários
//   npm run agora  -> posta a próxima oferta da fila agora e sai
import cron from 'node-cron';
import { lerConfig } from './config.js';
import { conectar } from './conexao.js';
import { proximasPendentes, atualizarOferta } from './fila.js';
import { formatarOferta } from './formatar.js';

let config;
try {
  config = lerConfig();
} catch (e) {
  console.error('❌ ' + e.message);
  process.exit(1);
}
const modoAgora = process.argv.includes('--agora');
const esperar = (ms) => new Promise((r) => setTimeout(r, ms));
const sortear = ([min, max]) => (min + Math.random() * (max - min)) * 1000;
const agora = () => new Date().toLocaleString('pt-BR', { timeZone: config.fusoHorario });

async function enviarOferta(sock, oferta) {
  const texto = formatarOferta(oferta, { aviso: config.avisoNoFinal });
  for (const grupo of config.grupos) {
    let foiComImagem = false;
    if (config.enviarImagem && /^https?:\/\//i.test(oferta.imagem || '')) {
      try {
        await sock.sendMessage(grupo, { image: { url: oferta.imagem }, caption: texto });
        foiComImagem = true;
      } catch (e) {
        console.warn(`   (não deu para enviar a imagem: ${e.message}; enviando só o texto)`);
      }
    }
    if (!foiComImagem) await sock.sendMessage(grupo, { text: texto });
    if (config.grupos.length > 1) await esperar(sortear([5, 15]));
  }
}

let rodando = false;
async function rodada(estado, quantidade) {
  if (rodando) return;
  if (!estado.conectado || !estado.sock) {
    console.warn(`[${agora()}] Sem conexão com o WhatsApp; as ofertas continuam na fila.`);
    return;
  }
  rodando = true;
  try {
    const lote = proximasPendentes(quantidade);
    if (!lote.length) {
      console.log(`[${agora()}] Fila vazia. Adicione ofertas com "npm run adicionar" ou "npm run importar".`);
      return;
    }
    for (let i = 0; i < lote.length; i++) {
      const o = lote[i];
      try {
        await enviarOferta(estado.sock, o);
        atualizarOferta(o.id, { status: 'postada', postadaEm: new Date().toISOString() });
        console.log(`[${agora()}] ✅ Postada: ${o.titulo}`);
      } catch (e) {
        const tentativas = (o.tentativas || 0) + 1;
        atualizarOferta(o.id, { tentativas, ultimoErro: e.message, ...(tentativas >= 3 ? { status: 'erro' } : {}) });
        console.error(`[${agora()}] ❌ Falhou (${tentativas}/3): ${o.titulo}: ${e.message}`);
      }
      if (i < lote.length - 1) await esperar(sortear(config.intervaloEntreOfertasSegundos));
    }
  } finally {
    rodando = false;
  }
}

const estado = conectar({
  aoConectar: async () => {
    if (!modoAgora) return;
    await esperar(3000); // dá tempo da sessão terminar de sincronizar
    await rodada(estado, 1);
    await esperar(3000);
    process.exit(0);
  },
});

if (!modoAgora) {
  for (const h of config.horarios) {
    const [hora, minuto] = h.split(':').map(Number);
    cron.schedule(`${minuto} ${hora} * * *`, () => rodada(estado, config.ofertasPorHorario), { timezone: config.fusoHorario });
  }
  console.log(`🗓️ Postando ${config.ofertasPorHorario} oferta(s) às ${config.horarios.join(', ')} (${config.fusoHorario}) em ${config.grupos.length} grupo(s).`);
}

process.on('SIGINT', () => { console.log('\nAté logo! ☀️'); process.exit(0); });
