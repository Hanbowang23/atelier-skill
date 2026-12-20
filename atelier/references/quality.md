# Check the finished work

Open the delivered file and inspect it in the intended medium. Identify important details left unchecked. Fix confirmed errors and retest under the same conditions.

- Check facts, units, values, sources, actual fonts, fallbacks, line breaks across languages, missing glyphs, clipping and readability. For commercial work, review asset rights, production specifications and export settings.
- Verify apparent collisions, covered text and intercepted clicks in context. Intentional overprinting, tight spacing and empty space can be part of the design.
- Exercise keyboard and touch input, focus, error recovery, contrast and cues beyond color. Try normal and narrow widths, long copy, large numbers and 200% text zoom where supported. Preserve essential information and legibility.

## Optional layout checks

On an authorized test page, call `inspect(page)` from `scripts/layout_check.py` using synchronous Python Playwright. Node numbers follow DOM order. Actual font and some occlusion checks require Chromium. Manually review any unverified results in other engines.

Use `data-font` to list allowed families separated by a vertical bar. Without a declared expectation, the tool cannot confirm the intended font. Check `review-overlap` for possible glyph collisions, `review-cover` for visual obstructions and `review-hit-target` for intercepted input.

The probe estimates ink bounds for simple single-line Latin text and uses line boxes for more complex text. Its sampling can miss small obstructions. It cannot inspect every glyph, pseudo-element, canvas, frame or shadow tree. Check transparent overlays and inspect the rendered result even if the tool is silent.

## Optional linear chart checks

Run `python3 scripts/chart_check.py spec.json`. Take source values independently. Measure two real ticks and each point and label from the rendered chart, using consistent units. Do not substitute expected coordinates for measured ones. Choose `pixelTolerance` and `labelTolerance` in advance based on plotting precision. Label tolerance defaults to zero. Check units, dates, curves and nonlinear scales separately.

```json
{"ticks":[[0,300],[10,100]],"pixelTolerance":1,"source":{"p":5},"measured":{"p":{"position":200,"label":5}}}
```
