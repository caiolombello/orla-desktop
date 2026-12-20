# Consulta experimental de updates

Disponível no checkout fonte e no ZIP da release 0.2.5, em `scripts/updates.py`. Execute no diretório extraído do bundle; o `.plasmoid` sozinho não contém a CLI nem uma interface de updates. A release 0.2.4 não incluía esse comando. Esta primeira fatia de U1 é uma CLI Linux com Python 3.10+ e biblioteca padrão. Ela consulta releases públicas do repositório oficial por HTTPS e compara a versão informada. O desktop não precisa estar aberto.

```bash
python3 scripts/updates.py check --installed-version 0.2.5 --channel beta
```

Substitua `--installed-version` pela versão que deseja comparar. O comando não detecta a versão instalada ou em execução. `stable` exclui a marcação de pré-release do GitHub e sufixos SemVer; `beta` inclui ambos. A beta `v0.3.0` e as alphas anteriores usam a marcação de pré-release do GitHub mesmo sem sufixo. Portanto, o canal estável pode retornar `no_release`.

O stdout contém um objeto JSON com `status`, `reason`, `source`, `installed_version`, `available_version`, `available_url`, `channel` e `checked_at` UTC. Versões seguem SemVer estrito; metadados de build não alteram a precedência.

| Estado | Significado |
|---|---|
| `update_available` | Existe uma versão elegível mais recente |
| `up_to_date` | A versão informada alcança ou supera a mais recente do canal |
| `no_release` | A consulta terminou sem release elegível no canal |
| `unavailable` | Entrada, rede, protocolo, resposta ou consulta incompleta impedem a comparação |
| `rate_limited` | O GitHub recusou a consulta com 403/429 |

Os três primeiros estados retornam código 0; os dois últimos retornam 2. A consulta não baixa pacotes, instala, grava cache, usa tokens ou altera a configuração da sessão. Há somente uma fonte fixa; redirects são recusados. Respostas/URLs incompatíveis produzem erro seguro, sem conteúdo bruto do servidor.

Limites: até duas páginas de 50 releases, 256 KiB por resposta e 384 KiB no total. Um teto cheio é tratado como consulta incompleta. O trabalho de rede ocorre em processos próprios, com deadline de até 5 segundos por requisição e orçamento total de 12 segundos; encerrar e recolher os recursos do último processo pode acrescentar até 0,5 segundo ao retorno (até 5,5/12,5 segundos). Não há tentativa automática após falha.

Execute esta CLI como processo independente. Seu transporte usa `fork` no Linux e não oferece uma API para importar em uma aplicação Qt com várias threads. O parâmetro interno `fetcher` é uma fixture síncrona cooperativa para testes, sem a garantia de deadline do transporte de produção.

```bash
python3 -m unittest discover -s tests -p 'test_updates.py' -v
```

Os 17 testes offline passaram em Python 3.14.7; a revisão independente repetiu o resultado. A cobertura inclui canais, precedência, respostas inválidas/grandes, paginação incompleta, URLs hostis, falhas de protocolo/rede e encerramento de um worker bloqueado com PID morto e reapado. A consulta anônima com o transporte final comparou `0.2.3` no canal beta e retornou `update_available`, versão `0.2.4`. Isso verifica somente a consulta e comparação, sem instalar ou validar um pacote. A CI executa os testes offline em processo próprio.

U1 completo ainda exige a entrega instalada e a proveniência da dock instalada/em execução. A fase A abaixo acrescenta histórico, canal e UI no Source. U2 exige compatibilidade, autenticidade dos pacotes, preservação da configuração e recuperação após atualização interrompida.

Fontes: [API de releases GitHub](https://docs.github.com/en/rest/releases/releases?apiVersion=2022-11-28#list-releases), [paginação](https://docs.github.com/en/rest/using-the-rest-api/using-pagination-in-the-rest-api) e [limites de consultas](https://docs.github.com/en/rest/using-the-rest-api/rate-limits-for-the-rest-api#exceeding-the-rate-limit).


## Janela Source — fase A de U1

Em uma cópia completa do Source, Python/PySide6 6.11+ pode abrir a janela independente:

```bash
python3 -B scripts/orla.py updates desktop
```

A primeira abertura lê os metadados locais e o histórico, sem consultar a rede,
iniciar serviços ou inspecionar o Plasma. A janela dá preferência à dock instalada
para o usuário e usa o pacote fonte como alternativa. **Sobre os componentes**
mostra a origem. A leitura da versão em execução exige uma ação separada.
Sem referência válida, a consulta fica desabilitada.

Somente **Consultar agora** inicia a CLI existente em outro interpretador, com
argumentos literais. O processo Qt não importa o transporte de rede. O watchdog
externo é de 15 segundos; stdout/stderr retidos têm limite de 16 KiB cada. A janela
aguarda o encerramento do processo e de seu grupo antes de concluir o fechamento.
Nenhuma consulta executa instalação, update, rollback, coleta ou integração opcional.
A abertura da página canônica de release requer um clique explícito; o retorno
do navegador confirma apenas a solicitação de abertura.

O canal Estável/Beta é salvo em `$XDG_CONFIG_HOME/orla/updates.json`. O histórico
fica em `$XDG_CACHE_HOME/orla/updates-desktop.json`, com uma tentativa e a última
consulta concluída por canal e referência completa (papel, componente, origem,
versão, commit ou nulo e digest). XDG vazio/relativo usa os diretórios padrão do
HOME. Os arquivos são limitados, validados e substituídos atomicamente com modo
0600; links, arquivos não regulares e pais inseguros são recusados. Perda ou falha
de cache não impede uma consulta e nunca autentica o publicador.

Reabrir, mudar canal ou expandir informações não consulta. Um registro reaberto é
sempre histórico datado; uma falha recente permanece principal mesmo após sucesso
anterior. `no_release`, indisponibilidade e limite de consultas não afirmam que a
dock está atualizada. `checked_at` identifica o início informado pela CLI; o host
registra a conclusão separadamente. A interface apresenta datas e horas no formato
da localidade e no fuso local, inclusive quando a data difere do dia em UTC. Os
valores UTC canônicos continuam intactos no histórico e podem ser lidos na expansão
de componentes. A formatação não torna atual um resultado salvo. Horários
futuros continuam marcados não confiáveis.

A CLI e seu contrato puro continuam no ZIP de contribuição. Os módulos e testes
desktop são excluídos desse ZIP porque `workspace/Updates.qml` não faz parte dele;
`updates desktop` recusa esse kit incompleto antes de importar Qt. O `.plasmoid`
continua sem CLI/UI. A entrega separada do Workspace é descrita a seguir.

## Entrega no bundle e na entrada instalada — fase B

O candidato Workspace usa `orla-workspace-package-0.2`: exatamente os 16 arquivos
anteriores mais `workspace/Updates.qml`, `scripts/updates.py`,
`scripts/updates_contract.py`, `scripts/updates_desktop_state.py` e
`scripts/updates_desktop.py`. O manifesto não conta entre os 21. O verificador e
seu pin no novo gerenciador mudam juntos; estado/âncora permanecem no schema 0.1.

`workspace/main.py --updates` verifica o bundle inteiro antes de Qt e abre a QML
real, sem serviço, NativeRuntime ou refresh de layout. `--service` é exclusivo;
`--version` continua sem Qt e `--diagnose` carrega ambas as superfícies com
controllers inertes, XDG privado e buses ausentes. A referência explícita é
`bundle/workspace/verified-manifest`, com versão, commit e digest canônico do
manifesto verificado, exibida como **esta cópia do Workspace**. Isso não comprova
instalação, dock carregada, autenticação do autor ou assets compatíveis da família.

A entrada **Sobre e atualizações do Orla** executa o wrapper absoluto com
`--updates`. A ação **Composição Orla** executa o mesmo wrapper sem flags;
`orla-workspace` direto mantém a composição. Não há quarta saída, integração
padrão, serviço ou job. Abrir/reabrir/trocar canal é passivo; somente Consultar
agora inicia a CLI. A lease compartilhada bloqueia update/uninstall/rollback/
recover até a GUI e a consulta concluírem a limpeza, inclusive após sinais.

O formato é incompatível com as ferramentas antigas. Use a [rota de instalação
nova com confiança independente](workspace-composition.md#formato-01--02-instalação-nova-com-confiança-independente):
recover/uninstall com ferramentas antigas; confirme ausência e retenha âncora e
histórico; obtenha ferramentas novas confiáveis fora do ZIP e instale o novo
arquivo com pins explícitos. Não há migração ou update/rollback entre formatos,
adoção de arquivos, alteração de recibos ou troca das ferramentas instaladas.

A qualificação desta fase é privada, sintética e offscreen. Integração, revisão,
publicação e instalação na sessão pertencem a Root. A proveniência da dock
instalada/em execução continua aberta; U1 permanece parcial e U2, Plasma/Wayland/AT
não são qualificados por esse fluxo.

As suítes `test_updates_desktop*.py` usam a QML de produção e processos sintéticos,
com HOME/XDG/TMPDIR privados, buses ausentes e Qt offscreen/software. A galeria
inclui estados de consulta, histórico, falha e foco curto, em claro/escuro.
As APIs de sessão são as de [QProcess no PySide6 6.11](https://doc.qt.io/qtforpython-6.11/PySide6/QtCore/QProcess.html):
`CreateNewSession` e `CloseFileDescriptors`, sem modificador Python entre fork/exec.

## Dock instalada para o usuário — fase C

Ao abrir e antes de cada consulta, a janela lê somente
`$XDG_DATA_HOME/plasma/plasmoids/org.caiodock.dock/metadata.json` (padrão
`~/.local/share`). A leitura usa os mesmos limites do histórico: 16 KiB, arquivo
regular e nenhum link no caminho. Ela não cria arquivos, não consulta o Plasma e
não inicia processos. Com ID `org.caiodock.dock` e versão SemVer válidos, essa
dock passa a ser a referência da consulta, com a origem **dock instalada para
este usuário**. O histórico é separado por referência: o resultado salvo da cópia
fonte ou do bundle não é apresentado como resultado da dock instalada.

Sem esse arquivo, ou com metadados inválidos, a referência continua sendo o pacote
fonte ou a cópia verificada do Workspace. **Sobre os componentes** diz qual dos
três casos ocorreu e mostra a outra referência quando a dock instalada é usada.
Uma atualização entre abrir a janela e consultar é percebida, porque a leitura se
repete antes de iniciar a CLI.

**Ler versão em execução**, dentro de Sobre os componentes, é a única ação que
pergunta ao Plasma. Ela envia por D-Bus um script fixo e somente leitura a
`org.kde.PlasmaShell.evaluateScript`, com prazo de 3 segundos, e recebe as versões
dos widgets `org.caiodock.dock` carregados. A resposta precisa ser um objeto
exato com até 16 versões SemVer; qualquer outra coisa vira “não foi possível ler
agora”. Sem dock carregada, a linha diz isso. Quando a versão carregada difere da
instalada, a janela sugere recarregar o Plasma ou entrar de novo na sessão. Abrir
a janela, trocar o canal ou consultar releases nunca faz essa leitura.

Limites: uma dock instalada para todo o sistema não é lida, e a leitura em
execução reflete os metadados que o Plasma carregou, não a integridade dos
arquivos. Metadados não autenticam o publicador.

Uma prova sem janela, com os dados reais deste usuário e configuração/cache
temporários, leu a dock 0.2.9 instalada e consultou o canal beta anonimamente:
`up_to_date`, com a release 0.2.9. Uma leitura sob pedido, também sem janela, recebeu
do Plasma a dock 0.2.9 em execução e não gravou arquivos.

## Atualizar a dock — U2

```bash
python3 scripts/orla.py update apply      # canal beta; --channel stable para só estáveis
python3 scripts/orla.py update status
python3 scripts/orla.py update rollback   # volta à versão guardada pelo último apply
```

**Confiança (decidida pelo mantenedor em 25/10/2026):** só o repositório oficial
no GitHub, por HTTPS, e o `SHA256SUMS` publicado na mesma release. É a mesma
confiança do caminho de instalação do README; os artefatos ainda não são
assinados. Os downloads seguem apenas os redirecionamentos HTTPS do próprio
GitHub (`github.com`, `objects.githubusercontent.com`,
`release-assets.githubusercontent.com`) e têm limite de tamanho.

O `apply` faz, nesta ordem:

1. consulta a release mais nova do canal com a CLI de updates, num processo
   próprio. Se não há versão mais nova, nada é baixado;
2. baixa o `SHA256SUMS`, que precisa listar o applet uma única vez, e o
   `.plasmoid`, e confere o hash;
3. confere o pacote: caminhos seguros, `org.caiodock.dock`, a versão igual à da
   release e a versão do executável do Plasma igual ou superior ao mínimo do pacote;
4. guarda a dock instalada como `.plasmoid` em
   `~/.local/state/orla/dock-update/kept/`;
5. instala pelo mesmo caminho do `install` e confere a versão e os arquivos do
   pacote no disco. Se houver falha, tenta reinstalar a cópia anterior e só
   registra `rolled_back` depois de conferir os arquivos restaurados.

Na versão do código-fonte posterior à 0.3.0, o atualizador recusa uma
árvore com links simbólicos, entradas especiais ou diretórios ilegíveis.
Ele sincroniza a cópia anterior e o registro de recuperação antes de chamar
o instalador. A conferência exige a mesma lista de arquivos e os mesmos
bytes do pacote. Somente arquivos `.pyc` em `__pycache__` são ignorados.
Se a instalação contiver modificações locais, preserve uma cópia separada.

Uma atualização interrompida (`installing` ou `recovery_required`) bloqueia
outra instalação pelo atualizador. Use `update status` e confira se a cópia
anterior está disponível antes de executar `update rollback`. A reversão
confere o caminho, o identificador e a versão do pacote. Os novos registros
também guardam o SHA-256 da cópia. Se a conferência falhar, preserve o registro
e o backup para diagnóstico. O atualizador serializa essas operações por usuário.

Perfis e configurações ficam fora do pacote e não são tocados. Depois de
atualizar ou voltar, o Plasma precisa reiniciar (ou sair e entrar) para carregar
a versão nova. O registro fica em `~/.local/state/orla/dock-update/state.json`.

### Na janela Sobre e atualizações (Source)

Quando a referência é a dock instalada para o usuário e a última consulta achou
uma release mais nova, a janela mostra **Atualizar a dock para X** (a ação
principal da tela). A janela passa ao atualizador o canal, a versão instalada e
a versão exibida no botão. Se alguma dessas versões mudar, consulte novamente
antes de instalar. A reversão também exige o destino exibido. A janela aguarda
o fim da operação, confere o resultado da CLI e relê o registro e a versão
instalada. Depois de atualizar ou voltar, a janela pede para reiniciar
o Plasma ou entrar de novo, sem reiniciar nada sozinha. Com uma versão guardada
e o registro em `applied`, `installing` ou `recovery_required`, aparece
**Voltar para a dock X**. O bundle do Workspace não carrega o CLI da dock, então
lá os botões não aparecem.

![Atualização disponível, escuro](screenshots/updates-apply/dark-apply-available.png)
![Atualizada, escuro](screenshots/updates-apply/dark-applied.png)
![Atualização disponível, claro](screenshots/updates-apply/light-apply-available.png)
![Atualizada, claro](screenshots/updates-apply/light-applied.png)

`tests/test_updates_desktop_apply.py` cobre a regra de quando oferecer, os
resultados fixos (atualizada, nada novo, versão anterior restaurada, recuperação
pendente, falha), o watchdog, o fechamento que espera, a volta, o leitor do
registro e a vista com teclado e foco. Em 19/12/2026 a janela no estilo Fusion consultou
o canal beta em uma pasta de usuário temporária, baixou o pacote oficial 0.2.11,
atualizou a 0.2.10 e reverteu a operação. A validação por arquivo e os limites
estão no [registro de qualificação](validation/beta-readiness.md).

Testes: `tests/test_dock_update.py` (offline) cobre a atualização com a versão
guardada, as recusas sem mudar nada (hash, SHA256SUMS duplicado, versão,
pacote de outro applet, Plasma antigo, arquivo que não é ZIP), a volta
automática depois de uma instalação falha, os erros finitos e os hosts
permitidos. Numa pasta de dados temporária, com a rede e o `kpackagetool6`
reais, a 0.2.10 publicada foi atualizada para a 0.2.11 e voltou para a 0.2.10.

