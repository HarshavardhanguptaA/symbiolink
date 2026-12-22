# SymbioLink interface design

## Navigation and reading order

The public home introduces the platform, material families and method in a single reading sequence. Its Menu button opens a native modal index. Platform, How it works and About move to sections of the page. Material library, Get started and Open workspace open dedicated routes in the same tab. The workspace keeps navigation available across editors. A compact destination selector replaces the rail on small screens.

## Visual language

The forest rail (#243d2b), warm paper (#f5f3eb), ink (#20231f) and fine rules (#d7d9cc) frame the information. Condensed Barlow headings provide hierarchy above Manrope body text. System Georgia and Consolas provide fallbacks for editorial and technical accents. Local fonts use swap loading. Use imagery for material identification and atmosphere. Use text, units and provenance for engineering decisions.

## Components and layouts

PublicNavigation owns the index dialog. Wordmark returns home. Action links take users to a destination. PageHeader identifies the current section and task. MaterialCard links a family to a query-addressable library view. AppShell and Sidebar provide workspace navigation. Management screens retain their task-specific forms. Opportunity detail has its own URL, while a study opens in a dialog so closing it returns to the evidence list.

Gutters and section spacing scale with viewport width. Large photography leads on the public site, while narrower screens stack content and keep the workspace selector visible. Keyboard focus has a contrasting outline. Native dialogs support Escape and focus containment. Status and error text communicate fetch state independently of color.
