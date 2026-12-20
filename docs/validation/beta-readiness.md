# Qualificação local para a beta do Orla Desktop

19/12/2026 · Fedora 45 · Plasma 6.8.4 · Qt e PySide 6.11.2 · Wayland

Este registro descreve uma candidata local baseada na 0.2.11. Na data deste ensaio,
a última prerelease pública era a alfa 0.2.11. Uma versão de metadados
igual não implica que o pacote oficial tenha os mesmos arquivos do checkout.

## Evidências locais

- Com uma pasta de usuário temporária, a janela Qt consultou o canal beta,
  baixou a release oficial por HTTPS e conferiu o SHA-256 publicado. O teclado
  acionou a atualização de 0.2.10 para 0.2.11 e a volta para 0.2.10. Foram
  comparados 99, 113 e 99 arquivos nas três etapas. A desinstalação preservou
  o arquivo de configuração sintético. A janela usou o backend offscreen.
- No KWin isolado, uma janela de teste foi fixada, iniciada, ativada, minimizada
  e restaurada pela dock em `plasmawindowed`. A sonda registrou sucesso antes
  de o executor encerrar a janela de teste por prazo. A sonda não demonstra
  encerramento espontâneo do host.
- Na composição em duas telas virtuais, o painel KDE inicial tem bandeja e
  relógio. A dock fica separada na segunda tela. O teste confere os IDs da
  bandeja e do relógio, a ordem dos widgets, a identidade da dock e o inventário
  completo após restaurar. O ciclo seguinte reaplica, adiciona a Central de
  Controle à barra, desativa e restaura outra vez. A busca fica no Menu Orla
  quando os dois módulos são criados. Applets reaproveitados conservam a
  preferência de busca. O instalador não migra automaticamente barras antigas.
- A versão do executável, a da sessão ativa e a registrada no plano devem
  coincidir para a composição. 6.8.3 só admite inventário. Se o recibo vier
  de outra versão ou os arquivos tiverem mudado, preserve os bancos de
  recuperação. A comparação continua estrita, mesmo entre versões admitidas.
  O comando `python3 scripts/orla.py layout status --offline` mostra a
  versão do recibo e os arquivos divergentes, sem acionar o Plasma.

## Como reproduzir o ciclo de painéis

No checkout, execute `bash tests/native/run_layout_cycle.sh`. É uma prova
nativa opcional fora da CI portátil. Requer Bubblewrap com namespaces,
KWin, KScreen, Plasma, D-Bus, KActivities e um nó de renderização acessível
em `/dev/dri/renderD128`. Sem esse nó, o comando devolve 77. O ensaio de
captura sem renderização expôs uma falha do compositor virtual. A execução
com renderização foi feita separadamente.

O processo usa UID 1001 no namespace, HOME e XDG vazios, sem rede, painel
pessoal, barramento do host ou acesso de controle aos monitores físicos.
O compositor usa duas saídas de 1440×900 a 100% e 150%. A segunda tem
960×600 pixels lógicos. Um supervisor local simula somente o contrato de
`systemctl --user` e gerencia processos reais do Plasma. A API de scripts,
o D-Bus da sessão privada, o armazenamento e as verificações de recuperação
são reais. As amostras de oito segundos de CPU e PSS medem o processo inteiro
do Plasma em repouso. Não são um orçamento de desempenho da dock.

## Menu Global, ilha e notificações (R3)

Em duas sessões Wayland isoladas, com Breeze claro e Breeze escuro, o KCalc
exportou os menus Arquivo, Editar, Constantes, Configurações e Ajuda para o
Menu Global do Plasma. Sem exportação, mantenha os menus locais do programa.
Isso não garante compatibilidade com outros aplicativos ou toolkits.

A leitura da bandeja no Plasma 6.8.4 retornou `[""]` nas listas de itens
ocultos e visíveis sem entradas. O helper normaliza apenas esse caso. A prova
usou o applet de notificações do Orla na bandeja da primeira saída. Depois de
reiniciar o Plasma isolado, um envio por `notify-send` produziu um único
banner visível, com texto escuro no tema claro e claro no escuro. O servidor
D-Bus pertencia ao processo do Plasma nas três verificações de cada sessão.
As quatro listas da bandeja voltaram aos valores anteriores à troca. Após
novo reinício e envio de outro evento, só o banner do KDE apareceu.

A troca a quente pode manter o apresentador antigo. O comando
`python3 scripts/macos_notifications.py status` informa a seleção gravada.
Se necessário, entre novamente na sessão depois de aplicar ou restaurar.
O apresentador nativo do KDE continua sendo a alternativa. A prova não cobriu
respostas inline, Não perturbe, ações ou histórico em uso prolongado.

Em paralelo ao banner, um Pomodoro de teste exibiu a contagem e depois
“Foco concluído” na ilha da segunda saída, a 150%, junto à dock. A superfície
Wayland recebe a tela do painel explicitamente. Sem suporte a layer-shell,
fora do Wayland, a alternativa existente é um aviso sem interação.
A prova R3 usou sessões separadas do ciclo básico acima. Foram usados
KDE Daemon, o módulo appmenu, KCalc, Spectacle e libnotify, sem dados pessoais.

## Pendências registradas na etapa de qualificação

- Repetir o ciclo no login de uma conta nova com o serviço systemd de usuário
  real. Verificar login posterior, atualização e remoção dos componentes.
- Conferir foco, popups, autohide e reconexão em dois monitores físicos,
  outros aplicativos que exportam Menu Global, leitura com tecnologia assistiva,
  notificações e hardware das integrações anunciadas.
- Revisar os artefatos, executar CI da revisão escolhida e obter a decisão de
  versão e publicação. O [roadmap](../../ROADMAP.md) separa o piloto de sete
  dias e os demais critérios de estabilidade da versão 1.0.
