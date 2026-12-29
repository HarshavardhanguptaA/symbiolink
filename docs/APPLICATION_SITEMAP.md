# Application navigation

Keep / for landing and /onboarding for setup. /app is the shell. Preserve current waste_id and demand_id links to detail. Carry both when changing tabs. Future links should add an authorized decision ID for replay. Tabs and new paths below are design targets. Do not register empty screens.

## Overview

- Dashboard — `/app`

## My Industry

- Industry Profile — `/app/profile`
- Products and Processes — `/app/products`
- Raw Materials — `/app/materials`
- Waste Streams — `/app/waste`
- Material Demands — `/app/materials?tab=demands`
- Manufacturing Capabilities — `/app/profile?tab=capabilities`

## Intelligence

- AI Recommendations — `/app/opportunities`
- Internal Recovery — `/app/opportunities?mode=internal`
- Industrial Symbiosis — `/app/opportunities?mode=external`
- Decision Detail — `/app/recommendation`
- Transformation Explorer — `/app/transformations`

## Knowledge

- Material Library — `/app/library`
- Manufacturing Process Library — `/app/library?tab=processes`
- Industry data — `/app/industry-data`
- Research and Evidence — `/app/evidence`
- Paper review — `/app/scientific-evidence/review`

## Management

- Saved Recommendations — `/app/saved`
- Validation and Feedback — `/app/recommendation?tab=validation`
- Impact and Analytics — `/app/impact`
- Settings — `/app/settings`

Keep detail contextual, with a return link preserving results and filters. See [specifications](PAGE_SPECIFICATIONS.md).

## Implemented navigation and opening behavior

The public Menu opens a modal index. Platform, How it works and About close the menu and jump to their home sections. Material library opens /app/library in the same tab. Get started opens /onboarding. Open workspace opens /app.

| Workspace group | Destinations and behavior |
|---|---|
| Overview | Dashboard summarizes local profile coverage and links to the next task. |
| My industry | Profile, products/processes, raw materials and waste streams open editable inventories. Material demands opens /app/demands and links to the existing editor. |
| Intelligence | Recommendations opens the stream and receiver index. Internal recovery filters it with ?mode=internal. Industrial symbiosis uses ?mode=external. Stream and receiver actions open detail with waste and demand IDs. |
| Knowledge | Material library opens a searchable gallery and shareable detail URLs. Scientific evidence opens a list. Inspect study opens a drawer. Escape returns to the filtered list. |
| Management | Settings manages local profile state. Receiver review stays with the selected opportunity. |

First visit: home → seven-step profile → dashboard → select a waste stream → choose internal or external recovery → inspect evidence and limitations → engineering review. Returning users can open the dashboard directly. Browser Back retraces route selections.
