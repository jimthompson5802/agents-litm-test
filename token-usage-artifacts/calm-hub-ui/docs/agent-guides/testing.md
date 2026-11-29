## Testing

- Unit tests use Vitest + React Testing Library
- All new components and services must have tests
- Mock services at the module level with `vi.mock` and class constructor patterns
- E2E tests are in `cypress/`
- A test that fails only on CI with `Number of calls: 0` just after `await screen.findBy…` is
  usually an effect that has not run yet. To reproduce it, stub `performance.now` to add 10 ms on
  each call before `render`. Fix it with `await waitFor(...)` around the assertion.
- React Flow 11 gives a custom edge `url('#')` for an unset marker. Treat it as no marker (see
  `referencedMarker` in `FloatingEdge.tsx`), and test marker changes through a real `<ReactFlow>`.

### Storage must be injected, never taken from the global

Node 25+ ships the Web Storage API as a real global, and Node 26 **throws a
`DOMException`** when `localStorage` is touched without `--localstorage-file`. Under
Vitest's jsdom environment Node's global shadows jsdom's working implementation, so any
test that calls `.clear()` or `.getItem()` on the bare global fails.

Two defences, and new code needs both:

1. **Take `Storage` as a parameter.** `node-position-service.tsx`, `TimelineBar.tsx` and
   `viewportStore.ts` all accept an optional `Storage`, defaulting to `localStorage` /
   `sessionStorage`. In services and utilities take it as an argument; in components take
   it as a `storage?: Storage` prop. Tests pass `createMemoryStorage()` from
   `src/test-support/memory-storage.ts`. In a browser that blocks site data, reading the
   `localStorage` global itself throws, and a default parameter is read outside any
   `try`. So resolve a default with a `defaultStorage()` helper that returns `undefined`
   on failure (see `theme/useMotion.ts`, `theme/useTheme.ts` and `AppLayout`), and treat
   `undefined` as no storage: the control still works, but the choice is not kept. To
   test it, make the `localStorage` getter throw (see `AppLayout.test.tsx`).
2. **The safety net.** `vitest.setup.ts` stubs both globals with `createMemoryStorage()`
   for the whole run via `vi.stubGlobal`, so a test that forgets to inject still sees a
   working Storage rather than a throwing one. Do not rely on this in new code — it exists
   to stop the failure mode being silent. It also hides a default that reads the global
   outside a `try`, so test that case as item 1 says.

### Test both desktop and mobile

Any change that touches layout/rendering **must be verified at both a desktop and a
mobile viewport** — never just one.

- **Unit tests**: components that branch on `useIsMobile()` need cases for both
  renders. Drive the breakpoint by mocking `window.matchMedia` (returning
  `matches: true` simulates mobile, `false` desktop). `ControlDetailSection.test.tsx`
  and `hub/Hub.test.tsx` show the `mockViewport`/`mockMobileViewport` helper pattern.
  For a change of breakpoint in one render, `resizableViewport` in `hub/Hub.test.tsx` fires the change event.
  The default (no mock) reports desktop, so add explicit mobile cases.
- **Manual/visual check**: run `npm run start --workspace calm-hub-ui` and confirm the
  change at a desktop width and at a mobile width (≤1023px — e.g. a 390px-wide device
  in browser dev-tools). Confirm desktop is unchanged when the work was mobile-only.
