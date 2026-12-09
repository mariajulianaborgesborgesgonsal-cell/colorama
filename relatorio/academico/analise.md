# Análise de software e testes do Colorama

## Introdução

Em aplicações de linha de comando, cores e estilos podem distinguir informações, alertas e erros. A interpretação das sequências ANSI depende dos recursos do terminal. A biblioteca Python Colorama atua nessa fronteira ao permitir o uso de sequências ANSI e, em cenários de compatibilidade, convertê-las em operações do console do Windows. Este trabalho investiga como a suíte automatizada do projeto exercita esse comportamento e em que medida novos testes podem ampliar a cobertura e a detecção de alterações de comportamento.

### Justificativa

O Colorama oferece um caso real de manutenção de software de código aberto com escopo suficiente para combinar leitura de código, execução de testes e análise de métricas. A coexistência de conversão ANSI, manipulação de fluxos e chamadas à API Win32 permite examinar tanto a lógica isolada quanto as fronteiras de integração. A adoção de uma revisão fixa permite atribuir as diferenças medidas à ampliação da suíte, pois o código de produção é o mesmo nas duas fases.

### Objetivo geral

Avaliar a suíte automatizada e a testabilidade do Colorama em uma versão fixa e verificar o efeito de uma contribuição de testes sobre a cobertura e a detecção de mutantes.

### Objetivos específicos

1. Reproduzir o build e a execução da suíte de referência e classificar os testes por nível.
2. Medir C0 e C1, calcular LCOM, CBO e complexidade ciclomática e explicitar os critérios de cálculo.
3. Examinar uma amostra de métodos de teste à luz de FIRST e da classificação de dublês de Meszaros.
4. Identificar uma dificuldade de teste isolado, propor uma refatoração e acrescentar testes a um método pouco coberto.
5. Comparar a cobertura e a detecção de mutantes antes e depois dos novos testes.

### Metodologia

Realizou-se um estudo de caso com análise estática e dinâmica. A revisão de referência foi exportada da tag versao-analise. A suíte foi executada com unittest no Windows 11, com Python 3.14.3 e terminal interativo. A cobertura foi medida com coverage.py 7.18.0, separando linhas executáveis de saídas de decisão. A classificação da pirâmide e a leitura qualitativa foram fundamentadas na inspeção dos testes. As métricas estruturais foram calculadas por inspeção da árvore sintática, com os critérios explicitados na Etapa 4.

Adicionaram-se quatro testes para WinTerm.erase_line. A suíte e a cobertura foram medidas novamente, sob as mesmas condições e com o mesmo código de produção. Para avaliar as asserções, aplicaram-se dez mutações dirigidas em cópias separadas das duas fases.

## Contribuições registradas no Git

Maria Juliana Borges, registrada como juliana no commit original, documentou o build e a execução da suíte na Etapa 1 (relatorio/etapa1.md, e369f07). Evelyn Barbosa elaborou e complementou a medição e a interpretação de C0 e C1 na Etapa 3 (relatorio/etapa3.md, 655d0c2 e 203d69d). Yasmin Rodrigues analisou a testabilidade de WinTerm.erase_line e propôs a extração do cálculo para uma função pura na Etapa 6 (relatorio/etapa6.md, f7a3733).

Os documentos individuais permanecem no repositório com seus commits originais. A consolidação preserva os créditos por etapa e incorpora a verificação final da suíte, da cobertura e da mutação.

## 0. Projeto e versão fixa

O Colorama é uma biblioteca Python que facilita o uso de sequências ANSI de cores e estilos, inclusive em consoles Windows. Em cenários de compatibilidade, o conversor interpreta comandos ANSI e chama a interface de console correspondente. É um projeto aberto de terceiros, distribuído sob licença BSD-3-Clause. O histórico do Click confirma que versões anteriores dessa biblioteca usaram Colorama.

A unidade de comparação é a tag versao-analise, commit 841634ed2a0da5d5ac2d867db533da8131266cb2, versão interna 0.4.7dev1. O empacotamento normaliza a versão para 0.4.7.dev1. A referência foi exportada com git archive. A confirmação da reserva exclusiva na turma está pendente.

O grupo pode defender o tamanho adequado por dois critérios: a revisão integral cabe no prazo, e a biblioteca apresenta fronteiras distintas para exercitar técnicas de teste. A base tem seis arquivos Python de produção e 878 linhas físicas, contando espaços em branco e comentários. O inventário foi obtido com glob('*.py') dentro de colorama e splitlines() em cada arquivo. A conversão ANSI, os proxies de fluxos e a API Win32 oferecem comportamentos diferentes para análise.

## 1. Build, instalação e suíte

O build gerou o sdist e a wheel pelo backend Hatchling. A wheel foi instalada em um ambiente virtual separado. A importação a partir de site-packages foi validada e os 52 testes empacotados passaram. A cobertura da suíte de referência foi medida a partir do código exportado da tag, com o caminho de importação registrado no log.

No Windows 11 10.0.26300, Python 3.14.3 x64, a compilação de bytecode terminou com código zero. O unittest descobriu e passou os 52 testes, sem falhas, erros ou pulos. Os tempos de cada execução estão nos logs. O setup de dez testes de inicialização exige stdout ligado a um terminal interativo. Uma execução preliminar com stdout redirecionado pulou esses dez testes. O runner grava as mensagens de unittest em arquivo mantendo stdout como TTY.

## 2. Pirâmide de testes

Unidade verifica uma responsabilidade local com colaboradores controlados, como conversão de parâmetros e delegação para um dublê. Integração verifica colaboração de componentes reais relevante para o objetivo, ou depende de uma fronteira real do sistema operacional no caminho exercitado. Sistema verificaria o fluxo completo de um consumidor CLI e a saída observável no terminal real.

A leitura de cada método resultou em 40 testes unitários, 12 de integração e zero de sistema, sobre 52 métodos da versão fixa. A tabela piramide.csv liga cada rótulo ao arquivo, à linha e ao motivo. Os exemplos demonstrativos da pasta demos ficam fora da descoberta automatizada.

testExtractParams é unidade porque verifica a saída de uma função de conversão. test_native_windows_ansi é integração porque executa AnsiToWin32 e enable_vt_processing reais, com a fronteira Win32 simulada. testGetAttrs entra em integração pelo acesso Win32 real no construtor. Essa classificação usa a fronteira efetivamente atravessada. Uma classificação focada só no objetivo de get_attrs poderia atribuir outro nível, justificadamente.

## 3. Cobertura de comandos e saídas de decisão

A análise de Evelyn Barbosa foi conferida com coverage.py 7.18.0 e --branch, limitado a colorama e excluindo colorama/tests. C0 é a fração de linhas executáveis cobertas, aproximação operacional da cobertura de comandos. C1 é a fração de saídas possíveis cobertas, representadas como transições entre linhas nas origens com múltiplas saídas. Expressões booleanas na mesma linha podem ter avaliação parcial sem que cada condição apareça como um ramo próprio. C1 mede saídas, não cada condição atômica ou combinação de condições.

Na base, C0 foi 382/519 = 73,60% e C1 foi 75/144 = 52,08%. A coluna Cover no resumo de terminal mistura as duas contagens. As taxas deste relatório são extraídas separadamente do JSON. O cenário é Windows com TTY. Caminhos específicos de outros sistemas e da ausência de certos recursos Win32 integram o código existente, mas dependem de condições distintas para execução. __init__.py tem quatro comandos cobertos e nenhuma saída de decisão contabilizada.

## 4. Métricas de projeto

O livro e as fórmulas adotadas em aula ainda precisam de confirmação. Esta versão registra uma operacionalização reproduzível de referência. A equivalência com o livro da disciplina permanece pendente. Se ele usar outras variantes, os CSVs de métodos, atributos e dependências documentam a matéria-prima para recontagem.

LCOM é a variante por pares de Chidamber e Kemerer, max(P − Q, 0). P é o número de pares de métodos declarados sem interseção de atributos de instância, e Q é o número com interseção. O script inclui construtores e propriedades, usa acessos diretos a self e exclui nomes de métodos declarados. Métodos herdados e acessos indiretos não são expandidos. Uma classe que só agrupa constantes fica com LCOM sem aplicação. Classes com até um método medido não têm pares e um resultado zero descreve a ausência de pares disjuntos, sem evidência de alta coesão.

CBO foi operacionalizado como o número de classes distintas referenciadas diretamente por nome, base ou alias de tipo explícito. Inclui herança, tipos ctypes/wintypes e exceções nomeadas. Referências ao próprio tipo e a módulos por si só ficam fora. O script registra cada tipo contado. O critério é estático e direcional: acoplamentos implícitos de duck typing, dependentes que usam a classe e chamadas a funções Win32 não são convertidos em tipos. Variantes que excluem herança ou medem acoplamento em ambas as direções podem produzir outros valores.

A complexidade ciclomática parte da definição de McCabe para o grafo de fluxo, V(G) = E − N + 2 para uma rotina conectada com saída comum. O script usa a contagem sintática equivalente para decisões binárias modeladas: 1 mais if/elif, condições ternárias, laços, cada except, operadores and/or adicionais e laços e filtros de compreensões. O AST evita contar comentários ou palavras em strings. Exceções implícitas e todas as combinações de condições ficam fora. Se a definição em aula tratar um predicado composto como decisão única, a métrica difere nos métodos com curto-circuito. As funções de módulo têm CC e não entram nos pares LCOM ou no CBO de uma classe.

Exemplo manual: erase_line tem uma decisão de seleção de stderr e três decisões de modo (0, 1 e 2). CC = 1 + 4 = 5. Em StreamWrapper, 9 métodos produzem 36 pares, dos quais 19 não compartilham atributo e 17 compartilham. LCOM = 19 − 17 = 2. Em WinTerm, 74 pares disjuntos e 17 pares com interseção resultam em LCOM 57. Grande parte da classe combina interpretação de atributos de cor com operações do console. O valor também reflete o critério de acesso direto, que não propaga relações como erase_line chamar get_attrs.

## 5. Leitura qualitativa

A seleção intencional de 18 métodos cobre os cinco arquivos de teste da suíte fixa, todos os níveis encontrados, testes com e sem dublês, asserções de estado e de interação e caminhos dependentes de plataforma. Essa amostra serve para estudar exemplos e não sustenta estimativas estatísticas sobre a suíte.

F (Fast) indica caminho curto e local, sem rede ou espera intencional. I (Independent) considera dependência de ordem, estado global e isolamento. R (Repeatable) considera repetição sob condições de ambiente equivalentes e restrições de plataforma ou TTY. S (Self-validating) indica oráculo automático; foi marcado parcial quando o oráculo automático é fraco para o comportamento anunciado. T (Timely) exige evidência de que o teste foi escrito no momento adequado em relação ao código. O recorte inspecionado não basta para determinar a cronologia dos 18 testes, por isso T é indeterminado em cada linha.

A coluna Locais conta pontos estáticos alcançáveis pelo corpo e identifica helpers quando usados. A coluna Windows conta avaliações na trajetória de sucesso, incluindo expansões de laços e helpers e excluindo verificações de setup. Por exemplo, testWriteAutoresets chama quatro vezes um helper com uma asserção e testExtractParams executa sete vezes sua asserção no laço. O método testJustFixWindowsConsole avalia seis asserções por iteração em dois cenários Windows.

Na leitura de Meszaros, dummy preenche um argumento sem uso, stub responde com dados controlados, fake é uma implementação funcional simplificada e mock verifica interações esperadas. Objetos que registram chamadas para inspeção posterior também podem ser chamados de spies na taxonomia mais detalhada. Neste trabalho foram agrupados sob verificação de interação quando o enunciado pede as quatro categorias. O tipo unittest.mock.Mock pode assumir mais de um papel.

testDelegatesWrite tem um oráculo fraco: o segundo argumento passado a assertTrue funciona como mensagem de erro. Assim, o teste detecta ausência de chamada, mas aceita um argumento incorreto na chamada. test_osc_codes compara somente a quantidade agregada de mudanças de título, deixando o conteúdo de cada chamada sem verificação.

## 6. Testabilidade e proposta

Na análise de Yasmin Rodrigues, WinTerm.erase_line depende diretamente do módulo win32. O construtor já lê atributos do console e o método reúne obtenção do buffer, cálculo da região e escrita de caracteres e atributos. A proposta extrai o cálculo para um helper puro e mantém o método como coordenador de I/O. A responsabilidade única é aplicada ao cálculo, que pode ser verificado com inteiros e tuplas, sem inicializar um console. Os trechos antes e depois e o esboço do teste acompanham esta seção. A proposta fica documentada para avaliação e o código de produção permanece na versão de referência.

## 7. Novos testes e comparação

WinTerm.erase_line foi selecionado porque o comando de apagar linha é relevante para aplicações de terminal e a cobertura inicial era 0/16 comandos e 0/8 saídas de decisão. Os quatro novos testes incluem apagar a partir do cursor, apagar antes do cursor pelo stderr, apagar a linha inteira e ignorar um modo inválido. Um stub fornece buffer de 80 colunas, cursor em (12, 5) e atributo 7. Os mocks verificam destino, espaços, atributo, coordenada e comprimento. O cenário inválido verifica ausência das duas escritas.

A verificação final aprovou os quatro testes em execução isolada e os 56 testes na suíte completa, sem pulos. O método passou a 16/16 comandos e 8/8 saídas. No pacote, a melhoria foi de 16 comandos e 8 saídas: C0 subiu de 73,60% para 76,69% (+3,08 pontos percentuais calculados sem arredondamento intermediário) e C1 subiu de 52,08% para 57,64% (+5,56 pontos). O ganho ficou em winterm.py. Nenhum defeito foi evidenciado pelos quatro casos. O resultado demonstra a lógica e a interação esperada na fronteira simulada. A operação física no console exigiria validação adicional.

## Bônus. Teste de mutação

A ferramenta local scripts/mutacao_academica.py altera apenas erase_line em cópias temporárias, uma alteração por execução. Aplica os mesmos dez mutantes antes e depois, compila cada fonte e executa a suíte completa. Um mutante é detectado quando a execução registra falha de asserção. São registrados os testes que falharam. Erros de execução e pulos interrompem a comparação. O experimento dirigido cobre troca de fluxo, decisão de modo, quantidade de células, coordenada, caractere e atributo.

A suíte inicial detectou 0/10 e a ampliada 9/10 no escore bruto. O sobrevivente M10 é equivalente para os modos inteiros que o conversor envia: depois de rejeitar 0, 1 e 2 nos testes anteriores, verificar novamente que o modo não pertence a esse conjunto tem o mesmo efeito do else original. Excluindo esse controle equivalente, a taxa no domínio documentado foi 0/9 antes e 9/9 depois. A observação é limitada à seleção de mutações e aos modos inteiros.

Cobertura informa que um trecho foi percorrido. Mutação indica se o oráculo percebeu a alteração escolhida. M03 troca 80 − 12 por 80 e é detectado porque a asserção exige 68. Mesmo com C0 e C1 de 100% no método, M10 sobrevive. A matriz de mutantes e os vinte logs permitem verificar a comparação caso a caso.

## Conclusão

A avaliação da versão fixa identificou uma suíte concentrada em testes de unidade e de integração. A leitura qualitativa mostrou que o valor diagnóstico dos testes depende do que suas asserções verificam. No método WinTerm.erase_line, a cobertura inicial nula indicou uma lacuna concreta. Os quatro testes adicionados verificaram a seleção do fluxo, o cálculo das regiões e as chamadas esperadas à API simulada, além da ausência de escrita para um modo inválido.

Com a ampliação, a suíte passou de 52 para 56 testes aprovados. O método atingiu 16 de 16 linhas executáveis e 8 de 8 saídas de decisão contabilizadas. No pacote, C0 passou de 73,60% para 76,69% e C1 de 52,08% para 57,64%. No experimento de mutação, a suíte ampliada detectou nove das dez alterações dirigidas, enquanto a suíte inicial não detectou nenhuma. O mutante sobrevivente preserva o comportamento para os modos inteiros usados pelo conversor, o que explica a diferença entre a cobertura integral do método e o escore bruto de mutação.

Os resultados se aplicam à revisão fixa, ao ambiente e aos cenários estudados. Os testes com dublês sustentam conclusões sobre a lógica e o contrato com a API, enquanto a verificação do efeito físico em diferentes consoles exigiria outro desenho experimental. A refatoração proposta evidencia como a extração de um cálculo determinístico facilitaria o teste isolado. Permanecem pendentes a confirmação da reserva do projeto na turma e a validação, com o material da disciplina, das definições aplicadas a LCOM, CBO e complexidade ciclomática.

## Referências

CHIDAMBER, Shyam R.; KEMERER, Chris F. A metrics suite for object oriented design. **IEEE Transactions on Software Engineering**, [S. l.], v. 20, n. 6, p. 476–493, jun. 1994. DOI: 10.1109/32.295895. Disponível em: https://doi.org/10.1109/32.295895. Acesso em: 9 dez. 2026.

COVERAGE.PY. **Branch coverage measurement**. In: COVERAGE.PY. **Coverage.py 7.18.0 documentation**. [S. l.], [2026]. Disponível em: https://coverage.readthedocs.io/en/latest/branch.html. Acesso em: 9 dez. 2026.

HARTLEY, Jonathan et al. **Colorama**. [S. l.]: GitHub, 2026. Repositório de código-fonte, revisão 841634ed2a0da5d5ac2d867db533da8131266cb2. Disponível em: https://github.com/tartley/colorama/tree/841634ed2a0da5d5ac2d867db533da8131266cb2. Acesso em: 8 dez. 2026.

MCCABE, Thomas J. A complexity measure. **IEEE Transactions on Software Engineering**, [S. l.], v. SE-2, n. 4, p. 308–320, dez. 1976. DOI: 10.1109/TSE.1976.233837. Disponível em: https://doi.org/10.1109/TSE.1976.233837. Acesso em: 9 dez. 2026.

MESZAROS, Gerard. **xUnit test patterns**: refactoring test code. Upper Saddle River: Addison-Wesley, 2007. Disponível em: https://ptgmedia.pearsoncmg.com/images/9780131495050/samplechapter/0131495054_CH23.pdf. Acesso em: 9 dez. 2026. Excerto do capítulo 23.

PALLETS. **Changes**. In: PALLETS. **Click**. [S. l.]: GitHub, [2026]. Disponível em: https://github.com/pallets/click/blob/main/CHANGES.md. Acesso em: 9 dez. 2026.
