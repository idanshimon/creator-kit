# What to borrow from established icon systems

Borrow design decisions, not paths. Pressline is original SVG geometry, not a conversion of a third-party library. No fonts or icon packages are downloaded by the builder.

- [Lucide — design language](https://lucide.dev/guide/design/icon-design-guide): 24-unit canvas, 2-unit centered strokes, round terminals, consistent spacing and optical rather than bounding-box centering. Use it as the measuring reference for a quiet stroke family.
- [IBM Carbon — usage](https://carbondesignsystem.com/elements/icons/usage/): size the glyph relative to type and size the hit area separately. The principle worth copying is the distinction between a small reading icon and an easily tapped control.
- [Google Material Symbols — axes](https://developers.google.com/fonts/docs/material_symbols): weight, grade, fill and optical size solve different problems. A larger glyph is not the same thing as a small-size redraw; preserve counters and simplify intersections before reaching for bold.
- [Heroicons — catalog](https://heroicons.com/): compare how verbs such as leaving a page, returning and downloading are separated by trajectory and destination. Use familiar directions for navigation; reserve more original metaphors for subjects.
- [Font Awesome — families and styles](https://docs.fontawesome.com/web/dig-deeper/styles): subject, family and style are separate axes. A solid pictogram can be right for a dense status indicator; that doesn't mean mixing solid, thin and duotone inside a single toolbar.
- [MDN — SVG shape-rendering](https://developer.mozilla.org/en-US/docs/Web/SVG/Reference/Attribute/shape-rendering): this attribute is a hint, not an anti-alias switch. Leave the default for curves and diagonals. A blurred raster enlargement is not a proof of vector quality.

**Taxonomy for expansion:** topics (engineering/computing/economics), editorial objects (note/spread), navigation (return/open), status (pending/complete). For future requests add actions (copy/edit), media transport (play/seek), or data encoding (range/distribution) only when there is a concrete use. Compare sibling meanings in pairs: if both drawings could caption either label, revise one. Keep brands separate: use authorized marks with their own license and trademark terms rather than inventing a look-alike.
