# Design brief: the line-up (22 Dec 2026)

Chosen by Wei Ming from three rendered drafts: **A, the light line-up**. Biggest complaint about the previous version: "looks plain and cheap".

## The prompt
Act as the lead product designer and front-end engineer for storagesystem.com.my. Rebuild how a buyer meets the catalogue, in this order:

1. **What do you sell?** Homepage. One picture shows the range side by side. Then one large tile per range.
2. **Which kind do I need?** Range page (for example Workbenches). One card per type, each with a large photo, one plain sentence that says who it is for, and one or two facts that separate it from its neighbours.
3. **Which one exactly?** Type page (for example Heavy Duty). Fewer, larger product cards named by what differs: drawers, cabinet, width.
4. **Will it fit, and how much?** Product page. Choose options, see the price, WhatsApp. Full specification below.

Never show a lower level before the visitor asks for it. Nothing is deleted: detail moves down or folds.

## Decisions
- Light only. White page, cool grey stage under products. Dark was rejected: white products lose their edges.
- Photos do the selling. Trimmed to the product so it fills the tile, standing on a floor line with a soft shadow, never floating small in a square.
- One typeface, Geist. Display sizes go up to 76px on desktop, tight tracking; body 17px. Chinese uses system fonts with normal tracking.
- Black is the action colour. The main button is always WhatsApp, with the product already named in the message. The quote list is second. Red stays in the logo.
- No starting prices on range and type cards. Prices appear on product pages, and in the size and price tables that visitors open themselves.
- Page names lose nothing: "Industrial Workbenches — Malaysia Distributor" shows as a large name with the place in small grey type.
- Language card appears only when the browser language differs from the page.

## Do not
Change titles, URLs, descriptions or structured data. Invent loads, sizes or uses: every fact comes from the existing product data. Use beige, serif display type, typewriter capitals, numbered chapters, pill rows, red everywhere, slogans, fake badges.

## Done means
Same titles, canonicals, hreflang and JSON-LD as before; every old link still on the page; no sideways scroll from 320 to 1920px; text contrast 4.5:1; keyboard and reduced motion work; English, Malay and Chinese match.
