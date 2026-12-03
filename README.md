# Digital Twin | Transformador trifásico
## 1. Arquitetura e escopo
Versão 1.0.0 candidata à validação. A planilha histórica alimenta o worker Python, que calcula densidades de corrente, executa ElmerSolver, renderiza o VTU com pvpython e publica um snapshot sincronizado. Flask funciona independentemente do worker. O modelo permanece 2D estacionário, com excitação somente em BT; não há aquisição IoT ao vivo.
## 2. Estrutura do projeto
```
dt-transformador-v1/
  twin/            # caminhos, medições e pipeline
  model/           # SIF, malha, materiais, FreeCAD
  data/            # planilha histórica
  visualization/   # estado PVSM e renderizador
  web/             # Flask, HTML, CSS, JavaScript
  runtime/         # gerado automaticamente
    runs/          # execução / caso / resultados e logs
    published/     # imagens imutáveis por UUID
    latest.json    # último snapshot concluído
    status.json    # estado do worker
  tests/           # testes automatizados
  archive/         # scripts antigos, não executar
  docs/            # documentação e figuras
  requirements.txt
  README.md
```
## 3. Instalação
Instale Python 3.10+, Elmer FEM com MagnetoDynamics e MUMPS, e ParaView compatível com o estado 6.2.0 (trace original 6.2.0-RC1). Use o pvpython da instalação do ParaView. Execute na raiz do projeto.
Windows (PowerShell):
```
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```
Linux:
```
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```
Adicione ElmerSolver e pvpython ao PATH ou informe seus caminhos absolutos pelos argumentos --elmer e --pvpython, entre aspas se houver espaços. Também são aceitas as variáveis ELMER_SOLVER e PV_PYTHON. Em Linux sem monitor, a renderização pode exigir EGL/OSMesa ou display virtual.
## 4. Execução
Terminal 1, ambiente ativado:
```
python -m web.app
```
Abra http://127.0.0.1:5000. Terminal 2, ambiente ativado:
```
python -m twin.pipeline --first 10 --last 10
```
Após validar o primeiro caso, execute um lote:
```
python -m twin.pipeline --first 10 --last 15
python -m twin.pipeline --first 10 --last 4473
```
O último comando processa 4464 casos. --timeout 600 limita cada processo externo em segundos; --interval 1 adiciona espera entre casos. Por padrão somente a linha 10 é executada. Para servir localmente com WSGI:
```
waitress-serve --listen=127.0.0.1:5000 web.app:app
```
Modo demonstração, com PNGs previamente associados às linhas corretas:
```
python -m twin.pipeline --first 10 --last 15 --replay /caminho/pngs
```
A pasta deve conter simu_10.png até simu_15.png. O ZIP original não contém uma série validada de PNGs nem VTUs. Exemplos antigos não são publicados automaticamente.
## 5. Modelo físico e dados
A planilha original foi preservada como data/measurements.xlsx. Aba Dados_10min_UT03247, linhas 10 a 4473, tensões F/P/Z e correntes G/Q/AA. Data e hora originais são separadas do horário UTC de publicação. A primeira linha registra 88,799 A, 206,559 A e 126,513 A. Mantida a formulação J_A = sqrt(2)*I_A/(180e-6); J_B e J_C = -sqrt(2)*I/(2*180e-6), em A/m². Trata-se de uma fotografia em t=0 com fases idealizadas de 120 graus, sem fatores de potência medidos. A área efetiva de 180 mm² equivale a 6660/37 do teste antigo, mas exige confirmação física. As tensões são exibidas, não impostas ao modelo. O SIF conserva a curva M800_65A, potencial zero na fronteira externa e forças BT. As regiões AT existem, mas suas forças estão comentadas. Não foram alterados materiais, convergência ou circuitos.
## 6. Auditoria dos scripts
script-automacao_v2.py: fluxo completo, base da nova pipeline. script-automacao.py: renderiza VTUs existentes. script-automacao_apresentation.py: replay de imagens. calculo_correntes.py: estima AT por relação de espiras e fator 1,027, mas usa nomes J_A_BT etc. incompatíveis com o SIF ativo. teste.py e teste-xlsx.py: testes da formulação e leitura; este último usa timeout específico do Windows. script2.py: teste de state e câmera. paraview/script1.py: trace da GUI. gera_gif.py: ferramenta offline com caminho fixo. app.py e app.js: API e dashboard substituídos. Ambiente virtual original descartado. Scripts legados preservados apenas para consulta.
## 7. Estabilidade e manutenção
Cada caso possui diretório isolado, evitando VTU antigo. O worker verifica retorno dos processos, existência do VTU e integridade do PNG. A imagem recebe UUID antes da publicação atômica do JSON. O navegador carrega a imagem antes de trocar medições. Falhas preservam o último snapshot. A API informa estado do worker e o dashboard consulta a cada segundo sem sobrepor ciclos. O lock impede dois workers simultâneos. Após encerramento abrupto, confirme que nenhum worker está ativo antes de remover runtime/worker.lock. Logs: runtime/runs/<execução>/<linha>/elmer.log e paraview.log. Resultados acumulam espaço; arquive execuções antigas com worker parado e preserve o PNG referenciado em latest.json. Estado ready não certifica convergência física; examine os logs e campos do VTU.
## 8. Testes e limitações
Execute python -m unittest discover -s tests -v. Neste ambiente os módulos foram compilados e as 4464 linhas da planilha validadas. ElmerSolver e pvpython não estão instalados. Flask também não estava disponível e a instalação pela rede falhou. A integração real e testes Flask não foram executados. O PVSM mantém caminho original internamente, substituído no carregamento pelo renderizador; confirme compatibilidade. Antes do lote, valide linha 10, convergência, VTU, PNG e correspondência no dashboard. Não há autenticação: mantenha acesso local. Próximas etapas: circuito AT, validação eletromagnética, fonte IoT e retenção automática.
