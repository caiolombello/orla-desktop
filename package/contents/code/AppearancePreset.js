.pragma library
.import "Appearance.js" as Appearance
.import "Profiles.js" as Profiles
.import "Theme.js" as Theme

var formatVersion = Theme.portableVersion;
var kind = "orla-appearance-preset";
var rootFields = ["formatVersion", "kind", "appearance", "widgets"];
var appearanceFields = ["formatVersion", "baseTheme", "tokens"];
var widgetFields = ["id", "visible"];

function validate(value) {
    const envelopeError = Theme.objectError(value, "$", rootFields);
    if (envelopeError) return envelopeError;
    if (value.formatVersion !== formatVersion && value.formatVersion !== Theme.legacyVersion)
        return Theme.failure("$/formatVersion", "format_version", "Use o formato 1.0 ou 0.1-experimental.");
    if (value.kind !== kind)
        return Theme.failure("$/kind", "kind", "Use um preset de aparência Orla.");
    const appearanceError = Theme.objectError(value.appearance, "$/appearance", appearanceFields);
    if (appearanceError) return appearanceError;
    if (value.appearance.formatVersion !== value.formatVersion)
        return Theme.failure("$/appearance/formatVersion", "format_version", "Use a mesma versão em todo o preset.");
    const appearance = Appearance.validate(Object.assign({}, value.appearance, {formatVersion: Appearance.formatVersion}));
    if (!appearance.value) {
        const errors = appearance.errors;
        if (!errors || !errors.length)
            return Theme.failure("$/appearance", "appearance", "Use uma aparência válida.");
        return Theme.failure(errors[0].field.replace("$/tokens", "$/appearance/tokens"),
                             errors[0].code, errors[0].message);
    }
    if (!Array.isArray(value.widgets) || value.widgets.length !== Profiles.widgetIds.length)
        return Theme.failure("$/widgets", "widgets", "Use cada widget conhecido uma vez.");
    const seen = new Set(), widgets = [];
    for (let index = 0; index < value.widgets.length; index++) {
        const entry = value.widgets[index], field = "$/widgets/" + index;
        const error = Theme.objectError(entry, field, widgetFields);
        if (error) return error;
        if (Profiles.widgetIds.indexOf(entry.id) === -1 || seen.has(entry.id))
            return Theme.failure(field + "/id", "widget_id", "Use cada widget conhecido uma vez.");
        if (typeof entry.visible !== "boolean")
            return Theme.failure(field + "/visible", "type", "Escolha ativado ou desativado.");
        seen.add(entry.id);
        widgets.push({id: entry.id, visible: entry.visible});
    }
    appearance.value.formatVersion = value.formatVersion;
    return {value: {formatVersion: value.formatVersion, kind: kind,
                    appearance: appearance.value, widgets: widgets}, error: "", errors: []};
}
function capture(savedAppearance, widgets) {
    // Only the saved appearance and widget presentation are exportable.
    const saved = Appearance.validate(savedAppearance);
    if (!saved.value) return Theme.failure("$/appearance", "appearance", "Use uma aparência válida.");
    saved.value.formatVersion = formatVersion;
    return validate({formatVersion: formatVersion, kind: kind, appearance: saved.value, widgets: widgets});
}
function parse(text) {
    return Theme.parseDocument(text, validate, rootFields.concat(appearanceFields, Theme.tokenFields, widgetFields));
}
function serialize(value) {
    const result = validate(value);
    return result.value ? JSON.stringify(result.value) : "";
}
