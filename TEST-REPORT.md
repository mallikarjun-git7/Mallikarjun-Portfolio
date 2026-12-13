# V6 reliability test report

Results from the packaged source in the local test environment:
- `npm run check`: passed.
- `npm test`: 6/6 passed; provider success/failure mocked.
- `npm run build:offline`: passed.
- Browser/HTTP smoke: 16 check groups passed (see output below).

Browser navigation to localhost was blocked by the sandbox. The suite used `--bridge` to render the exact built React HTML in Chromium and forward app API requests to a real local Node server. GitHub responses, the successful contact response and clipboard writes were simulated; local assets and PDF bytes were checked by actual HTTP. Live external URLs and actual download interaction were not exercised in the browser. Standard Vite build, hosted Vercel deployment, live Gemini and live Resend remain unverified. Desktop/mobile tests used reduced motion; no frame-rate or accessibility compliance guarantee is claimed.

## Browser/HTTP smoke output
PASS Five local asset URLs including actual PDF
PASS Actual HTTP API methods, validation, fallback, origin protection
PASS Desktop React render
PASS All initial internal anchor targets and external link attributes
PASS Hero navigation
PASS All four project filters
PASS All four project dialogs and close mechanisms
PASS Theme switch both directions
PASS Recruiter mode and restoration
PASS Terminal shortcuts, custom commands, Enter and clear
PASS GitHub error, retry, refresh (mock provider)
PASS Assistant prompts, question submission, FAQ and close
PASS Contact validation, real unconfigured API, retained fields, copy fallback, mocked success
PASS Resume download attribute and HTTP PDF checked
PASS Mobile navigation and width
PASS No uncaught browser JavaScript errors
16 check groups passed.

## V6.1 resume integration

Owner-uploaded PDF preserved byte-for-byte in public and dist. View and download links target the same PDF; HTTP response matches the source file. Re-ran syntax checks, offline build, all 6 backend tests and all 16 browser/HTTP check groups using the existing bridge and mocks. Live external providers and hosted deployment remain unverified.

## V6.2 verification
- Syntax checks and offline build passed.
- 7 Node automated tests passed, including local resume upload authentication, cross-origin rejection, invalid and oversized file rejection, actual replacement and PDF retrieval.
- 16 existing browser/HTTP check groups passed with the documented bridge; external providers remain mocked.
- Local editor form, wrong password rejection and successful upload tested through the HTTP bridge. Direct localhost browser navigation was blocked by the sandbox.
- Bundled source and dist PDFs match the supplied PDF byte-for-byte.
- Local editing only; hosted upload, Vite build, live provider delivery and deployed behavior are not verified.
