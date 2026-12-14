# Livraria Hexagonal

API REST de uma livraria que gerencia livros, membros e empréstimos, feita para estudar
**arquitetura hexagonal (ports & adapters)** em Python. Inspirada em
[dev-lusaja/fastapi-hexagonal](https://github.com/dev-lusaja/fastapi-hexagonal).

A ideia central: **as regras de negócio não sabem que existe HTTP nem banco de dados.** Elas
declaram o que precisam por meio de interfaces (*portas*), e o mundo externo se encaixa nelas
(*adaptadores*).

## Como rodar

### Local (Windows, PowerShell)

```powershell
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
.venv\Scripts\python -m pytest
.venv\Scripts\python -m uvicorn app.main:application --reload
```

No Linux ou macOS, troque `.venv\Scripts\python` por `.venv/bin/python`.

Abra <http://localhost:8000/docs> para testar os endpoints pelo navegador. Os dados ficam em
`library.db`; para usar outro banco, defina a variável `DATABASE_URL`.

### Docker

| Comando | O que faz |
|---|---|
| `make build` | Monta a imagem |
| `make up` | Monta a imagem e sobe a API em <http://localhost:8000/docs> |
| `make logs` | Acompanha os logs |
| `make down` | Derruba a API (os dados continuam no volume) |
| `make test` | Roda todos os testes dentro do container |

### Se aparecer "Uma política de Controle de Aplicativo bloqueou este arquivo"

O Smart App Control do Windows bloqueia as DLLs não assinadas do pacote padrão do SQLAlchemy.
Por isso o `requirements.txt` instala, só no Windows, a versão em Python puro, que não tem DLL.
Se o erro aparecer, recrie o `.venv` com os comandos acima. Não é preciso desligar a proteção.

## O hexágono deste projeto

```
      ADAPTADORES DE ENTRADA                                 ADAPTADORES DE SAÍDA
      (infrastructure/handlers)                   (infrastructure/repositories e clock)

                          ____________________________________
                         /                                    \
                        /             APPLICATION              \
                       /                                        \
 HTTP                 /   BookService  MemberService  LoanService \
  |                  /                                            \
  |  books.py ---> [BookUseCases]     +------------+     [BookRepository] <--- SqlAlchemy | InMemory
  |                |                  |   DOMAIN   |                  |
  |  members.py -> [MemberUseCases]   |            |   [MemberRepository] <--- SqlAlchemy | InMemory
  |                |                  |  Book      |                  |
  |  loans.py ---> [LoanUseCases]     |  Member    |     [LoanRepository] <--- SqlAlchemy | InMemory
  |                |                  |  Loan      |                  |
  |                |                  |            |         [UnitOfWork] <--- SqlAlchemy | InMemory
  |                 \                 +------------+                 /
  |                  \                                        [Clock] <------- System | Fixed
  |                   \                                          /
                       \________________________________________/

        [Colchetes] = portas: interfaces ABC declaradas em app/domain
        O container (infrastructure/container) escolhe o adaptador de cada porta
```

As setas dos dois lados apontam para dentro. O `LoanService` *usa* o banco, mas quem *depende* é o
banco: é `SqlAlchemyLoanRepository` que importa `LoanRepository`, nunca o contrário. Essa é a
inversão de dependência.

## As camadas

| Camada | O que é | Por que existe |
|---|---|---|
| `app/domain` | Entidades com as regras, portas e exceções. Só biblioteca padrão. | É a parte que tem valor próprio. Isolada, pode ser lida e testada sem banco nem web, e não muda quando um framework muda. |
| `app/application` | Services, que implementam os casos de uso, e validators. | Coordena o passo a passo (buscar, pedir que as entidades decidam, gravar) sem misturar isso com as regras nem com a tecnologia. |
| `app/infrastructure` | FastAPI, Pydantic, SQLAlchemy, relógio e container. | Concentra tudo que é substituível. É a única camada com bibliotecas externas. |

A regra `domain <- application <- infrastructure` é conferida por um teste,
[`test_architecture.py`](test/unit/test_architecture.py): importar SQLAlchemy no domínio, por
exemplo, quebra a suíte.

### As portas

| Porta | Direção | Para que serve |
|---|---|---|
| `BookUseCases`, `MemberUseCases`, `LoanUseCases` | entrada | O que a API pode pedir ao núcleo |
| `BookRepository`, `MemberRepository`, `LoanRepository` | saída | Guardar e recuperar entidades |
| `Clock` | saída | Saber que dia é hoje. Com o `FixedClock`, o teste avança 15 dias em um instante |
| `UnitOfWork` | saída | Gravar tudo ou nada. Emprestar altera o livro **e** cria o empréstimo; se a segunda gravação falhar, a primeira é desfeita |

### O caminho de um empréstimo

1. `POST /loans` chega em [`handlers/loans.py`](app/infrastructure/handlers/loans.py), que chama
   a porta `LoanUseCases`.
2. [`LoanService.lend_book`](app/application/services/loan.py) busca o livro e o membro pelas
   portas de saída.
3. As entidades decidem: `member.ensure_can_borrow(...)` e `book.lend()`.
4. O service grava as duas mudanças dentro do `UnitOfWork`.
5. Se uma regra falhar, a exceção do domínio sobe até
   [`handlers/errors.py`](app/infrastructure/handlers/errors.py), que a converte em HTTP.

## Regras de negócio

| # | Regra | Onde está |
|---|---|---|
| 1 | Só empresta se houver cópia disponível | `Book.lend` |
| 2 | Membro inativo não pega livro | `Member.ensure_can_borrow` |
| 3 | Máximo de 3 empréstimos ativos | `Member.ensure_can_borrow` |
| 4 | Quem tem atraso não pega outro livro | `Member.ensure_can_borrow` |
| 5 | Prazo de 14 dias | `Loan.create` |
| 6 | Emprestar e devolver ajustam as cópias e a data de devolução | `Book.lend`, `Book.give_back`, `Loan.mark_returned` |
| 7 | Não se devolve duas vezes | `Loan.mark_returned` |
| 8 | ISBN único | `BookService.register_book` |

Decisões que a especificação deixava em aberto:

- O atraso começa no dia **seguinte** ao vencimento.
- Um membro desativado ainda pode devolver livros.
- `PATCH /books/{id}` não aceita um total menor que o número de cópias emprestadas.
- O ISBN é guardado sem hífens e o dígito verificador é conferido. O ISBN-10 e o ISBN-13 de uma
  mesma edição contam como ISBNs diferentes.

## Endpoints

| Método e rota | O que faz |
|---|---|
| `POST /books` | Cadastra um livro |
| `GET /books` | Lista os livros |
| `GET /books/{id}` | Busca um livro |
| `PATCH /books/{id}` | Atualiza `total_copies` |
| `POST /members` | Cadastra um membro |
| `GET /members` | Lista os membros |
| `PATCH /members/{id}/deactivate` | Desativa um membro |
| `GET /members/{id}/loans` | Lista os empréstimos ativos do membro |
| `POST /loans` | Empresta (`book_id`, `member_id`) |
| `POST /loans/{id}/return` | Devolve |
| `GET /loans/overdue` | Lista os empréstimos atrasados |

Erros: **404** não encontrado, **409** regra de negócio impediu, **422** dados inválidos.

## Como trocar o SQLite por outro banco

`domain/` e `application/` não mudam em nenhum dos casos.

### Outro banco relacional (ex.: PostgreSQL)

Os repositórios SQLAlchemy continuam servindo.

1. Adicione o driver ao `requirements.txt` (ex.: `psycopg[binary]`).
2. Defina `DATABASE_URL=postgresql+psycopg://usuario:senha@host/livraria`.
3. Cuide da concorrência. No SQLite, o `BEGIN IMMEDIATE` em
   [`database.py`](app/infrastructure/repositories/sqlalchemy/database.py) impede que duas
   requisições emprestem a mesma cópia. Ele não existe no PostgreSQL; lá, o equivalente é bloquear
   a linha lida, passando `with_for_update=True` ao `session.get(...)` dos repositórios de livros,
   membros e empréstimos.

### Outra tecnologia (ex.: MongoDB)

1. Crie `infrastructure/repositories/mongo/` com classes que implementem `BookRepository`,
   `MemberRepository`, `LoanRepository` e `UnitOfWork`.
2. Inclua esses adaptadores em
   [`test_repository_contract.py`](test/integration/test_repository_contract.py). Se os testes
   passarem, eles se comportam como os atuais.
3. Troque os providers em [`container.py`](app/infrastructure/container/container.py):

   ```python
   book_repository = providers.Singleton(MongoBookRepository, database)
   ```

4. Ajuste a inicialização em [`fast_api.py`](app/infrastructure/fast_api.py), que hoje cria as
   tabelas do SQLAlchemy.

## Testes

| Pasta | O que testa | Usa banco? |
|---|---|---|
| `test/unit/domain` | As regras, direto nas entidades | Não |
| `test/unit/application` | Os casos de uso, com repositórios InMemory e `FixedClock` | Não |
| `test/unit/test_architecture.py` | A regra de dependência entre camadas | Não |
| `test/integration/test_repository_contract.py` | Se InMemory e SQLAlchemy se comportam igual | SQLite temporário |
| `test/integration/test_*_api.py` | A API completa, via HTTP | SQLite temporário |

Os testes de cada regra têm o número dela no nome. Para rodar só os da regra 4:

```powershell
.venv\Scripts\python -m pytest -k rule_4 -v
```
