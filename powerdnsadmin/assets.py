import re

from flask_assets import Bundle, Environment, Filter


class ConcatFilter(Filter):
    """Filter that merges files, placing a semicolon between them."""

    def concat(self, out, hunks, **kw):
        del kw
        out.write(";".join([h.data() for h, info in hunks]))


class ModernBrowserCssFilter(Filter):
    """Normalize concatenated Bootstrap 5 / AdminLTE 4 / Font Awesome CSS for rcssmin."""

    _charset = re.compile(r'@charset\s+(?:"[^"]*"|\'[^\']*\')\s*;', re.IGNORECASE)
    _obsolete_declarations = re.compile(
        r"-(?:moz-column-gap|webkit-text-size-adjust)\s*:[^;{}]+;?",
        re.IGNORECASE,
    )
    _obsolete_rules = re.compile(
        r"[^{}]*::-(?:moz-focus-inner|moz-focus-outer|webkit-slider-thumb:active)[^{]*\{[^{}]*\}",
        re.IGNORECASE,
    )
    _legacy_contrast = re.compile(r"(prefers-contrast\s*:\s*)high\b", re.IGNORECASE)

    def output(self, _in, out, **kwargs):
        del kwargs
        css = _in.read()
        css = self._charset.sub("", css)
        css = self._obsolete_declarations.sub("", css)
        css = self._obsolete_rules.sub("", css)
        css = self._legacy_contrast.sub(r"\1more", css)
        out.write(css)


css_login = Bundle(
    "node_modules/@fortawesome/fontawesome-free/css/all.css",
    "node_modules/admin-lte/dist/css/adminlte.css",
    filters=(ModernBrowserCssFilter, "rcssmin", "cssrewrite"),
    output="generated/login.css",
)

js_login = Bundle(
    "node_modules/jquery/dist/jquery.js",
    "node_modules/bootstrap/dist/js/bootstrap.bundle.js",
    "node_modules/admin-lte/dist/js/adminlte.js",
    "node_modules/knockout/build/output/knockout-latest.js",
    "custom/js/custom.js",
    filters=(ConcatFilter, "rjsmin"),
    output="generated/login.js",
)

js_validation = Bundle("node_modules/bootstrap-validator/dist/validator.js", output="generated/validation.js")

css_main = Bundle(
    "node_modules/@fortawesome/fontawesome-free/css/all.css",
    "node_modules/datatables.net-bs5/css/dataTables.bootstrap5.css",
    "node_modules/multiselect/css/multi-select.css",
    "node_modules/admin-lte/dist/css/adminlte.css",
    "node_modules/bootstrap-datepicker/dist/css/bootstrap-datepicker.css",
    "custom/css/custom.css",
    filters=(ModernBrowserCssFilter, "rcssmin", "cssrewrite"),
    output="generated/main.css",
)

js_main = Bundle(
    "node_modules/jquery/dist/jquery.js",
    "node_modules/jquery-ui-dist/jquery-ui.js",
    "node_modules/bootstrap/dist/js/bootstrap.bundle.js",
    "node_modules/datatables.net/js/jquery.dataTables.js",
    "node_modules/datatables.net-bs5/js/dataTables.bootstrap5.js",
    "node_modules/jquery-validation/dist/jquery.validate.js",
    "node_modules/moment/moment.js",
    "node_modules/admin-lte/dist/js/adminlte.js",
    "node_modules/multiselect/js/jquery.multi-select.js",
    "node_modules/datatables.net-plugins/sorting/natural.js",
    "node_modules/jtimeout/src/jTimeout.js",
    "node_modules/jquery.quicksearch/src/jquery.quicksearch.js",
    "node_modules/knockout/build/output/knockout-latest.js",
    "custom/js/app-authentication-settings-editor.js",
    "custom/js/adminlte-features.js",
    "custom/js/custom.js",
    "node_modules/bootstrap-datepicker/dist/js/bootstrap-datepicker.js",
    filters=(ConcatFilter, "rjsmin"),
    output="generated/main.js",
)

assets = Environment()
assets.register("js_login", js_login)
assets.register("js_validation", js_validation)
assets.register("css_login", css_login)
assets.register("js_main", js_main)
assets.register("css_main", css_main)
