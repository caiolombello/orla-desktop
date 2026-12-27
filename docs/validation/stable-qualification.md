# Orla Dock em preparação para a versão estável

Em 20/12/2026, o código de `d40fa1d` identifica a próxima compilação como
**0.4.0 beta**. A [beta pública 0.3.0](release-0.3.0.md) continua sendo a
referência para instalação. A versão 1.0 do [formato de temas e presets](../theme-format.md)
é independente da versão do aplicativo.

## Recuperação de uma instalação

Em uma VM Fedora 45 sem rede, um usuário novo passou por duas sessões PAM
com logind e systemd de usuário. O teste usou o KPackage real, pacotes
locais e uma resposta simulada de disponibilidade de versão. Em cada
etapa, comparou os caminhos e os bytes dos 133 arquivos com o pacote
esperado e o arquivo de configuração com uma referência sintética.

1. Instalar 0.3.0 e interromper o processo da atualização para 0.4.0 após
   a instalação pelo KPackage, antes de confirmar o estado.
2. Verificar que o estado continua em `installing`, que outra atualização
   é recusada e que `orla update rollback` recupera a 0.3.0 sem rede.
3. Atualizar normalmente, encerrar a sessão e iniciar outra. Conferir
   0.4.0 e o estado `applied`, reverter, remover, instalar 0.4.0 do zero
   e remover novamente.

As três etapas passaram. A interrupção encerrou um processo, sem simular
queda de energia. Falta repetir o ciclo completo com login gráfico e perfis reais.
O SHA-256 do applet testado foi
`1986c3a0221149043cc2223f20fa209404dcd4d51794304a9faf3036f4b6da6e`.
Duas compilações do mesmo código produziram os mesmos hashes para ZIP e
applet. No ZIP extraído, 63 testes passaram e a remoção preservou a
configuração sintética.

## Telas, painéis e entrada

No Plasma 6.8.4, um painel ainda associado a uma saída desativada podia
derrubar o shell ao consultar a altura, inclusive com apenas um relógio
padrão. Agora a operação recusa o inventário antes dessa leitura. Para
repetir, execute `bash tests/native/run_layout_cycle.sh` em um ambiente
com os pré-requisitos do teste nativo.

No KWin Wayland isolado, desativar e reativar a segunda saída virtual a
150% preservou o processo, a escala, os painéis e a ordem dos widgets.
Os dois ciclos de composição e restauração passaram. O ambiente usou um
substituto de `systemctl`. As amostras curtas do ciclo cobrem o shell
inteiro. A [comparação em repouso](#consumo-em-repouso) usa sessões separadas.

Os testes da aparência cobrem Tab, Shift+Tab, Enter e Escape. O catálogo
expõe os cinco nomes à tecnologia assistiva. As capturas mostram o foco
em **Importar arquivo** em largura reduzida, nos esquemas
[claro](captures/candidate-theme-light.png) e
[escuro](captures/candidate-theme-dark.png). O Orca em Xvfb gerou os nomes
dos botões de personalização, aplicativos, relógio, foco e mídia. A tecla
Menu abriu as ações e Escape devolveu o foco ao aplicativo. Esse ensaio
não avaliou a voz nem a leitura de cada ação do menu em Wayland.

## Verificações adicionais de 20/12/2026

**Notificações.** No checkout, execute
`bash tests/native/run_layout_cycle.sh --notifications` com os requisitos do
ensaio de painéis, PyGObject, Gio e `busctl`. O teste usa uma sessão D-Bus
privada, KWin Wayland, duas saídas virtuais e Plasma 6.8.4. A segunda saída
usa escala de 150%. O observador do KWin conta janelas de notificação e
verifica se alguma assume o foco.

- Após a troca para o Orla e o reinício do shell isolado, o servidor inibido
  suprimiu um aviso. Após a liberação, o teste permite um resumo temporário.
- Doze substituições mantiveram o identificador e um único banner. Outro
  aviso simultâneo levou a contagem a dois. O fechamento individual e a
  expiração voltaram a zerá-la. Nenhum banner observado assumiu o foco.
- A restauração preservou uma mudança posterior na visibilidade de outros
  itens. Após novo reinício, a bandeja voltou ao KDE e exibiu um único aviso.

Ainda faltam resposta inline, miniaturas, ações com mouse, conferência
do histórico, uso prolongado e troca entre monitores físicos. O ensaio
não mede a transição entre apresentadores antes de reiniciar o shell.

**Launcher sem dock e sem barra.** O binário compilado de `cdf2a62` registrou
o atalho gerenciado na sessão descartável. A invocação
da ação pelo KGlobalAccel abriu a janela do launcher com a busca em foco,
conferida por AT-SPI. A segunda invocação ocultou a janela. Uma cópia
instrumentada do mesmo código mostrou o cálculo `745+123` passando de
carregamento a `868` e a nova consulta `457+123` retornando `580`. A consulta
`bateria` encontrou o comando de periféricos e Escape ocultou a janela.
A entrada usou AT-SPI e eventos QtTest. Faltam o atalho em teclado físico,
a disputa de foco com outro aplicativo e a execução do comando com serviço real.

**Bateria.** Em duas ativações e duas atualizações de `SystemBattery.qml`,
percentual, estado de carga e fonte de energia coincidiram com as consultas
diretas ao UPower real. A desativação limpou a leitura. O componente rodou
fora da tela, em perfil descartável. Faltam transições de energia e a
apresentação na dock em uso.

## Piloto e candidata em 27/12/2026

**Beta 0.3.0.** Houve confirmação de uso diário de 20 a 26 de dezembro, sem
falhas percebidas. O relato incluiu duas telas, teclado, troca de perfil,
Spotify, Steam, calendário e projetos. O contador de reinicializações
automáticas do shell estava zerado nas amostras. Das 320 coletas nesses
sete dias, 319 têm CPU e memória. Houve uma lacuna de quase sete horas
no primeiro dia. As 20 coletas de 27/12 ficaram fora do piloto. A coleta
foi encerrada nesse dia. O aceite se baseia no relato de uso. As amostras
não permitem excluir falhas entre leituras.

**Candidata 0.4.0.** Uma compilação de `d7afb34` reproduziu o applet usado
na VM e o ZIP de desenvolvimento validado no PR 188. A instalação local
conferiu todos os 133 arquivos antes e depois da atualização, guardou
a versão anterior e verificou a cópia para reversão. O Plasma 6.8.4 voltou
a registrar a dock após reiniciar o shell. A configuração do applet foi
preservada. Na sessão real foram confirmados os ícones, os perfis e
o cancelamento da prévia com Esc. Esse é um teste curto da candidata.

Em uma sessão isolada, repetimos os dois ciclos de painéis com restauração
e a desconexão e reconexão da saída virtual. O teste de notificações voltou
a passar por inibição, substituição, empilhamento, fechamento, expiração e
retorno ao apresentador do KDE. Os limites dos ensaios de 20/12 permanecem.

Em um ensaio adicional sem rede, três sessões com KWin Wayland, Plasma
6.8.4 e D-Bus novos compartilharam apenas o ambiente descartável. A primeira
instalou a 0.3.0 e gravou perfis sintéticos com o perfil de trabalho ativo,
873 segundos de Pomodoro em pausa e sete ciclos concluídos. A segunda
atualizou para a 0.4.0. A terceira reverteu para a 0.3.0. Em cada etapa
conferimos o pacote instalado byte a byte e lemos pelo Plasma a configuração
da mesma instância da dock na segunda saída virtual. Os perfis, o tempo
restante e a contagem foram preservados. O ensaio usou pacotes locais e
uma resposta simulada de disponibilidade da atualização. Não passou pelo
gerenciador de login nem exercitou um cronômetro em andamento.

A partir de um checkout limpo de `708cd56`, duas compilações produziram o mesmo
ZIP com o guia de contribuição e os mesmos bytes do applet instalado.
Passaram 64 testes no ZIP extraído. O ensaio de autoria com um tema
sintético também funcionou sem rede em uma cópia isolada do kit.

### Aparência em Wayland

Execute `bash tests/native/run_layout_cycle.sh --appearance` no checkout.
O teste executa os seis casos de aparência em cada combinação de Fusion
e estilo KDE com escala de 100% e 150% em uma saída virtual. Ele confere
a escala efetiva da janela Qt depois de sua exposição. Passaram as 24
execuções, incluindo navegação e foco, importação, prévia, aplicação,
reabertura, reversão e compatibilidade com o perfil da beta.
As janelas usam o compositor real com perfis sintéticos. Esse ensaio
não cobre leitura por tecnologia assistiva nem monitor físico.

### Consumo em repouso

Execute `bash tests/native/run_layout_cycle.sh --idle` em Linux com
KWin, Plasma 6.8.4, KScreen, Python 3, bubblewrap e acesso ao nó de
renderização do teste. O ensaio usa
duas saídas virtuais, uma delas a 150%, e renderização Qt Quick por
software. Em cada par, A conserva o painel padrão e B acrescenta
um segundo painel com uma única dock. A sequência AB, BA, AB usa
processos novos do shell e confere o inventário a cada leitura.
Após a estabilização, cada medição cobre 20 segundos de atividade do
plasmashell e uma leitura de memória proporcional (PSS) ao final.

Os nove pares em três rodadas deram uma diferença mediana de **0,25
ponto percentual de um núcleo e 55,2 MiB de PSS**. Isso inclui o segundo
painel. Os pares variaram entre 0,15 e 0,40 ponto e entre 53,3 e 60,0 MiB.
Não se pode atribuir todo o custo ao applet nem extrapolá-lo para outra GPU.

O ensaio avisa quando a mediana dos três pares ultrapassa 0,30 ponto
de CPU ou 65 MiB. São referências locais para investigar regressões,
baseadas na primeira rodada com margem de 0,05 ponto e 5 MiB sobre o
maior par. A primeira rodada mediu 0,20 ponto e 55,2 MiB. A segunda
mediu 0,35 ponto e 55,2 MiB, acionando o aviso de CPU na mesma revisão.
Na terceira, sem outras suítes de teste em paralelo, a diferença foi de
0,25 ponto e 55,0 MiB. A causa da variação continua em aberto. O aviso
é um sinal para repetir e investigar a medição antes de fixar um orçamento.

## Evidências ainda necessárias

Os [critérios da 1.0](../../ROADMAP.md#10--critérios-de-conclusão)
permanecem separados por versão. A participação externa requer um
[tema criado pelo guia](../../themes/community/README.md), uma contribuição
real, reprodução independente, revisão e crédito. A validação local com
dados sintéticos não encerra essa etapa.

Para a candidata, ainda faltam o ciclo completo de login gráfico após a
atualização, a persistência de atalhos, áreas de trabalho e Pomodoro ativo, a
troca física de telas, a leitura assistida em Wayland e as integrações
com dados reais e serviços indisponíveis. Permanecem em aberto o uso
prolongado de notificações, os testes com módulos opcionais desligados e
o atalho e o foco do launcher com teclado físico.
A barra, o launcher e a composição continuam experimentais. A distribuição
pública permanece na beta da dock e das ferramentas do ZIP.
