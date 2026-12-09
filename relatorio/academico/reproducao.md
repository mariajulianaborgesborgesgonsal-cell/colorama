# Reprodução dos resultados

Abra o PowerShell em um terminal interativo na raiz do repositório. O runner
grava seu próprio log e deixa stdout ligado ao terminal. Use a mesma versão
do Python e a mesma plataforma para comparar os números publicados.
Os caminhos sandbox/academico contêm cópias locais descartáveis, ambientes
virtuais e pacotes gerados. Os arquivos entregues ficam em relatorio/academico.

## Base, ambiente e instalação

```powershell
$rootAcademico = (Get-Location).Path
$pastaRelatorio = "$rootAcademico/relatorio/academico"
$baseAcademica = "$rootAcademico/sandbox/academico/base"
$runnerAcademico = "$rootAcademico/scripts/suite_academica.py"
New-Item -ItemType Directory -Force $baseAcademica, "$pastaRelatorio/evidencias", "$pastaRelatorio/tabelas" | Out-Null
git log -1 --format='%H %s' 841634ed2a0da5d5ac2d867db533da8131266cb2
git archive --format=zip --output=sandbox/academico/base.zip 841634ed2a0da5d5ac2d867db533da8131266cb2
Expand-Archive -LiteralPath sandbox/academico/base.zip -DestinationPath $baseAcademica -Force
py -3.14 -VV
py -3.14 -m venv sandbox/academico/venv
$pythonAcademico = "$rootAcademico/sandbox/academico/venv/Scripts/python.exe"
& $pythonAcademico -m pip install -r "$pastaRelatorio/evidencias/ferramentas.txt"
& $pythonAcademico -m build --no-isolation --outdir sandbox/academico/pacotes $baseAcademica
py -3.14 -m venv sandbox/academico/instalacao
$pythonInstalacao = "$rootAcademico/sandbox/academico/instalacao/Scripts/python.exe"
$wheelAcademico = (Get-ChildItem sandbox/academico/pacotes/colorama-0.4.7.dev1-*.whl).FullName
& $pythonInstalacao -m pip install --no-index $wheelAcademico
& $pythonInstalacao -I -c "import colorama; print(colorama.__version__); print(colorama.__file__)"
& $pythonInstalacao -I $runnerAcademico "$pastaRelatorio/evidencias/suite-wheel.txt" --instalado
Get-FileHash $wheelAcademico
```

O ambiente de ferramentas contém Colorama 0.4.6 como dependência de build.
O ambiente de instalação contém a versão empacotada da atividade. O runner
registra o caminho de importação. Em modo padrão, prioriza a árvore local.
Em modo instalado com -I, o Python resolve o pacote no ambiente virtual.
A medição registrada usa Python 3.14.3 e coverage.py 7.18.0.

## Suíte, classificação, cobertura e métricas

```powershell
Push-Location $baseAcademica
try {
  py -3.14 -m compileall -q colorama
  & $pythonAcademico $runnerAcademico "$pastaRelatorio/evidencias/suite-base.txt"
  if ($LASTEXITCODE) { throw 'Suíte base incompleta' }
} finally { Pop-Location }
& $pythonAcademico scripts/piramide_academica.py $baseAcademica "$pastaRelatorio/tabelas/piramide.csv"
Push-Location $baseAcademica
try {
  & $pythonAcademico -m coverage run --branch --source=colorama --omit='*/tests/*' $runnerAcademico "$pastaRelatorio/evidencias/suite-cobertura-base.txt"
  if ($LASTEXITCODE) { throw 'Cobertura base incompleta' }
  & $pythonAcademico -m coverage json --pretty-print -o "$pastaRelatorio/evidencias/cobertura-base.json"
  & $pythonAcademico -m coverage report -m
} finally { Pop-Location }
& $pythonAcademico scripts/metricas_academicas.py $baseAcademica "$pastaRelatorio/tabelas"
git diff 841634ed2a0da5d5ac2d867db533da8131266cb2 -- colorama
& $pythonAcademico -m unittest -v colorama.tests.winterm_test.WinTermEraseLineTest
& $pythonAcademico -m coverage run --branch --source=colorama --omit='*/tests/*' $runnerAcademico "$pastaRelatorio/evidencias/suite-pos.txt"
if ($LASTEXITCODE) { throw 'Cobertura pós-contribuição incompleta' }
& $pythonAcademico -m coverage json --pretty-print -o "$pastaRelatorio/evidencias/cobertura-pos.json"
& $pythonAcademico -m coverage report -m
& $pythonAcademico scripts/cobertura_academica.py $pastaRelatorio
& $pythonAcademico scripts/mutacao_academica.py $baseAcademica . sandbox/academico "$pastaRelatorio/evidencias/mutacao" "$pastaRelatorio/tabelas/mutacao.csv"
& $pythonAcademico scripts/prepara_logs_academicos.py "$pastaRelatorio/evidencias"
& $pythonAcademico scripts/entregaveis_academicos.py
& $pythonAcademico scripts/verifica_entregaveis_academicos.py
```

Em Etapa 2, confira a leitura manual por classe no script e a planilha.
Em Etapa 4, confira os conjuntos LCOM por método, os tipos CBO e as linhas de
decisão nas tabelas. Em Etapa 5, localize cada método pelo nome em
tabelas/piramide.csv, conte os pontos com assert e expanda chamadas a helpers
e laços. A coluna de execuções acompanha o caminho observado na configuração
Windows. Em Etapa 6, compare os trechos com o código fixado. Os testes novos
estão em colorama/tests/winterm_test.py. O bônus usa uma matriz idêntica de
mutantes sintáticos nas duas fases, executada somente em cópias locais.

O arquivo ferramentas.txt contém o resultado de pip freeze. Os PDFs usam
os resultados e as análises registradas nesta pasta. A apresentação de
10 slides está em apresentacao-colorama.pdf na raiz. Seus gráficos são
os mesmos arquivos PNG usados no relatório. O enunciado fica na cópia
local e seu hash está registrado em evidencias/versao-e-escopo.txt.

O par scripts/lista_testes.py e relatorio/testes.csv mantém o inventário
preliminar dos 52 testes da versão fixa. A classificação e a amostra
qualitativa usadas na entrega estão nas tabelas desta pasta.

## Regeneração apenas do relatório

O comando abaixo usa os gráficos e os dados existentes e atualiza apenas o
PDF do relatório. O sumário é calculado automaticamente a partir da
paginação final.

```powershell
& $pythonAcademico scripts/entregaveis_academicos.py --somente-relatorio
```
