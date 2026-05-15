const state = {
  equipamentos: [],
  localizacoes: [],
  responsaveis: [],
  baixaTargetId: null,
};

const form = document.getElementById('equipment-form');
const cards = document.getElementById('cards');
const message = document.getElementById('message');
const summary = document.getElementById('summary');
const baixaDialog = document.getElementById('baixa-dialog');
const baixaForm = document.getElementById('baixa-form');
const baixaItem = document.getElementById('baixa-item');

const fields = [
  'equipment-id',
  'patrimonio',
  'nome',
  'tipo',
  'marca',
  'modelo',
  'numero_serie',
  'localizacao_id',
  'responsavel_id',
  'estado_uso',
  'observacoes',
];

function el(id) {
  return document.getElementById(id);
}

async function api(path, options = {}) {
  const response = await fetch(path, {
    headers: { 'Content-Type': 'application/json' },
    ...options,
  });

  const payload = await response.json();
  if (!response.ok) {
    throw new Error(payload.erro || 'Erro ao executar operação.');
  }
  return payload;
}

function showMessage(text) {
  message.textContent = text;
  message.classList.remove('hidden');
  window.setTimeout(() => message.classList.add('hidden'), 3500);
}

function fillSelect(selectId, items, placeholder) {
  const select = el(selectId);
  select.innerHTML = '';

  const first = document.createElement('option');
  first.value = '';
  first.textContent = placeholder;
  select.appendChild(first);

  for (const item of items) {
    const option = document.createElement('option');
    option.value = item.id;
    option.textContent = item.nome;
    select.appendChild(option);
  }
}

function fillFilterLocation() {
  const select = el('filter-localizacao');
  select.innerHTML = '<option value="">Todas as localizações</option>';
  for (const item of state.localizacoes) {
    const option = document.createElement('option');
    option.value = item.id;
    option.textContent = item.nome;
    select.appendChild(option);
  }
}

function collectFormData() {
  return {
    patrimonio: el('patrimonio').value,
    nome: el('nome').value,
    tipo: el('tipo').value,
    marca: el('marca').value,
    modelo: el('modelo').value,
    numero_serie: el('numero_serie').value,
    localizacao_id: el('localizacao_id').value,
    responsavel_id: el('responsavel_id').value,
    estado_uso: el('estado_uso').value,
    observacoes: el('observacoes').value,
  };
}

function clearForm() {
  form.reset();
  el('equipment-id').value = '';
  el('form-title').textContent = 'Cadastrar equipamento';
  el('cancel-edit').classList.add('hidden');
}

function editEquipment(id) {
  const item = state.equipamentos.find((equipamento) => equipamento.id === id);
  if (!item) return;

  el('equipment-id').value = item.id;
  el('patrimonio').value = item.patrimonio || '';
  el('nome').value = item.nome || '';
  el('tipo').value = item.tipo || '';
  el('marca').value = item.marca || '';
  el('modelo').value = item.modelo || '';
  el('numero_serie').value = item.numero_serie || '';
  el('localizacao_id').value = item.localizacao_id || '';
  el('responsavel_id').value = item.responsavel_id || '';
  el('estado_uso').value = item.estado_uso || 'Bom';
  el('observacoes').value = item.observacoes || '';

  el('form-title').textContent = 'Editar equipamento';
  el('cancel-edit').classList.remove('hidden');
  window.scrollTo({ top: 0, behavior: 'smooth' });
}

function openBaixaDialog(id) {
  const item = state.equipamentos.find((equipamento) => equipamento.id === id);
  if (!item) return;

  state.baixaTargetId = id;
  baixaItem.textContent = `${item.patrimonio} — ${item.nome}`;
  el('motivo_baixa').value = '';
  baixaDialog.showModal();
}

function renderCards() {
  cards.innerHTML = '';

  if (state.equipamentos.length === 0) {
    cards.innerHTML = '<p>Nenhum equipamento encontrado para os filtros selecionados.</p>';
    summary.textContent = '0 equipamentos encontrados.';
    return;
  }

  const ativos = state.equipamentos.filter((item) => item.status === 'Ativo').length;
  const baixados = state.equipamentos.filter((item) => item.status === 'Baixado').length;
  summary.textContent = `${state.equipamentos.length} equipamentos encontrados — ${ativos} ativos e ${baixados} baixados.`;

  for (const item of state.equipamentos) {
    const card = document.createElement('article');
    card.className = 'card';

    const statusClass = item.status === 'Ativo' ? 'ativo' : 'baixado';
    const baixaInfo = item.status === 'Baixado'
      ? `<div><strong>Baixa:</strong> ${formatDate(item.data_baixa)} — ${escapeHtml(item.motivo_baixa || '')}</div>`
      : '';

    card.innerHTML = `
      <div class="card-header">
        <div>
          <h3>${escapeHtml(item.nome)}</h3>
          <p class="meta">${escapeHtml(item.patrimonio)} • ${escapeHtml(item.tipo)}</p>
        </div>
        <span class="badge ${statusClass}">${escapeHtml(item.status)}</span>
      </div>
      <div class="details">
        <div><strong>Localização:</strong> ${escapeHtml(item.localizacao_nome || '-')}</div>
        <div><strong>Responsável:</strong> ${escapeHtml(item.responsavel_nome || '-')}</div>
        <div><strong>Estado:</strong> ${escapeHtml(item.estado_uso || '-')}</div>
        <div><strong>Marca/modelo:</strong> ${escapeHtml([item.marca, item.modelo].filter(Boolean).join(' / ') || '-')}</div>
        ${baixaInfo}
        ${item.observacoes ? `<div><strong>Obs.:</strong> ${escapeHtml(item.observacoes)}</div>` : ''}
      </div>
      <div class="card-actions">
        <button class="ghost" type="button" data-action="edit" data-id="${item.id}">Editar</button>
        ${item.status === 'Ativo' ? `<button class="danger" type="button" data-action="baixa" data-id="${item.id}">Baixar</button>` : ''}
      </div>
    `;

    cards.appendChild(card);
  }
}

function escapeHtml(value) {
  return String(value)
    .replaceAll('&', '&amp;')
    .replaceAll('<', '&lt;')
    .replaceAll('>', '&gt;')
    .replaceAll('"', '&quot;')
    .replaceAll("'", '&#039;');
}

function formatDate(value) {
  if (!value) return '-';
  const date = new Date(value);
  if (Number.isNaN(date.getTime())) return value;
  return date.toLocaleString('pt-BR');
}

async function loadReferenceData() {
  const [localizacoes, responsaveis] = await Promise.all([
    api('/api/localizacoes'),
    api('/api/responsaveis'),
  ]);

  state.localizacoes = localizacoes;
  state.responsaveis = responsaveis;

  fillSelect('localizacao_id', localizacoes, 'Selecione');
  fillSelect('responsavel_id', responsaveis, 'Sem responsável específico');
  fillFilterLocation();
}

async function loadEquipamentos() {
  const params = new URLSearchParams();
  const q = el('search').value.trim();
  const status = el('filter-status').value;
  const tipo = el('filter-tipo').value;
  const localizacao = el('filter-localizacao').value;

  if (q) params.set('q', q);
  if (status) params.set('status', status);
  if (tipo) params.set('tipo', tipo);
  if (localizacao) params.set('localizacao_id', localizacao);

  state.equipamentos = await api(`/api/equipamentos?${params.toString()}`);
  renderCards();
}

form.addEventListener('submit', async (event) => {
  event.preventDefault();

  const id = el('equipment-id').value;
  const data = collectFormData();

  try {
    if (id) {
      await api(`/api/equipamentos/${id}`, { method: 'PUT', body: JSON.stringify(data) });
      showMessage('Equipamento atualizado com sucesso.');
    } else {
      await api('/api/equipamentos', { method: 'POST', body: JSON.stringify(data) });
      showMessage('Equipamento cadastrado com sucesso.');
    }

    clearForm();
    await loadEquipamentos();
  } catch (error) {
    showMessage(error.message);
  }
});

baixaForm.addEventListener('submit', async (event) => {
  event.preventDefault();

  try {
    await api(`/api/equipamentos/${state.baixaTargetId}/baixa`, {
      method: 'POST',
      body: JSON.stringify({ motivo_baixa: el('motivo_baixa').value }),
    });

    baixaDialog.close();
    showMessage('Baixa registrada com sucesso.');
    await loadEquipamentos();
  } catch (error) {
    showMessage(error.message);
  }
});

cards.addEventListener('click', (event) => {
  const button = event.target.closest('button');
  if (!button) return;

  const id = Number(button.dataset.id);
  if (button.dataset.action === 'edit') editEquipment(id);
  if (button.dataset.action === 'baixa') openBaixaDialog(id);
});

for (const filterId of ['search', 'filter-status', 'filter-tipo', 'filter-localizacao']) {
  el(filterId).addEventListener('input', loadEquipamentos);
}

el('cancel-edit').addEventListener('click', clearForm);
el('cancel-baixa').addEventListener('click', () => baixaDialog.close());

async function start() {
  try {
    await loadReferenceData();
    await loadEquipamentos();
  } catch (error) {
    showMessage(error.message);
  }
}

start();
