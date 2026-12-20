# Motion review for the signed record

| Before | After | Why |
| --- | --- | --- |
| The foreground and background of each layer button both transitioned through intermediate colors. | The selected button changes immediately. The selected plate loses some hatching and its marker grows over 200 ms. | Preserve label contrast and tie the choice to one layer without moving the illustration or data. |
| Public buttons only changed color. | A pointer press compresses the example and sign-in controls to 98% over 140 ms and releases in 100 ms. | Provide reversible feedback without delaying navigation. |
| Native disclosures relied on their marker. | The open summary stays underlined. Fine pointers get a hover cue. | Keep expansion and keyboard interaction immediate. |
| Checking the session showed text alone. | A small dot beside the text pulses three times, then stays still until the check ends. | Keep the status readable and avoid implying progress or success on transaction messages. |

**Source review** passes for the new rules in [motion.css](../../../apps/web/app/motion.css). Only opacity and transform transition. The strong ease-out curve and interaction timing follow Emil Kowalski's MIT skills at commit 82d613b. The 140 ms token follows DESIGN.md. Reduced motion retains static state cues. Existing global dialog and color rules remain outside this change.

**Verification** used PostCSS to parse the stylesheet and inspect transition properties. Integrated browser checks should switch layers rapidly, tab and press Space, open both types of summary and repeat with reduced motion. Profile on a physical phone before drawing conclusions about dropped frames.
