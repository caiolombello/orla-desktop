# Teste externo de autoria de temas do Orla

Crie um tema próprio e conte onde o guia funcionou ou deixou dúvidas. O teste
usa Linux e Python 3.10 ou mais recente. A validação roda offline, sem instalar
a dock, acessar contas ou alterar o Plasma. Use um editor de texto e o terminal
na raiz do kit ou do repositório. A beta 0.3.0 ainda lê o formato anterior.

## 1. Crie sua versão

Escolha um dos exemplos e copie-o para um arquivo novo. O comando abaixo
preserva um arquivo existente. Se já houver uma cópia, use outro nome.

```bash
cp -n themes/examples/essential.json meu-tema.json
```

Em `meu-tema.json`, mantenha `formatVersion` em `"1.0"`. Escolha um nome,
um pseudônimo público em `author`, um ID próprio em minúsculas, como
`org.example.dunas`, e uma versão, como `1.0.0`. Crie uma combinação de cores
sua. Por exemplo, edite `accent` e `surface` usando seis dígitos hexadecimais
depois de `#`. Confira os limites no [guia do formato](../../docs/theme-format.md#contrato--contract).
Declare a licença que você tem direito de oferecer. O validador confere
a estrutura dos dados. A autoria e a autorização de distribuição exigem revisão.

## 2. Valide, empacote e confira

```bash
python3 -IB scripts/themes.py validate meu-tema.json
saida=$(mktemp -d)
pacote=$(python3 -IB scripts/themes.py pack meu-tema.json --output "$saida")
python3 -IB scripts/themes.py validate "$pacote"
sha256sum "$pacote" | cut -d ' ' -f 1
```

Prossiga somente se cada comando funcionar. A validação deve exibir o ID e a
versão do seu tema. Guarde o código de 64 caracteres do arquivo empacotado.
Para testar a mensagem de erro, tente `radius` igual a `33` numa cópia.
A validação deve recusar esse valor. Corrija para um inteiro entre 0 e 32.
Ao empacotar de novo, escolha outra pasta de saída.

Se tiver a dock 0.4.0 em um perfil de teste, confira a
[prévia, o cancelamento e a reversão](../../docs/theme-format.md#conferir-e-remover-um-tema).
A etapa visual é separada. Informe quando não a tiver executado.

## 3. Contribua e registre o resultado

No [repositório do Orla](https://github.com/caiolombello/orla-desktop),
abra um PR com seu JSON em `themes/community/<id>.json`, substituindo
`<id>` pelo ID do tema. Envie somente o JSON, sem executáveis, imagens ou
arquivos de configuração. Para incluir um tema no repositório MIT, confirme
o direito de redistribuí-lo sob MIT e como quer receber crédito. Se preferir
não publicar o tema, proponha uma melhoria concreta no guia por PR e combine
com o mantenedor como reproduzir a validação do tema.

Inclua no PR os dados abaixo. Omita caminhos locais, nomes de contas e
capturas que revelem conteúdo pessoal.

- Revisão do código ou do kit, versão do Python e distribuição Linux.
- ID, versão, autoria pública e licença do tema.
- Resultado de cada comando, hash do pacote e resultado da entrada inválida.
- Etapas visuais realizadas e resultado, ou “não executadas”.
- Trecho confuso, dificuldade encontrada, ajuda recebida e sugestão de melhoria.

O mantenedor deve repetir os comandos em uma cópia limpa, comparar o hash,
revisar o conteúdo e a licença, registrar o resultado no PR e dar crédito ao
autor. Uma execução pelo mantenedor sozinho não conclui o teste externo.
