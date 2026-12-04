# Charts: which type, and how it should look

Pick the chart from the shape of the data, not from habit. Every type below is one JSON spec and one command; keys are in the docstrings of `scripts/bar_chart.py` and `scripts/chart.py`.

| Data shape | Chart | Script and key |
|---|---|---|
| One value per entity, one or more metrics | Bars, small multiples (one panel per metric) | `bar_chart.py` |
| Same metric under two conditions (API vs app, with vs without a safeguard, raw vs adjusted) | Paired bars: solid = first condition, hatched or light = second | `chart.py`, `"type": "bars"`, `"conditions"` |
| Signed values around a neutral point (bias, change vs baseline, −3 to +3 ratings) | Diverging bars from 0, labels with a sign (`+0.20`) | `"type": "bars"`, `"signed": true`, `"ref_line": {"value": 0}` |
| Value at increasing budgets where each includes the last (success at k = 1, 10, 15 tries) | Overlapping bars, darkest = smallest budget | `"type": "stacked"`, `"mode": "overlap"` |
| Parts that add up to a whole (correct / incorrect / abstained) | Stacked bars | `"type": "stacked"`, `"mode": "stack"` |
| Many categories with long names, or a ranking | Horizontal bars, sorted | `"type": "hbar"`, `"sort": "desc"` |
| A subset of each total (all requests vs requests that cite a reason) | Horizontal bars: grey total, dark subset over it | `"type": "hbar"`, `"overlay"` |
| Score against cost, tokens or latency at several settings | Line per entity, log x axis, a label on each point (Low, Med, High, Max) | `"type": "line"`, `"x_log": true`, `"labels"` |
| A curve with uncertainty (pass rate over time budget) | Line with a shaded 95% band; dashed line for a second configuration | `"type": "line"`, `"lo"`/`"hi"`, `"dash": true` |
| A rate tracked over training or over time | Line small multiples, markers and error bars | `"type": "line"`, `"markers": true`, `"err"` |
| A target, threshold or neutral value matters | Dashed reference line with a short label | `"ref_line": {"value": 4, "label": "Neutral"}` |

## Rules every chart follows

- **Title**: a short noun phrase centred above the chart ("Attack success by number of attempts"). The takeaway goes in the caption's bold lead, not in the title.
- **Legend**: one row, centred under the title. Entities keep the report's fixed colour order. Conditions and layers are shown in grey (solid, hatched, light), so they never compete with entity colours.
- **Panels**: give each panel a small grey subtitle naming its metric. Panels can have their own y range when the metrics differ in scale; say so in the caption ("Each panel has its own vertical scale").
- **Axis labels** carry the unit and the direction: "Score (%, ↑ better)", "Rate (%, ↓ better)".
- **Value labels** on every bar, and on line points only when there are 6 or fewer per line. Error bars only when the data has uncertainty; the caption says what they are ("95% CI").
- **Truncated axes**: if the y axis does not start at 0, set `"y_break": true` and say so in the caption, so small gaps don't look large.
- **Log scales** only for cost, tokens, latency or other values that span more than a factor of 10; put "(log scale)" in the axis label.
- **Grey for outsiders**: competitors or reference models that aren't part of the comparison can use `#7f8a96` and lighter tints, so the entities being evaluated stand out.

## Before pasting a chart

Render the report and look at the chart page at 100 dpi. Check that no label overlaps a bar, line or another label, that the legend matches the colours, and that every number matches the source table. If two point labels collide, drop the less important one or move the chart to a wider panel (`"columns": 1`).
