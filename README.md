# gastos-cli

Aplicação de linha de comando para controlar gastos pessoais. Não requer
dependências externas: usa a biblioteca padrão do Python e SQLite.

## Funcionalidades

- Registrar gastos com valor, categoria, descrição e data
- Listar gastos com filtros por mês e categoria
- Consultar resumo por categoria e total
- Remover gastos pelo identificador
- Armazenar valores em centavos no SQLite

## Requisitos

- Python 3.10 ou superior

## Instalação

```bash
git clone https://github.com/yofaelz/Gastos.cli.git
cd Gastos.cli
python -m pip install -e .
```

O comando `gastos` ficará disponível após a instalação. Também é possível
executar sem instalar usando `python -m gastos`.

## Uso

```bash
gastos add 32.90 comida -d "almoço"
gastos add 120 transporte --data 2026-12-01
gastos list --mes 2026-12
gastos list --categoria comida
gastos summary --mes 2026-12
gastos remove 1
```

Use `gastos --help` ou `gastos <comando> --help` para ver as opções. O banco
SQLite é criado por padrão em `~/.gastos/gastos.db`; informe `--db caminho.db`
antes do subcomando para usar outro arquivo.

## Testes

```bash
python -m unittest discover -s tests -v
```

O GitHub Actions executa os testes com Python 3.10, 3.11 e 3.12 em cada push
para `main` e pull request.

## Licença

MIT