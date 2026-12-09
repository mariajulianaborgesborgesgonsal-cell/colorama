# Etapa 6 – Testabilidade e Proposta de Refatoração

**Responsável: Yasmin Rodrigues**

## 1. Conceito de testabilidade

A testabilidade é uma característica da qualidade de software que representa a facilidade de realizar testes, verificar comportamentos e identificar possíveis defeitos no código. Um software com boa testabilidade apresenta responsabilidades bem definidas e menor dependência de componentes externos.

## 2. Método selecionado

O método escolhido foi `erase_line`, pertencente à classe `WinTerm`, localizada no arquivo `colorama/winterm.py`.

Esse método é responsável por apagar caracteres de uma linha do terminal, considerando a posição do cursor e o modo de exclusão selecionado.

Na análise inicial, o método apresentou cobertura C0 e C1 de 0%, demonstrando a necessidade de novos testes.

## 3. Dificuldades identificadas

O método apresenta dificuldades para ser testado isoladamente porque depende diretamente da API Win32 do Windows.

Além disso, reúne diferentes responsabilidades, como:

- Obter informações do buffer do terminal.
- Identificar a posição do cursor.
- Calcular a quantidade de caracteres que serão apagados.
- Executar operações de escrita no console.

Essas dependências aumentam a complexidade dos testes automatizados.

## 4. Código antes da refatoração

O cálculo da quantidade de caracteres está diretamente associado às informações obtidas do console:

```python
csbi = win32.GetConsoleScreenBufferInfo(handle)
cells_to_erase = csbi.dwSize.X - csbi.dwCursorPosition.X
```

## 5. Proposta de refatoração

A proposta consiste em separar a lógica de cálculo das operações realizadas no terminal, aplicando o Princípio da Responsabilidade Única (SRP).

Para isso, sugere-se a criação de uma função auxiliar pura:

```python
def _line_erase_span(mode, width, x, y):
    if mode == 0:
        return x, y, width - x
    if mode == 1:
        return 0, y, x
    if mode == 2:
        return 0, y, width
    return None
```

Essa função permite calcular a região que será apagada sem depender diretamente da API Win32. O método original continua responsável pela comunicação com o terminal.

## 6. Exemplo de teste automatizado

```python
def test_erase_span_from_cursor(self):
    self.assertEqual(
        _line_erase_span(0, 80, 12, 5),
        (12, 5, 68)
    )
```

Nesse exemplo, o terminal possui 80 colunas e o cursor está localizado na posição horizontal 12 e vertical 5. Portanto, a quantidade esperada de caracteres a serem apagados é 68.

## 7. Benefícios da refatoração

- Maior facilidade para realizar testes unitários.
- Redução da dependência da API do Windows na lógica de cálculo.
- Melhor organização e legibilidade do código.
- Separação de responsabilidades.
- Maior facilidade de manutenção.
- Possibilidade de testar diferentes cenários de forma isolada.

## 8. Conclusão

A análise demonstrou que a separação de responsabilidades pode melhorar significativamente a testabilidade do método `erase_line`.

A refatoração apresentada é uma proposta de melhoria que busca preservar o comportamento original do software. O código de produção não foi modificado nesta etapa.