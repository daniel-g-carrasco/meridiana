<a id="verifiche"></a>
# Checks

**First ask which object raised the row.** A critical voltage on one input, a module outside its area and an estimate still in use call for different actions. Start at the row, identify the object and return to it after editing. Once the issue is resolved, look for a change in status, description or presence in the updated view.

<a id="aprire"></a>
## Finding the panel

By default **Checks** opens in **Plant**. In the other phases, use Panels or `Ctrl+J`. When you close it manually, the choice applies to the current phase. For example, open it in Production and leave it closed in Consumption. Switch twice between phases, then reopen with the same profile to check the preference.

With the panel closed, press a count on the status bar. This opens the first item at that level. Starting instead from a mark on the object in plan or 3D takes you to a check for that object. At a distance a single mark may represent several issues. Zoom in to separate them. Opening from a mark is temporary and leaves you in the current phase.

In Plant press the coloured mark on the inverter, input or diagram. Clicking the rest of the card can select or expand it. For an input, verify both inverter and MPPT number on the row. Two identical units often have the same input number.

<a id="i-segni"></a>
## The symbols

A red **barred circle** flags an issue to fix, a yellow **triangle** a warning, a blue **i** information and a green **tick** a passed check. Shape distinguishes the levels even in greyscale. Match the mark in the view to the one in the tree and table.

Each row gives the check, object and reference. One click reveals the reason and available action. Double-click to reach the object or page. Hover or select to see the eye and **Fix…** where available. Use `Ctrl+Shift+M` to focus the table and move with the arrow keys.

The count inside the panel filters that level. Press it again to recover hidden rows. Click a heading to sort, then again to reverse. Without manual sorting, rows for the selection come first. Changing selection can therefore move the row you were following. Record the object identity before switching.

<a id="da-correggere"></a>
## To fix

**Test on a copy.** Take a laid sub-field and a manually drawn string. Remove an intermediate module, then check the route, connected module count and input marks. Search for the original change before resizing the inverter. Use **Undo** to recover the module, inspect its connection and repeat in a variant to retain both configurations.

Use `Ctrl+.` on the selected item only after reading the proposed effect. Some items take you to the relevant control. Others offer a direct change. If the correct value depends on site knowledge, stop and request the input instead of accepting a plausible number.

<a id="da-controllare"></a>
## To check

A yellow input can reflect missing product information. If the MPPT range is missing, verify the full product code and revision. Compare operating conditions with the corresponding documentation, enter the verified value in the editable record and confirm the project uses that record. A blank field differs from a zero.

For local shade, relate the message to the drawing. Identify the object casting the shadow, read its base elevation, observe when the shadow crosses the row and compare another layout using the same geometry. Record why you accept or reject the loss.

<a id="da-sapere"></a>
## To know

Before issuing, open **Report**. This phase also identifies values left at their defaults. Show informational items, sort by object and separate stated assumptions from inputs still to be requested. Return to the source page to replace an estimate. Then compare the wording in the regenerated PDF.

<a id="superate"></a>
## Passed

Press the tick inside the panel to see initially hidden passed checks. Inspect the objects and conditions covered by each row. A pass refers to the current calculation inputs. After changing a product, placement, temperature extremes or circuit, update results before relying on it again.

<a id="fonte"></a>
## Source

Open the detail and distinguish a rule reference, a product input, a modelling choice and a software notice. Record object, value used, comparison, source and decision. Use the text menu to copy a row with detail. **Copy the notes for the report** retrieves rule paragraphs and their references.

**Before closing.** Restore all levels, check the regulatory profile and return to the design views for outstanding questions. If you request support, give the version, phase, steps and a reproducible example with fictional data. Keep real names and addresses out of screenshots.
