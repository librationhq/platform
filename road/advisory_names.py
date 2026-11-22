"""Names qualified for anonymous registry lookups from the verified 2026-11-22 lock inputs."""

# Source commit 97523842c13c4d177058232a138d4e659b4ce892. Extract the names from the CI wheel
# lock and the canonical registry nodes in the web lock. Review newly public names before adding them.
PUBLIC_NAMES = {
    "PyPI": frozenset("""
annotated-doc annotated-types anyio asgiref attrs certifi click croniter fastapi h11 httpcore httpx idna
packaging procrastinate psycopg psycopg-binary psycopg-pool pydantic pydantic-core python-dateutil
starlette typing-extensions typing-inspection tzdata uvicorn
""".split()),
    "npm": frozenset("""
@asamuzakjp/css-color @asamuzakjp/dom-selector @babel/code-frame @babel/compat-data @babel/core
@babel/generator @babel/helper-compilation-targets @babel/helper-globals @babel/helper-module-imports
@babel/helper-module-transforms @babel/helper-plugin-utils @babel/helper-string-parser
@babel/helper-validator-identifier @babel/helper-validator-option @babel/helpers @babel/parser
@babel/plugin-transform-react-jsx-self @babel/plugin-transform-react-jsx-source @babel/runtime
@babel/template @babel/traverse @babel/types @bramus/specificity @csstools/color-helpers
@csstools/css-calc @csstools/css-color-parser @csstools/css-parser-algorithms
@csstools/css-syntax-patches-for-csstree @csstools/css-tokenizer @exodus/bytes @jridgewell/gen-mapping
@jridgewell/remapping @jridgewell/resolve-uri @jridgewell/sourcemap-codec @jridgewell/trace-mapping
@oxc-project/types @rolldown/binding-android-arm64 @rolldown/binding-darwin-arm64
@rolldown/binding-darwin-x64 @rolldown/binding-freebsd-x64 @rolldown/binding-linux-arm-gnueabihf
@rolldown/binding-linux-arm64-gnu @rolldown/binding-linux-arm64-musl @rolldown/binding-linux-ppc64-gnu
@rolldown/binding-linux-s390x-gnu @rolldown/binding-linux-x64-gnu @rolldown/binding-linux-x64-musl
@rolldown/binding-openharmony-arm64 @rolldown/binding-win32-arm64-msvc @rolldown/binding-win32-x64-msvc
@rolldown/pluginutils @standard-schema/spec @tanstack/history @tanstack/react-router
@tanstack/react-store @tanstack/router-core @tanstack/store @testing-library/dom @testing-library/react
@types/aria-query @types/babel__core @types/babel__generator @types/babel__template
@types/babel__traverse @types/chai @types/deep-eql @types/estree @types/react @types/react-dom
@vitejs/plugin-react @vitest/expect @vitest/mocker @vitest/pretty-format @vitest/runner @vitest/snapshot
@vitest/spy @vitest/utils ansi-regex ansi-styles aria-query assertion-error axe-core
baseline-browser-mapping bidi-js browserslist caniuse-lite chai convert-source-map cookie-es css-tree
csstype data-urls debug decimal.js dequal detect-libc dom-accessibility-api electron-to-chromium entities
es-module-lexer escalade estree-walker expect-type fdir fsevents gensync html-encoding-sniffer
is-potential-custom-element-name isbot js-tokens jsdom jsesc json5 lightningcss
lightningcss-android-arm64 lightningcss-darwin-arm64 lightningcss-darwin-x64 lightningcss-freebsd-x64
lightningcss-linux-arm-gnueabihf lightningcss-linux-arm64-gnu lightningcss-linux-arm64-musl
lightningcss-linux-x64-gnu lightningcss-linux-x64-musl lightningcss-win32-arm64-msvc
lightningcss-win32-x64-msvc lru-cache lz-string magic-string mdn-data ms nanoid node-releases obug parse5
pathe picocolors picomatch postcss pretty-format punycode react react-dom react-is react-refresh
require-from-string rolldown saxes scheduler semver seroval seroval-plugins siginfo source-map-js
stackback std-env symbol-tree tinybench tinyexec tinyglobby tinyrainbow tldts tldts-core tough-cookie
tr46 typescript undici update-browserslist-db use-sync-external-store vite vitest w3c-xmlserializer
webidl-conversions whatwg-mimetype whatwg-url why-is-node-running xml-name-validator xmlchars yallist
""".split()),
}
