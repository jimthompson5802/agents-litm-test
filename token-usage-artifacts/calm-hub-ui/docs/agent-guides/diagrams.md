### Diagram tabs and decorators

`DiagramSection` draws its tabs from `DIAGRAM_TABS` (`diagram-section/tabs/`). A tab has an id (the
`?tab=` value), a label, an icon, an optional visibility rule and a render function. An unknown or
hidden tab falls back to `diagram`. An unknown tab id is also dropped from the URL. A tab that keeps state in the URL lists its parameters in
`searchParams`, so a version change keeps them. Add a tab there, not as a new branch in
`DiagramSection`.

### Diagram lenses

A different picture of the same architecture is a **lens** of the Diagram tab, not a tab. A lens has the same
shape as a `DIAGRAM_TABS` entry (`diagram-section/tabs/diagramLenses.tsx`). Hub's own lenses are `calm`, the CALM
diagram, and `json` (`?tab=json` redirects to it) (`HUB_LENSES`). An extension adds a lens with a `diagram-lens`
entry in its manifest, such as the `c4` extension, and `DiagramLensView` draws its graph reply with its notation.
`diagramLenses()` lists Hub's lenses, then the lenses of the enabled extensions from the registry. Until the
registry loads, or if it fails, it lists only Hub's lenses, and `DiagramSection` keeps an unknown `?lens=` while the
registry loads. The backend refuses a lens id that two extensions declare, or `calm` or `json`. Do not add a
lens drawing for one extension: extension code must not run in Hub's origin (ADR 0013).

The URL is `?lens=<id>` plus the lens's own `searchParams`, with no `tab`. An unknown or hidden lens falls back to
`calm`. A version change keeps the lens and its parameters (`diagramTabQuery`). A lens change keeps the other query
parameters, such as `node`, and Hub keeps the selection when only the lens or its parameters change
(`withoutLens`). A lens click that selects a node and changes the lens parameters is one navigation that names the
node (`setLens`): two navigations from one click both start from the old URL, so the second undoes the first. A
choice that leaves the query as it is does not navigate, because Hub reloads the resource on a new location key.
Each lens fits its own view. The layout controls, the component search and the version compare belong
to the `calm` lens. An extension lens draws the decorator overlays too (`extensions/lens/overlays.ts`): a lens
element shows only the decorators of the CALM ids in its `calm` list, and a decorated id that no element names is
reported on the diagram, never moved to another element. `DiagramSection` polls decorators while an extension
lens shows. An extension lens draws its controls on its canvas (`LensToolbar`). On desktop,
the Diagram tab names the open lens, and its chevron opens `LensMenu`: the lenses, with a text filter, so many
lenses take no more space in the header. The list and the mobile View sheet show Hub's lenses first, then the
extension lenses (`DiagramLens.extension`) under an "Extensions" heading, with the extension name on each row
(`lensGroups`). The layout controls keep their space (`invisible`) on another lens, so the tabs do not move when the
lens changes.

`src/decorator-renderer/` renders any decorator by the shape of its `data`. It must not import Hub
code, so that it can move to a package that the VS Code extension shares. The UI calls them
"Decorators", never "Metadata", which is the CALM `metadata` field (`MetadataPanel` is the panel
under the diagram). Hub gets the decorators from `DiagramSection` (`onDecoratorsChange`) and gives
them to the details drawer through `DecoratorsContext`, with the containment map that the overlays use, so a
container lists each decorator that its badges count. The API does not require any decorator field, so guard each
read. A missing type shows as "(no type)". A card is keyed by `decoratorKeys()`: the `uniqueId`, or the list index when the id is missing or
not unique, so a shift in the list does not remount a card. The details drawer heads its list "All decorators": a badge can count only
the newest decorator of each key. The card's
JSON view uses the write field names (`writableDecorator`) and leaves out the Hub-owned times, so it can be copied into
a `PUT`.

### Decorator overlays

One engine (`visualizer/overlay/`) draws decorators on the diagram from `decorator-views` entries that have an
`overlay` (types in `visualizer/contracts/decorator-view-contracts.ts`). Status values map to the fixed scale
`ok`, `warn`, `error`, `info`. The built-in views for `control-evaluation` and `deployment` come from classpath manifests through
`GET /api/calm/extensions`. If the registry is unavailable, `useDecoratorViews()` returns the bundled copy in
`builtinDecoratorViews.ts`; its test keeps it the same as the manifests. It reads the views again when `useExtensionsStatus()`
becomes `loaded`, so a retry that succeeds brings back the extension views. Only the registry says that an operator turned a
built-in off (`calm.extensions."<id>".enabled=false`), so the fallback draws both built-ins. `DiagramSection` polls all decorators of
the version every 5 s while the diagram, the Decorators tab or the details drawer shows (`useArchitectureDecorators`, one request;
after three failures in a row it backs off to 30 s, also when the view shows again) and gives the one list to the Decorators tab, the
details drawer and `Drawer`. Do not add a second request. `Drawer` gives the overlays to the diagram through
`DecoratorOverlayContext`, and `DiagramLensView` does the same for a lens, keyed by `lensOverlayKey()`.
`OverlayBadgeDetails` takes `subscribeToMoves`, so it closes on a pan or zoom of either canvas. Nodes and
edges read `useElementOverlays(id)`; do not add a type-specific badge. The badge details are a portal, but React still sends their events up to the node, so the details root
stops a click, a double click and a key (it handles Escape itself). The decision callouts, the hover list and the
Evaluations panel read control-evaluation fields, so they use `isControlEvaluationView()`: the id and
`source.builtIn`: when the built-in extension is disabled, an operator view can take its id.

`ExtensionService` uses its own axios instance, not `apiClient`, so a registry or extension call failure does not
open the global auth or outage page. The exception is a registry `401`: the registry is a Hub call, so it opens
the sign-in prompt. `ExtensionsProvider` (`extensions/ExtensionsContext.tsx`) owns the one `ExtensionService`.
Get it with `useExtensionService()`, not `new ExtensionService()` or a module singleton: the registry, the
decorator views and the slots then share one registry request, and a test can inject a service. The service
drops registry entries whose `hubApi` the UI does not support, and malformed entries (no string `id`, no list of routes, no
`contributes` object, or a UI extension point that is not a list of entries), for both paths. A `decorator-views` value
that is not a list gives no views, and the other views stay. After a failed load the provider
tries again with a backoff (5 s, doubled, up to 60 s; a new service starts it again), but not after a `401`.
`useExtensionsStatus()` gives `loading`, `loaded`, `failed` or `signed-out`. Use it where an empty list must not
mean "no extension", for example `ExtensionScreenPage` on a deep link.

