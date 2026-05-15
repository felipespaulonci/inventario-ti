# Evidências sugeridas para o relatório

## 1. Tela inicial do sistema

Inserir uma captura da tela mostrando:

- título do sistema;
- formulário de cadastro;
- lista de equipamentos cadastrados.

Legenda sugerida:

> Figura 1 — Tela inicial do protótipo do Sistema de Inventário de TI.

## 2. Cadastro de equipamento

Inserir uma captura da tela com o formulário preenchido antes de salvar um novo item.

Legenda sugerida:

> Figura 2 — Formulário de cadastro de ativo de hardware com dados de patrimônio, tipo, localização e estado de uso.

## 3. Consulta dos equipamentos

Inserir uma captura da tela com os cards dos equipamentos e os filtros disponíveis.

Legenda sugerida:

> Figura 3 — Consulta de ativos cadastrados com filtros por status, tipo e localização.

## 4. Baixa de equipamento

Inserir uma captura da janela de baixa e outra do item já marcado como baixado.

Legenda sugerida:

> Figura 4 — Registro de baixa de equipamento com motivo e data.

## 5. Banco de dados

Inserir uma imagem ou diagrama simples com as três entidades:

- localizacoes;
- responsaveis;
- equipamentos.

Texto sugerido:

> A estrutura do banco de dados foi organizada em três entidades principais. A entidade `equipamentos` armazena os ativos de hardware e se relaciona com `localizacoes` e `responsaveis`, permitindo identificar onde cada item está alocado e quem é o responsável por sua utilização ou controle.

## 6. Testes práticos realizados

Tabela sugerida para incluir no relatório:

| Teste | Resultado esperado | Resultado obtido |
|---|---|---|
| Cadastro de equipamento obrigatório | Sistema salva o item quando os campos obrigatórios são preenchidos | Aprovado |
| Cadastro sem patrimônio | Sistema impede o cadastro | Aprovado |
| Consulta por texto | Sistema retorna equipamentos compatíveis com a busca | Aprovado |
| Filtro por status | Sistema separa itens ativos e baixados | Aprovado |
| Baixa de equipamento | Sistema registra baixa, data e motivo | Aprovado |
