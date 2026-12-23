// Matriz de confusão clicável e dicionário de dados. Números da saída do notebook.
(function () {
  const classes = ['Detrator', 'Neutro', 'Promotor'];
  const plural = ['detratores', 'neutros', 'promotores'];
  // linhas = classe real, colunas = classe prevista (Random Forest, conjunto de teste)
  const cm = [
    [359, 11, 0],
    [59, 44, 5],
    [0, 18, 4],
  ];
  const max = 359;
  const tbody = document.querySelector('#matriz tbody');
  const leitura = document.getElementById('matriz-leitura');

  function texto(i, j) {
    const n = cm[i][j];
    const real = cm[i].reduce((a, b) => a + b, 0);
    const prev = cm.reduce((a, r) => a + r[j], 0);
    const pctReal = ((n / real) * 100).toLocaleString('pt-BR', { maximumFractionDigits: 1 });
    if (i === j) return `<b>${n}</b> ${plural[i]} reais foram previstos corretamente: ${pctReal}% dos ${real} da classe.`;
    if (i === 0) return `<b>${n}</b> detratores reais foram previstos como ${classes[j].toLowerCase()}. São os que o modelo deixaria passar sem contato.`;
    if (j === 0) return `<b>${n}</b> ${plural[i]} reais entraram na lista de detratores, que soma ${prev} clientes. É o custo de um contato a mais.`;
    return `<b>${n}</b> ${plural[i]} reais foram previstos como ${classes[j].toLowerCase()}.`;
  }

  cm.forEach((row, i) => {
    const tr = document.createElement('tr');
    tr.innerHTML = `<td>${classes[i]}</td>`;
    row.forEach((n, j) => {
      const td = document.createElement('td');
      td.className = 'num';
      const alpha = 0.08 + 0.55 * (n / max);
      td.style.background = i === j ? `rgba(59,130,246,${alpha})` : n ? `rgba(248,113,113,${0.06 + 0.4 * (n / 60)})` : '';
      td.style.cursor = 'pointer';
      td.tabIndex = 0;
      td.textContent = n;
      td.setAttribute('aria-label', `Real ${classes[i]}, previsto ${classes[j]}: ${n}`);
      const pick = () => {
        tbody.querySelectorAll('td.num').forEach((c) => (c.style.outline = ''));
        td.style.outline = '2px solid #fff';
        leitura.innerHTML = texto(i, j);
      };
      td.addEventListener('click', pick);
      td.addEventListener('keydown', (e) => { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); pick(); } });
      tr.appendChild(td);
    });
    tbody.appendChild(tr);
  });
  tbody.querySelector('td.num').click();

  const dic = [
    ['Cliente', 'idade, região, meses de relacionamento'],
    ['Pedido', 'valor, quantidade de itens, desconto, parcelas'],
    ['Entrega', 'tempo de entrega, dias de atraso, frete, tentativas de entrega'],
    ['Atendimento', 'contatos com o suporte, dias para resolver, reclamações'],
    ['Comportamento', 'recompra em 30 dias, CSAT interno'],
    ['Alvo', 'nota de NPS de 0 a 10, agrupada em detrator, neutro e promotor'],
  ];
  document.getElementById('dicionario').innerHTML = dic
    .map(([k, v]) => `<div><div class="mono" style="color:#e5e7eb;font-weight:600">${k}</div><div class="muted">${v}</div></div>`)
    .join('');
})();
