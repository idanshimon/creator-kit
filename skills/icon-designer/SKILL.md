---
name: icon-designer
description: Draw original SVG icons and proof them at interface sizes.
---

# Icon designer

Use for custom interface icons, blog category marks, toolbar actions and status indicators. For illustrations, emoji or brand logos, use a different brief. The default here is quiet editorial linework: transparent canvas, one ink, no gradients, gloss, mascots, tile backgrounds or sparkle decoration. If an icon adds nothing beside a headline, omit it.

## Design from meaning, not from a library search

1. Write the noun or verb and the surface. A topic names a shelf; an action predicts a click; a status describes what already happened. A rising arrow cannot reliably distinguish “economics”, “open externally” and “performance improved”. Give each a different silhouette. Retain the text for unfamiliar concepts.
2. Choose a family contract before drawing. The bundled **Pressline** starts with a 24-unit viewBox, 2-unit centered stroke, round joins and caps. The 2–22 centerline bounds leave at least one unit of clear canvas after stroke expansion. Use a single dominant gesture. Start with one secondary detail; remove it if the glyph survives without it.
3. Draw original geometry. For a cost crossover, draw two rates with opposing slopes; don't decorate a coin with a currency letter. For a packet buffer, show an open tray with queued marks rather than putting a generic chip inside a badge. Avoid tracing named library icons. Familiar conventions are helpful for actions like Back; novelty is not the goal there.
4. Check optically. Compare a box-like ledger with a sparse signal line beside the same text. If the ledger looks heavier, open its interior rather than thinning one icon. Let adjacent curves meet on the same tangent; use fewer control points. Keep straight stroke edges on pixel boundaries at the primary size when possible. A diagonal **should** have partially covered pixels. Don't add blur, `crispEdges`, or `image-rendering: pixelated`. Render vector at final size; no SVG setting guarantees identical anti-aliasing across displays.

## Build a family

Copy [the editable paths](../../examples/icons/pressline.json) into your project. Each row has a lowercase filename-safe `name`, a `category`, a human `label`, and a `path`. Use explicit absolute `M L H V Q C Z`, whitespace-separated commands and numbers, no implicit repeated command, coordinates from 2 to 22. Start with `M`. Use another `M` for a disconnected detail. Example: `M 3 17 L 20 6 M 3 10 L 20 15 M 4 21 H 20` is a break-even symbol. Add a row for a new metaphor or a new category; no Python edit is needed.

```sh
python3 creator.py icons build --input examples/icons/pressline.json --output productions/pressline
```

Open `productions/pressline/index.html` offline. Every name links to its standalone SVG. Inline the SVG when it should inherit surrounding `color`; a separate `<img>` does not inherit the parent's ink. Next to a visible label, use `aria-hidden="true"` on inline SVG or `alt=""` on an image. For icon-only actions use a real button with its own accessible action name, keyboard focus and a generous hit target (44 px is a good default). Never rely on color alone for status.

## Proof before shipping

Compare each mark at 16, 20, 24 and 32 px in both inks, then check it in the actual button or text row. At 16 px check that openings remain open, features don't fuse and similar actions remain distinguishable. At 32 px look for kinks and unbalanced whitespace. If a detailed icon fails small, simplify or author a separately named small master. Do not claim that a single scaled path is optically tuned at every size. Read the [design references](references/design-systems.md) before extending the family.
