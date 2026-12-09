// Conexão com o WhatsApp (Baileys). Mostra o QR Code no terminal na primeira vez
// e reconecta sozinho se a conexão cair.
import makeWASocket, { useMultiFileAuthState, DisconnectReason, Browsers, fetchLatestBaileysVersion } from 'baileys';
import qrcode from 'qrcode-terminal';
import pino from 'pino';
import path from 'node:path';
import { RAIZ } from './config.js';

const PASTA_LOGIN = path.join(RAIZ, 'auth');

export function conectar({ aoConectar } = {}) {
  const estado = { sock: null, conectado: false, tentativas: 0 };
  const logger = pino({ level: process.env.LOG_LEVEL || 'silent' });

  async function iniciar() {
    const { state, saveCreds } = await useMultiFileAuthState(PASTA_LOGIN);
    let version;
    try { ({ version } = await fetchLatestBaileysVersion()); } catch { /* usa a versão padrão da biblioteca */ }

    const sock = makeWASocket({
      auth: state,
      logger,
      browser: Browsers.ubuntu('Verao de Ofertas'),
      markOnlineOnConnect: false,
      syncFullHistory: false,
      ...(version ? { version } : {}),
    });
    estado.sock = sock;
    sock.ev.on('creds.update', saveCreds);

    sock.ev.on('connection.update', async ({ connection, lastDisconnect, qr }) => {
      if (qr) {
        console.log('\n📱 Escaneie o QR Code abaixo no WhatsApp do número do grupo:');
        console.log('   WhatsApp > Configurações > Dispositivos conectados > Conectar dispositivo\n');
        qrcode.generate(qr, { small: true });
      }
      if (connection === 'open') {
        estado.conectado = true;
        estado.tentativas = 0;
        console.log('✅ Conectado ao WhatsApp.');
        if (aoConectar) {
          try { await aoConectar(sock); } catch (e) { console.error('Erro:', e.message); }
        }
      }
      if (connection === 'close') {
        estado.conectado = false;
        const codigo = lastDisconnect?.error?.output?.statusCode;
        if (codigo === DisconnectReason.loggedOut) {
          console.error('❌ O WhatsApp desconectou este aparelho. Apague a pasta "bot/auth" e rode de novo para ler um novo QR Code.');
          process.exit(1);
        }
        if (codigo === DisconnectReason.connectionReplaced) {
          console.error('❌ O bot foi aberto em outro lugar com a mesma sessão. Feche a outra cópia antes de continuar.');
          process.exit(1);
        }
        const espera = codigo === DisconnectReason.restartRequired ? 0 : Math.min(60, 2 ** estado.tentativas) * 1000;
        estado.tentativas++;
        if (espera) console.log(`⚠️ Conexão caiu (código ${codigo ?? '?'}). Tentando de novo em ${espera / 1000}s...`);
        setTimeout(() => iniciar().catch((e) => console.error('Falha ao reconectar:', e.message)), espera);
      }
    });
  }

  iniciar().catch((e) => { console.error('Falha ao iniciar:', e.message); process.exit(1); });
  return estado;
}
