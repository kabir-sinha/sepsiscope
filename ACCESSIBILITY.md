# Accessibility

The SepsiScope demo aims to meet [WCAG 2.2](https://www.w3.org/TR/WCAG22/) level AA. This
page lists what is checked and how the demo can be used without a mouse. It is not a formal
conformance audit.

## Colour contrast (checked automatically)
`scripts/contrast_check.py` reads the demo's colour tokens from `web/src/index.css` in both
themes (light and "ICU monitor" dark) and checks:

- every text colour pair against **4.5:1** (SC 1.4.3, contrast minimum);
- every chart line and interface component pair (buttons, focus ring, selected card)
  against **3:1** (SC 1.4.11, non-text contrast).

All 56 pairs pass. Run it yourself (exit code 1 on any failure):

```bash
uv run python scripts/contrast_check.py
```

Charts do not rely on colour alone: lines are also told apart by dashes and labels, alert
hours are marked with dots, and every chart has a **Show as table** button with the same
numbers as a data table.

## Keyboard controls

| Where | Keys |
|---|---|
| Section tabs | <kbd>←</kbd> / <kbd>→</kbd> move between tabs; <kbd>Tab</kbd> moves on to the controls in the panel |
| Patient replay | <kbd>Space</kbd> play / pause; <kbd>←</kbd> / <kbd>→</kbd> one hour back / forward (ignored while typing in a control) |
| Alert dots on the risk chart | <kbd>Tab</kbd> reaches each alert dot; <kbd>Enter</kbd> selects that hour |
| Everything else | Standard <kbd>Tab</kbd> / <kbd>Shift</kbd>+<kbd>Tab</kbd> and <kbd>Enter</kbd> / <kbd>Space</kbd> on buttons and form controls |

The buttons announce their shortcuts with `aria-keyshortcuts`, the tabs follow the WAI-ARIA
tabs pattern, every focused element shows a visible focus ring, and animations are reduced
when the system asks for reduced motion (`prefers-reduced-motion`).

## Reporting an accessibility issue
Open an issue with the **Bug report** form and choose the area **Accessibility**. Describe
the page or control, what you expected, and the browser and assistive technology you use
(for example a screen reader or keyboard only). Please do not include personal information.
