# Etapa 3 – Análise de Cobertura dos Testes

**Responsável: Evelyn Barbosa**

A análise de cobertura de testes do Colorama tem como objetivo identificar quais partes do código são executadas durante os testes automatizados e quais precisam de maior atenção.

A cobertura C0 representa a quantidade de comandos executados durante os testes, enquanto a cobertura C1 representa os diferentes caminhos e decisões percorridos no código.

## Resultados obtidos

| Métrica | Resultado |
|---|---:|
| Cobertura C0 | 73,60% |
| Cobertura C1 | 52,08% |
| Comandos cobertos | 382 de 519 |
| Desvios cobertos | 75 de 144 |

Os resultados demonstram que 137 comandos e 69 desvios não foram cobertos pelos testes iniciais. Embora a cobertura de comandos seja superior a 70%, a cobertura de desvios indica que diversos caminhos de execução ainda precisam ser testados.

A diferença entre C0 e C1 evidencia que executar uma instrução não significa necessariamente testar todas as condições e possibilidades do código.

Como proposta de melhoria, recomenda-se a implementação de novos testes automatizados, principalmente para condições alternativas, tratamentos de erros e métodos com baixa cobertura.

Conclui-se que a ampliação da cobertura pode contribuir para a identificação de possíveis defeitos, aumentando a confiabilidade e a qualidade do software.