// Reaproveita o mesmo formatador da página do gerador (docs/formatar.js),
// para a mensagem do bot sair idêntica à prévia.
import { createRequire } from 'node:module';

const require = createRequire(import.meta.url);
const F = require('../../docs/formatar.js');

export const { LOJAS, lerPreco, formatarReais, calcularDesconto, formatarOferta, validarOferta } = F;
