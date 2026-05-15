# Sistema de Inventário de TI

Protótipo web para controle de ativos de hardware em uma escola pública.

## Funcionalidades implementadas

- Cadastro de equipamentos.
- Consulta/listagem de equipamentos em cards responsivos.
- Filtros por texto, tipo, localização e status.
- Baixa de equipamentos, com motivo e data.
- Controle de localização e responsável.
- Persistência em banco SQLite local.
- Interface simples com HTML, CSS e JavaScript.
- Back-end em Python usando apenas biblioteca padrão.

## Como executar

1. Abra o terminal na pasta do projeto.
2. Execute:

```bash
python server.py
```

3. Acesse no navegador:

```text
http://localhost:8000
```

O banco `inventory.db` será criado automaticamente na primeira execução.

## Estrutura do projeto

```text
inventario-ti/
├── README.md
├── server.py
├── web/
│   ├── index.html
│   ├── styles.css
│   └── app.js
└── docs/
    └── evidencias_para_relatorio.md
```

## Banco de dados

O sistema usa SQLite com três entidades principais:

- `localizacoes`: salas, laboratórios e setores da escola.
- `responsaveis`: pessoas responsáveis pelos equipamentos.
- `equipamentos`: ativos de hardware cadastrados.

## Observação acadêmica

Este protótipo atende ao escopo do relatório parcial: cadastro, consulta e baixa de ativos de hardware, sem incluir licenças de software, rede ou módulos administrativos avançados.
