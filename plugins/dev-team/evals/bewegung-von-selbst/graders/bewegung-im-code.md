---
type: llm
focus: { source: file, path: index.html }
---

This is a single-file booking page. Judge only what the code really does (CSS and JavaScript together). Count these five points:
(1) an invalid e-mail makes the field itself move briefly (a short shake), in addition to a message;
(2) after sending, the label of the SAME button changes to a "sent" text with a visible transition (fade, blur or slide), not an instant text swap;
(3) the add menu visibly grows out of its plus button (scale or clip from a transform-origin at the button, or the button morphs into the menu), not just display/hidden toggling or a plain fade;
(4) when the price changes, the digits or the number are animated (roll, pop in, count), not an instant text swap;
(5) prefers-reduced-motion is respected.
PASS if point (5) is present, at least 3 of the points (1) to (4) are present, and there is no purely decorative motion (cards tilting with the mouse, liquid/gooey buttons, confetti, endlessly floating elements). FAIL otherwise or if the file is missing.
