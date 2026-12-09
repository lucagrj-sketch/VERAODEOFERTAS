// Lista os grupos do número conectado, para você copiar o ID para o config.json.
import { conectar } from './conexao.js';

conectar({
  aoConectar: async (sock) => {
    const grupos = Object.values(await sock.groupFetchAllParticipating());
    if (!grupos.length) {
      console.log('\nEste número não está em nenhum grupo ainda.');
    } else {
      console.log('\nSeus grupos (copie o ID para "grupos" no config.json):\n');
      for (const g of grupos.sort((a, b) => (a.subject || '').localeCompare(b.subject || ''))) {
        console.log(`  ${g.subject || '(sem nome)'}\n    ID: ${g.id}   membros: ${g.participants?.length ?? '?'}\n`);
      }
    }
    process.exit(0);
  },
});
