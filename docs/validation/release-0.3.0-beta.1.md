# Orla Dock 0.3.0-beta.1

Esta primeira beta pública é para quem quer testar a dock no KDE Plasma 6.7 ou
posterior. A versão está no canal beta. A barra, o launcher e a composição
do Workspace continuam experimentais e separados do instalador da dock.

## O que experimentar

- Adicione a dock a um painel, fixe um aplicativo e teste ativar, minimizar e
  restaurar a janela. Aplicativos compatíveis podem mostrar contadores de
  mensagens não lidas no ícone.
- Em **Widgets**, experimente a pilha de Downloads e a ilha no topo. A ilha
  acompanha a tela da dock e pode mostrar a conclusão de um Pomodoro.
- O applet opcional Notificações Orla usa o serviço do Plasma. A correção de
  contraste no tema claro também funciona com o ícone oculto na bandeja.
  A troca de apresentador pode exigir novo login no Plasma.

## Instalar ou atualizar

Baixe `orla-dock-0.3.0-beta.1.zip` e `SHA256SUMS` da
[release oficial](https://github.com/caiolombello/orla-desktop/releases/tag/v0.3.0-beta.1).
Confira o hash do ZIP antes de extrair. Os arquivos usam HTTPS e hashes da
mesma publicação, sem assinatura independente.

```sh
grep '  orla-dock-0.3.0-beta.1.zip$' SHA256SUMS | sha256sum -c -
unzip orla-dock-0.3.0-beta.1.zip
cd orla-dock-0.3.0-beta.1
python3 scripts/orla.py doctor
```

Para a primeira instalação, use
`python3 scripts/orla.py install orla-dock-0.3.0-beta.1.plasmoid`.
Adicione **Orla Dock** pelo seletor de widgets do Plasma.

Se a dock já está instalada para o usuário, execute **em vez da instalação
manual** `python3 scripts/orla.py update apply --channel beta`. Esse comando
busca a beta mais recente do canal e guarda a versão anterior. Confira com
`python3 scripts/orla.py update status`. Para voltar ao pacote guardado, use
`python3 scripts/orla.py update rollback`. A restauração do pacote não
restaura um layout de painéis. Guarde o diretório extraído e entre novamente
na sessão se o Plasma continuar exibindo a versão anterior.

O arquivo `.plasmoid` avulso contém apenas a dock. O ZIP inclui o applet,
as ferramentas em Python, os temas e as notificações opcionais. A janela de
atualização, o Menu Orla e as fontes do launcher estão no código-fonte da tag.
O launcher exige compilação separada. Nenhum desses componentes é necessário
para experimentar a dock.

## Evidência e limites

- Em XDG temporário, o KPackage instalou a 0.2.11, atualizou para a
  0.3.0-beta.1 e restaurou a 0.2.11. A comparação verificou os 113, 133 e
  113 arquivos e a configuração sintética. O ensaio pré-publicação forneceu
  os arquivos localmente ao atualizador.
- A [qualificação anterior à troca de versão](beta-readiness.md) documenta
  os ensaios com Plasma 6.8.4 em duas saídas virtuais a 100% e 150%, nos
  temas claro e escuro, e o que foi simulado.
- No checkout da beta, o Orca recebeu o foco por AT-SPI e gerou anúncios
  para o canal, detalhes e consulta da janela de atualização em Xvfb.
  Não houve reprodução de voz nem validação completa da dock com leitor
  de tela.
- Permanecem em avaliação o login em conta convencional nova, reconexão
  de monitores físicos, uso prolongado e a matriz de dispositivos. Não há
  certificação de todas as distribuições, de hardware ou da KDE Store.

Se encontrar uma falha, informe a versão do Plasma, a escala, o tema e os
passos mínimos para reproduzir. Remova informações pessoais das capturas.

## Capturas de qualificação

Sessões virtuais do Plasma antes da troca de versão. À esquerda, o Menu Global
do KCalc e um único banner. À direita, a ilha e a dock na saída de escala 150%.
O espaço preto indica a diferença de altura lógica entre as saídas.

![Orla no tema claro](captures/beta-island-light.png)

![Orla no tema escuro](captures/beta-island-dark.png)
