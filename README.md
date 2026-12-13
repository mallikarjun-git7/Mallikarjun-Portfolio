# Mallikarjun — Portfolio V6

React 19 + Vite frontend, native Node 22 API handlers, optional Gemini assistant and Resend email delivery. White-first monochrome design, animated black particles, lightweight perspective-projected 3D geometry, terminal, project case studies, recruiter mode, owner-provided resume PDF and GitHub activity. Dark theme remains optional.

## Run immediately (no npm packages required)
Requires Node.js 22.12+. The ZIP includes a prebuilt offline React distribution.

```sh
npm run build:offline
npm start
```

Open http://localhost:4173. The FAQ and portfolio work without any credentials. The contact form explicitly reports unavailable delivery until configured. GitHub activity requires internet access.

## Standard React development

```sh
npm install
npm run dev
npm run check
npm test
npm run build
npm start
```

The Vite dev server includes API middleware. `npm start` serves the built `dist` and both API routes. The standard Vite build uses npm dependencies; the offline build uses the React runtime already bundled in V4.1. Do not commit secrets. After dependency installation, commit the generated lockfile and replace CI's `npm install` with `npm ci`.

## Enable integrations
Copy `.env.example` to `.env` and set values locally, or set environment variables in your hosting dashboard. `GEMINI_API_KEY` and `GEMINI_MODEL` enable the optional generative assistant; select a model supporting generateContent in your account. Otherwise the assistant uses the curated FAQ. `RESEND_API_KEY`, `CONTACT_FROM` (verified sender) and `CONTACT_TO` (your approved private inbox) enable actual email delivery. `SITE_URL` should be your exact production origin, not a placeholder; leave unset for local development. Never put secrets in VITE_ variables or Git. The app has no database: messages are passed to the configured delivery provider. AI answers can be inaccurate; the prompt contains only public facts. Basic per-instance in-memory rate limiting and a honeypot are implemented; add distributed rate limiting/CAPTCHA before accepting substantial public traffic.

## Deploy to Vercel
Create a GitHub repository, push this project, then import the repository in Vercel. Framework preset: Vite. Build: `npm run build:offline`. Output: `dist`. Node API functions in `api/` handle `/api/contact` and `/api/assistant`. Configure the variables above, redeploy, test the actual integrations, then attach your custom domain if desired. No domain is registered or deployed by this package. Add your real canonical URL, Open Graph image URL and sitemap after choosing a domain.

## Edit before publishing
- `src/profile.js`: profile, projects, links and skill data.
- `src/main.js`: presentation, timeline, credentials and navigation.
- `src/style.css`: visual system and animation.
- `public/Mallikarjun_Resume.pdf`: exact owner-uploaded resume, unchanged. It includes personal contact details, which become publicly accessible on deployment. Replace this file with your updated PDF using the same name, rebuild, and redeploy. Both View resume and Download resume use this path.
- Project cards use conceptual architecture illustrations, not fabricated screenshots. COPE.AI is in development; ElyraOps simulates actions; FlowRelay's health link does not grant admin access.
- `public/privacy.html`: update to reflect your actual provider setup and retention policy.

## Verification
`npm run check`, six Node tests and `npm run build:offline` passed. Actual local HTTP requests verified index, resume PDF, FAQ and honest unconfigured contact response. Provider success paths were mocked; no real messages or model calls were made. Vite installation/build and public deployment could not be verified in the network-restricted environment. No Lighthouse or frame-rate claims are made.

Provider docs: https://ai.google.dev/gemini-api/docs ; https://resend.com/docs/api-reference/emails/send-email

Browser UI checks also passed for desktop/mobile rendering, project filters and dialogs, theme switching, recruiter mode, assistant answers, contact status and GitHub activity. Browser API responses were injected from actual local HTTP results or mocks because Chromium's network navigation was restricted. The download URL and actual PDF HTTP response were checked separately.

## V6 reliability release
- Terminal clear clears all output; project case studies include their available source, documentation and live links.
- GitHub activity includes a direct profile link and recoverable retry/refresh states.
- Failed contact submissions preserve the form and offer Copy message and LinkedIn alternatives. A provider's success response must explicitly contain `ok: true` before the form is cleared.
- Recruiter mode returns to the top, closes the mobile menu and resets filters.
- The Vercel configuration uses the tested offline build. The standard Vite build remains available for development.

### Repeatable verification
```sh
npm run check
npm test
npm run build:offline
```
Optional browser suite: install Python Playwright (`python3 -m pip install playwright` in a virtual environment), install Chromium with `python3 -m playwright install chromium`, and set `CHROMIUM_PATH` to the actual Chromium executable (or use an existing Chrome installation). Run `python3 tests/browser_smoke.py` for normal local browser navigation. On a restricted sandbox, use `--bridge`, which renders the bundled HTML and forwards API requests to the local server; GitHub and the successful contact response are mocked in both modes. The copy button is tested with a mocked clipboard. Live external links, email delivery, generative AI, standard Vite build and actual hosted deployment still require real-world verification. No claim of universal bug-free operation is made.

### Deployment checklist
1. Review the included resume (including phone and email) and project claims; choose the production domain.
2. Push to your repository, import into Vercel, use `npm run build:offline` and output directory `dist`.
3. Set the server-only environment variables as needed, including the exact deployed SITE_URL. Redeploy.
4. Open the hosted website on desktop/mobile. Check links, actual PDF download, contact delivery to your inbox, and AI responses. Review provider logs if anything fails.

## Updating your resume (V6.1)

Edit your resume in your preferred editor, export to PDF, and replace `public/Mallikarjun_Resume.pdf`. From the project folder run `npm run build:offline` and `npm start` (stop any existing server with Ctrl+C first). For an already deployed website, commit the replacement PDF and redeploy. No React changes are needed. The PDF is not editable by site visitors. Portfolio profile text is separate and can be updated in `src/profile.js` and `src/main.js`.

## V6.2 — Edit Resume
The website uses your exact PDF and displays View Resume and Download Resume. The Edit Resume link is shown only on localhost/127.0.0.1. To enable saving, copy `.env.example` to `.env` if needed, set `RESUME_ADMIN_PASSWORD` to a unique password at least 12 characters long, then restart `npm start`. Go to Edit Resume, enter the password, choose a PDF (max 5 MB), and click Save Resume. The local Node server replaces the source PDF and the built copy; no rebuild is needed for the running local server. The PDF is checked for basic PDF signature/end marker, not sanitized. Use trusted files only. Vercel does not expose the editor route; to publish a change, commit the updated `public/Mallikarjun_Resume.pdf` and redeploy. The password is not embedded in frontend code. Keep .env private. Your exact uploaded PDF contains contact details.
