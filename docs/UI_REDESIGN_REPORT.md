# UI redesign verification

## From first visit to decision review

The site now opens with a full-width material study, compact masthead and large editorial headline. The menu opens an index over the page. The original management editors are reached through a grouped workspace rail or a mobile selector. Five material family studies replace text-only discovery. Reviewers can open a study and dismiss it without losing the evidence list.

A new operator can load the demo industry, finish seven onboarding steps and land on the dashboard. From there they can edit materials and waste, review demand, open internal recovery or inspect an external opportunity. The receiver and waste detail retains the existing recommendation interface. Internal PP detail labels its static demonstration. External matches, study metadata and error states depend on the existing API.

## Verification record

| Check | Result |
| --- | --- |
| Browser routes | 13 routes at 375, 768, 1024, 1440 and 1920 CSS pixels. No horizontal page overflow or uncaught page exceptions. |
| Onboarding and management | Demo industry completed all seven steps. Edited and saved a material and a waste stream. Demand editor opened at step six. |
| Library and decisions | Filtered to HDPE and opened its family detail. Opened internal PP demo and external opportunity detail. An unsupported PET request returned HTTP 404. |
| Evidence and navigation | Opened a retrieved study, dismissed with Escape and used mobile navigation. Delayed HTTP 503 exercised loading, error and successful retry. |
| Backend | Health returned 200. Local API supplied 12 demo demand facilities and two evidence records during verification. Development guard returned 403 before mocked database access. |
| Local unit checks | Eleven schema and query-generator tests passed. |
| Frontend | Lint exited successfully with five warnings. TypeScript and Vite production build passed. |

## Screenshots

[Desktop home](screenshots/home-desktop.png) · [Desktop menu](screenshots/menu-desktop.png) · [Desktop workspace](screenshots/workspace-desktop.png) · [Mobile home](screenshots/home-mobile.png) · [Mobile workspace](screenshots/workspace-mobile.png)

## Scope and outstanding work

Changed the public home, app shell, sidebar, dashboard, onboarding and management views, opportunity and recommendation screens, settings and evidence. Added shared editorial components, demand and library views, local assets, and screenshot documentation. See DESIGN_SYSTEM.md for reusable patterns and APPLICATION_SITEMAP.md for destination behavior.

Testing covered keyboard dismissal, labelled selectors, mobile navigation, status messages and responsive layout. Full screen-reader, contrast, and WCAG conformance testing remain open. Lint flags fast refresh exports, a waste-draft mutation and synchronous state in the recommendation effect. A delayed evidence failure was injected in the browser. The no-match check verified the HTTP response. The scientific pipeline and quantitative recommendation accuracy were outside this redesign. Dataset review and receiver-specific engineering validation remain Phase 2 work. No backend or data model changes are included.

The Playwright setup also resolved an npm install to the user's home-level package tree. npm reported 15 packages added, 36 removed and 76 changed there. That environment change is outside the feature branch.
