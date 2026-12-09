# Roteiro de estudo para a defesa oral

## Apresentação de 14 minutos e 30 segundos

1. Escopo e versão, 0:00–1:00. Explique a finalidade da biblioteca, a licença e por que o grupo congelou uma revisão. Mostre a tag. Verifique com a turma a confirmação da reserva.
2. Build e suíte, 1:00–2:15. Diferencie compilar bytecode, montar uma wheel, instalar e executar a suíte. Explique como o log preservou stdout como TTY. Cite os 52 testes originais aprovados.
3. Pirâmide, 2:15–3:30. Mostre 40 unidades, 12 integrações e zero testes de sistema. Defenda a classificação usando testExtractParams e test_native_windows_ansi. Explique o critério de fronteira real usado para testGetAttrs.
4. Cobertura inicial, 3:30–5:00. Leia numerador e denominador, sem usar a coluna combinada Cover. Mostre a lacuna em winterm.py e as saídas ausentes de erase_line.
5. Métricas de projeto, 5:00–7:00. Calcule CC = 1 + 4 = 5 no código de erase_line. Explique o exemplo LCOM de StreamWrapper e liste como CBO recebe dependências explícitas. Confirme as fórmulas do livro antes de apresentar equivalência com a disciplina.
6. FIRST e dublês, 7:00–9:00. Apresente o critério de amostragem. Contraste um fluxo em memória com um mock de chamada. Explique por que a asserção de testDelegatesWrite aceita um argumento errado e por que o T ficou indeterminado.
7. Testabilidade, 9:00–10:30. Mostre o custo de montar WinTerm para testar uma subtração. Explique como o helper puro permite passar 80, 12 e 5 e conferir a tupla (12, 5, 68).
8. Contribuição, 10:30–12:30. Explique os modos 0, 1 e 2 e o retorno antecipado. Aponte onde se confere destino, caractere, atributo e faixa. Mostre 56 testes aprovados e os ganhos de C0 e C1.
9. Mutação, 12:30–14:00. Use M03 para explicar por que o teste falha com 80 no lugar de 68. Explique por que M10 sobrevive no domínio inteiro. Informe as taxas brutas e a diferença entre cobertura e poder de detecção.
10. Síntese, 14:00–14:30. Retome o encadeamento: cobertura revelou uma lacuna, quatro casos cobriram as decisões, asserções detectaram mudanças concretas.

## Perguntas para praticar

Por que a versão é fixa? Para que o denominador, a suíte e as métricas se refiram ao mesmo código. A comparação mantém o código de produção e altera a suíte.

Por que a execução preliminar teve pulos? O setup de dez testes exige stdout.isatty(). O log é escrito no stream próprio do TestRunner, mantendo stdout do processo no terminal.

Por que não há teste de sistema? O critério pede um consumidor usando a biblioteca ponta a ponta e verificação do efeito no terminal. As demonstrações em demos não fazem parte da suíte descoberta.

Como pode haver diferença entre C0, C1 e CC? C0 acompanha linhas executáveis, C1 acompanha saídas observadas de decisões e CC estima a quantidade de caminhos independentes no grafo. Uma decisão binária pode aparecer como duas saídas em C1 e acrescentar um ponto à CC.

O que significa LCOM 57 em WinTerm? No critério de acesso direto, há 74 pares disjuntos e 17 com interseção. A classe tem responsabilidades diferentes e chamadas indiretas não são propagadas pela contagem. Um valor isolado não prova necessidade de dividir a classe.

Por que CBO de WinTerm é 2 com tantas chamadas Win32? O critério conta tipos referenciados explicitamente, WinStyle e COORD. As funções do módulo Win32 são dependências relevantes para testabilidade, mas ficam fora da variante de CBO escolhida.

Qual é a diferença entre stub e mock neste trabalho? O stub fornece as dimensões e posição do buffer. O mock permite afirmar que foi pedido ao console o preenchimento de 68 células com espaço e atributo 7.

Os novos testes verificam apagamento real? Eles verificam cálculo e interação esperada com a API simulada. A verificação física em um console está fora desses quatro cenários.

Qual é a limitação do bônus? Dez alterações dirigidas no mesmo método. A taxa observada descreve essa seleção. M10 preserva o comportamento para os modos inteiros, por isso a taxa bruta e a taxa sem o equivalente têm denominadores diferentes.

## Preparação prática

Cada integrante deve conseguir abrir um log, localizar o método no commit de referência, calcular uma métrica e explicar um dublê sem depender de quem executou o comando. Ensaiem em até 15 minutos. Tenham a tabela de cobertura, o código dos testes e os logs de mutação à mão durante as perguntas.
