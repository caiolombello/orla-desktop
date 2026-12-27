# Temas e presets portáteis / Portable themes and presets

O código-fonte aceita os formatos `1.0` e `0.1-experimental`. A versão **1.0 do formato**
é candidata para validação externa. A [beta pública 0.3.0](validation/release-0.3.0.md)
lê somente `0.1-experimental`. Use [Maré](../themes/examples/mare.json) para
testar com a beta e [Essencial](../themes/examples/essential.json) para criar
um tema no novo formato. Os dois usam as mesmas regras de validação.

O editor exporta presets em `1.0`. Para compartilhar com a beta, faça uma cópia
e troque `formatVersion` por `0.1-experimental` na raiz e em `appearance`.
Em um tema, troque apenas o campo da raiz. A versão do tema definida pelo autor
fica em `version`. O formato local dos perfis permanece inalterado, inclusive
depois de aplicar um preset novo e reinstalar uma versão anterior da dock.

Source builds read both versions and export portable presets in `1.0`.
The format is a candidate for external validation. For beta 0.3.0 use the
Maré example or set `formatVersion` to `0.1-experimental` in a copy of the
document, including the nested appearance in a preset. Saved profiles retain
their current storage format. The CLI and D-Bus response envelopes keep their
own version. Read `theme.formatVersion` for the validated document version.

## Applet preview / Prévia no applet

In Appearance settings, expand **Tema em JSON**, choose **Import file…**
or paste a complete `1.0` or `0.1-experimental` document, then choose **Use in preview**. Parsing is explicit;
editing the text alone never previews it. The imported ten tokens replace the
current temporary appearance draft while retaining its valid base preset. You
can continue editing tokens, then use the existing Apply, Undo, Cancel or Escape
controls. Apply writes only the normalized appearance to the current profile.
Pending or invalid non-empty input blocks Apply and profile create/switch; an
invalid attempt preserves the most recent good preview. Clear JSON removes the
pending text/error while retaining that preview.

Declared name, author, version and license are shown as plain text. They are
unverified claims: identity, ownership and redistribution rights are not checked.
The document and metadata are not saved, installed or exported. File import accepts
one local JSON file; downloads, remote URLs, catalogs and executable content are
unsupported. The text widget can temporarily receive a larger clipboard paste; the
parser bounds its own work using a 65,536-byte-equivalent UTF-8 limit. Because Qt
has already decoded the text, this does not prove an original file's encoding or
strictly bound native clipboard memory.

### Importar arquivo / Import file

**PT-BR:** no checkout atual, o instalador registra a leitura de temas separadamente
dos plugins de projetos. Ela requer PySide6 QtCore/QtDBus e a sessão D-Bus do usuário;
o dock e o JSON colado continuam disponíveis sem isso. Depois de instalar essas
dependências, reinstale o pacote para registrar a ação. O serviço só inicia ao
aceitar um arquivo no seletor; não é necessário `--with-integrations`.

Importar preenche o JSON e bloqueia **Aplicar** até **Usar na prévia**. Uma falha
preserva a última prévia válida. Cancelar o seletor não muda a prévia; mudar de aba,
fechar o editor ou fazer uma edição mais recente descarta respostas pendentes.
A leitura tem prazo limitado e aceita somente arquivo regular local, UTF-8 e o
schema abaixo. Não há escrita em configuração durante seleção ou leitura.
Com a dock em ocultar automaticamente, ela pode cobrir **Abrir** e **Cancelar** no
seletor, que abre centralizado sobre o editor junto à dock. Use clique duplo no
arquivo, Enter para abrir ou Escape para cancelar, ou arraste o seletor pela barra
de título.

**EN:** the current installer registers theme-file import independently of project
plugins, using optional PySide6 QtCore/QtDBus and the user's D-Bus session. Reinstall
after adding dependencies. The service starts lazily after file selection;
`--with-integrations` is unnecessary. Loading only fills pending input: explicit
preview and Apply remain required. Cancel, tab changes and newer edits revoke the
pending result. Failures preserve the last good preview. Native file acceptance,
Escape and the complete shipping flow still require their separate Wayland gate;
offscreen tests and the isolated chooser prototype do not qualify that behavior.
With the dock set to auto-hide, it can cover **Open** and **Cancel** in the chooser,
which KDE centers over the editor next to the dock. Double-click the file, press Enter
to open or Escape to cancel, or drag the chooser by its title bar.

See the [consumer validation record](validation/theme-consumer-0.2.6.md) for the
synthetic evidence and unqualified native behavior.
The [file-import validation record](validation/theme-file-import-0.2.9.md) covers
the new service, editor, captures and remaining Wayland gates.

## Aparência portátil / Portable appearance

O módulo recolhível **Aparência portátil**, na aba Aparência, exporta o estado salvo da aparência e a ordem/visibilidade dos sete widgets. A exportação não inclui apps fixados, nome/ID de perfil, eventos, contexto, caminhos ou dados de integrações. O campo de saída permite selecionar e copiar manualmente; não lê arquivos nem grava automaticamente no clipboard.

Para importar, use um perfil criado na aba Perfis, cole o documento e escolha **Usar na prévia**. Apenas colar não muda o dock. **Aplicar** salva aparência e widgets juntos no perfil atual; **Cancelar**, Escape ou fechar descartam a prévia; **Desfazer** restaura os dois campos enquanto o perfil/revisão não tiver mudado. Texto inválido não escreve e preserva a última prévia válida. As preferências anteriores podem ser exportadas; sua importação exige criar ou escolher um perfil explicitamente.

Este preset usa `kind: "orla-appearance-preset"` e a mesma versão na raiz e em `appearance.formatVersion`. É um documento separado do tema com autoria descrito abaixo. O [schema de preset 1.0](../themes/schema/appearance-preset-1.0.schema.json) exige `appearance` com os dez tokens/baseTheme e `widgets` com cada ID conhecido exatamente uma vez; a ordem da lista é a ordem da dock. Versão, campos extras, duplicatas, tipos/ranges inválidos e entrada acima dos limites do parser são rejeitados. O [schema da beta](../themes/schema/appearance-preset-0.1-experimental.schema.json) continua disponível.

The expandable **Aparência portátil** module exports saved appearance and the order/visibility of the seven widgets. Copy the selectable output manually. To import, explicitly create or choose a managed profile, paste the document and choose **Use in preview**. Apply commits appearance and widgets together; Cancel/Escape discard, and Undo restores both while the profile/revision is unchanged. This separate preset contains presentation data only; it is not a theme with authorship or a profile backup.

## Autoria / Authoring

Para criar seu primeiro tema e enviar uma contribuição, siga o
[teste externo de autoria](../themes/community/README.md).

Copie um [exemplo claro](../themes/examples/essential.json) ou
[escuro](../themes/examples/mare.json), altere autoria, ID, licença e tokens.
Copy a [light](../themes/examples/essential.json) or
[dark](../themes/examples/mare.json) example and edit its author, ID, license and
tokens. These synthetic examples are licensed MIT; their IDs do not establish
domain ownership, trust or compatibility with an installed Orla version.

```bash
python3 scripts/themes.py validate themes/examples/mare.json
python3 scripts/themes.py validate themes/examples/mare.json --json
python3 scripts/themes.py pack themes/examples/mare.json --output /tmp/orla-theme-demo
python3 -m unittest discover -s tests -p 'test_themes.py' -v
```

No Linux, Python 3.10+ e biblioteca padrão bastam; nenhuma conta, Qt, API, IA ou
pacote pip. On Linux, Python 3.10+ and its standard library are sufficient. No
accounts, Qt, API, AI or pip packages are required. Commands read the explicit input; only `pack` writes
to the explicit output directory. Existing output files are preserved: choose a
new directory to pack again. The input and final output directory cannot be
symlinks. No archive extraction, discovery or installation occurs.

### Conferir e remover um tema

1. No checkout atual, valide sua cópia com `python3 scripts/themes.py validate meu-tema.json`.
2. Em **Aparência → Tema em JSON**, importe o arquivo, confira autoria e licença
   e use a prévia. Cancele uma vez para confirmar que o perfil não mudou.
3. Importe de novo e aplique. Feche e reabra a configuração para conferir o
   resultado. A dock guarda só os valores de aparência. O arquivo pode ser
   removido sem afetar o perfil.
4. Use **Desfazer** enquanto a revisão anterior estiver disponível. Para uma
   cópia duradoura, exporte o preset anterior antes de aplicar e guarde-o.
   **Restaurar** usa as preferências de base, que podem diferir desse preset.

## Contrato / Contract

Use um objeto JSON com todos os campos abaixo, sem campos extras em qualquer
objeto. Use a JSON object with every field below and no additional object fields.

| Campo / Field | Regra / Rule |
|---|---|
| `formatVersion` | String literal `1.0` or `0.1-experimental` |
| `id` | 1–120 characters; lowercase ASCII reverse-domain labels, e.g. `org.example.my-theme`; labels start with a letter, contain letters/digits and internal single hyphens; at least two labels |
| `name`, `author` | 1–120 characters; plain text under the character rule below |
| `license` | 1–80 characters; explicit plain-text declaration, e.g. `MIT` or `GPL-3.0-or-later`; validation does not verify redistribution rights |
| `version` | Theme version, 1–32 characters; three numeric segments `major.minor.patch`, no leading zeros except `0`, no suffix |
| `tokens` | Object containing all ten tokens below |

Texto simples: letras ASCII e latinas `À–Ö`, `Ø–ö`, `ø–ÿ`, dígitos ASCII,
espaços internos e `.,_+-`. Não há espaços nas extremidades, controles,
marcação, expressões ou URLs. Esta restrição experimental ainda não cobre
todos os alfabetos. Plain text permits ASCII letters, Latin letters `À–Ö`,
`Ø–ö`, `ø–ÿ`, ASCII digits, internal spaces and `.,_+-`. Leading/trailing spaces,
controls, markup, expressions and URLs are rejected. This experimental character
set does not yet cover every alphabet.

| Token | Tipo e limites / Type and inclusive limits | Significado proposto / Proposed meaning |
|---|---|---|
| `foreground`, `muted`, `accent`, `surface`, `border` | Six hex digits prefixed by `#`; upper/lowercase accepted, output normalized to lowercase `#rrggbb` | Text, secondary text, accent, background and outline colors |
| `radius` | Finite JSON number, 0–32 | Corner radius in logical pixels |
| `spacing` | Finite JSON number, 0–16 | Tile spacing in logical pixels |
| `opacity` | Finite JSON number, 0.4–1 | Surface opacity, separate from RGB colors |
| `iconSize` | Finite JSON number, 24–64 | Icon size in logical pixels |
| `reducedMotion` | JSON boolean `true` or `false` | Request reduced animation |

Números podem ser fracionários; booleanos não são números. Não há tokens
opcionais/defaults implícitos. Numbers may be fractional; booleans are not
numbers. There are no optional tokens or implicit defaults. Assets, paths,
imports, fonts, URLs, QML, JavaScript and other code are unsupported. Adding such
fields fails validation rather than granting capabilities. Metadata is displayed
as text and is never evaluated. Future consumers must keep that rule.

Arquivo: UTF-8 estrito sem BOM, até 65.536 bytes, no máximo quatro níveis de
objetos/arrays (o tema válido usa dois). Chaves duplicadas, NaN, Infinity e números
que transbordam para infinito são rejeitados antes do consumo. File: strict UTF-8
without a BOM, at most 65,536 bytes and four object/array levels (a valid theme
uses two). Duplicate keys, NaN, Infinity and numbers overflowing to infinity are
rejected. Only regular input files are read, with bounded reads.

O [schema 1.0](../themes/schema/theme-1.0.schema.json), assim como o [schema da beta](../themes/schema/theme-0.1-experimental.schema.json), descreve
exatamente os campos, tipos e valores aceitos após parse. Limites de bytes,
UTF-8, duplicatas e profundidade são regras obrigatórias do parser e não são
expressáveis apenas pelo JSON Schema; `x-maxBytes`/`x-maxDepth` são anotações.
The JSON Schema describes the same parsed field/type/value contract as the
runtime validator. Byte size, encoding, duplicate keys and depth are mandatory
parser rules beyond standard JSON Schema; its `x-maxBytes`/`x-maxDepth` keywords
are annotations. Use the CLI or Python parser for complete validation.

## API, erros e artefato / API, errors and artifact

The canonical Python implementation now ships in
`package/contents/code/theme_format.py`. The `scripts/themes.py` facade retains
the CLI and documented exports below, including when called from another working
directory. Packing preserves the source document version.

`from scripts import themes` exposes these experimental functions:

- `parse_theme(data: bytes) -> dict`: bounded strict decode, parse and validation.
- `load_theme(path: Path) -> dict`: bounded regular-file read and validation.
- `validate_theme(value: object) -> dict`: validate already parsed data.
- `canonical_bytes(value: object) -> bytes`: validate and produce canonical bytes.
- `pack_theme(source: Path, output_dir: Path) -> Path`: validate before creating an
  output directory and atomically publish one complete artifact without replacing
  existing files.

Validation returns a new dictionary; the caller's input is preserved. Failures
raise `ThemeError`, a `ValueError` subclass with `errors`, a list containing the
first `{field, code, message}` error. `field` uses a `$` root and slash-separated
known field names. Messages never echo rejected values. Example:

```json
{"valid":false,"formatVersion":"0.1-experimental","errors":[{"field":"$/tokens/opacity","code":"range","message":"Use a number from 0.4 to 1."}]}
```

**Base do leitor local / Local reader foundation:** o pacote também contém
`theme_file.py`, um leitor interno experimental de uma única URL `file:///`
absoluta e percent-encoded. O limite da URL é 16.384 bytes; host, query, fragmento,
escapes inválidos e controles são recusados antes de abrir o arquivo. O caminho
é decodificado uma vez em UTF-8 estrito e passa pelo leitor regular e parser de
65.536 bytes existentes. A CLI recebe uma URL e retorna somente
`{valid, formatVersion, theme}` ou `{valid, formatVersion, errors}`, com códigos
de saída 0/1/2 para sucesso, validação/I/O e uso inválido. O resultado não
acrescenta caminho, nome do arquivo ou conteúdo inválido aos erros.

The installed reader and parser run together with Python's standard library,
without the source checkout, Qt, launcher or optional integrations. This is a
foundation for a future chooser: no Import file button or D-Bus activation ships
in this increment, and it never saves appearance or configuration. Parent paths
may resolve symlinks; only the final opened path rejects a symlink. A concurrent
write is not an atomic snapshot, and the bounded read does not guarantee a hard
deadline for a stalled filesystem. The future service must own its worker and
timeout. Chooser focus/return on Wayland remains unqualified.

`validate --json` writes `{valid, formatVersion, theme}` on success or
`{valid, formatVersion, errors}` on failure. Exit statuses: `0` success, `1`
validation/I/O failure, `2` CLI usage error. Human errors go to stderr; JSON
validation results go to stdout. Codes are `type`, `size`, `utf8`, `json`, `depth`,
`duplicate_key`, `nonfinite`, `unknown_key`, `required`, `format_version`,
`length`, `format`, `range`, `file`, `exists` and `output`. Fix the indicated field
using the table; for file/output errors check the explicit path and permissions.

`pack` produces `<id>-<version>.orla-theme.json`: UTF-8, sorted keys, compact JSON,
lowercase RGB colors, integral numeric tokens represented as integers, and one
final newline. No timestamps, archive, signature, secret or application
configuration is included. Identical normalized data produces identical bytes
on repeated packs; arbitrary precision decimal equivalence is not promised.

`pack` escreve em arquivo temporário exclusivo no mesmo diretório, finaliza a
escrita/flush/fechamento e publica o arquivo completo por hardlink atômico sem
sobrescrita. Falha de escrita/flush não publica arquivo final parcial; a limpeza
remove somente o temporário criado pela operação, nunca um destino existente.
O diretório criado pode permanecer vazio. Caminhos com NUL ou Unicode não
codificável retornam erros estruturados `file`/`output`.

`pack` writes an exclusive same-directory temporary file, finishes
writing/flushing/closing it, then atomically publishes the complete file with a
non-replacing hardlink. A write/flush failure does not publish a partial final
artifact; cleanup removes only the temporary created by this operation and never
an existing destination. A newly created directory may remain empty. Paths with
NUL or unencodable Unicode return structured `file`/`output` errors. Filesystems
must support hardlinks; otherwise packing fails safely. Atomic visibility does
not promise durability across power loss: the tool does not fsync files or
directories. Permission changes or process/system termination may prevent
temporary cleanup.

Packing/validation proves structure, not appearance, accessibility, publisher
identity, license ownership or native compatibility.
