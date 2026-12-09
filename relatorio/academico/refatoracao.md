# Proposta de refatoração de WinTerm.erase_line

Na versão fixa, o construtor de WinTerm consulta o console imediatamente.
Uma chamada a erase_line busca os dados do buffer, decide a faixa de células
e executa duas escritas na API do Windows. A decisão sobre a faixa poderia
ser verificada com inteiros e tuplas. No desenho atual, isolar essa decisão
requer preparar uma fronteira Win32, inclusive para construir o objeto.
A proposta separa a decisão determinística dos efeitos de I/O, segundo o
princípio da responsabilidade única.

## Antes

Trecho de produção de `colorama/winterm.py` no commit fixo, com comentários abreviados.

```python
def erase_line(self, mode=0, on_stderr=False):
    handle = win32.STDOUT
    if on_stderr:
        handle = win32.STDERR
    csbi = win32.GetConsoleScreenBufferInfo(handle)
    if mode == 0:
        from_coord = csbi.dwCursorPosition
        cells_to_erase = csbi.dwSize.X - csbi.dwCursorPosition.X
    elif mode == 1:
        from_coord = win32.COORD(0, csbi.dwCursorPosition.Y)
        cells_to_erase = csbi.dwCursorPosition.X
    elif mode == 2:
        from_coord = win32.COORD(0, csbi.dwCursorPosition.Y)
        cells_to_erase = csbi.dwSize.X
    else:
        return
    win32.FillConsoleOutputCharacter(handle, ' ', cells_to_erase, from_coord)
    win32.FillConsoleOutputAttribute(handle, self.get_attrs(), cells_to_erase, from_coord)
```

## Depois, como proposta

O helper fica no módulo. O método mantém o contrato existente, inclusive a
leitura do buffer para modo inválido e a quantidade de células do modo 1.
A proposta pode ser avaliada separadamente da contribuição de testes.

```python
def _line_erase_span(mode, width, x, y):
    if mode == 0:
        return x, y, width - x
    if mode == 1:
        return 0, y, x
    if mode == 2:
        return 0, y, width
    return None

# Dentro de WinTerm
def erase_line(self, mode=0, on_stderr=False):
    handle = win32.STDERR if on_stderr else win32.STDOUT
    csbi = win32.GetConsoleScreenBufferInfo(handle)
    cursor = csbi.dwCursorPosition
    span = _line_erase_span(mode, csbi.dwSize.X, cursor.X, cursor.Y)
    if span is None:
        return
    x, y, cells = span
    coord = win32.COORD(x, y)
    win32.FillConsoleOutputCharacter(handle, ' ', cells, coord)
    win32.FillConsoleOutputAttribute(handle, self.get_attrs(), cells, coord)
```

## Esboço do teste viabilizado

```python
def test_erase_span_from_cursor(self):
    self.assertEqual(_line_erase_span(0, 80, 12, 5), (12, 5, 68))
```

Esse teste seria executável com valores de entrada e saída puros, sem
construir WinTerm ou fornecer uma API de console. Os testes da Etapa 7
exercitam a implementação original e verificam o contrato com a API.
