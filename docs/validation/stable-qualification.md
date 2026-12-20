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
queda de energia. Ainda falta repetir com login gráfico e perfis reais.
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
substituto de `systemctl`. As amostras curtas de CPU e memória medem o
shell inteiro e ainda não definem o orçamento da dock.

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

## Evidências ainda necessárias

Os [critérios da 1.0](../../ROADMAP.md#10--critérios-de-conclusão) continuam
abertos. Para cada dia de uso, registrar a versão, se houve uso efetivo,
cliques sem resposta, popups que falharam, avisos duplicados, quedas e
alterações de configuração. Registrar o passo de reprodução sem conteúdo
pessoal. Separar medições por versão e comparar o consumo em repouso em
condições equivalentes. Uma amostra de um processo ativo não comprova uso.

Ainda são necessários sete dias de uso diário sem bloqueio ou perda de
configuração, testes físicos de duas telas e acessibilidade, sessões
gráficas com e sem os componentes opcionais, foco e atalho do launcher,
notificações prolongadas e integrações reais de mídia, bateria, Steam,
calendário e projetos. A criação de um tema pelo guia e o ciclo de
contribuição dependem de participação externa. O escopo distribuído
continua limitado à dock e às ferramentas do ZIP.
