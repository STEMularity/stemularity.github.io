# Project: STEMularity

[Open the website](https://stemularity.github.io/) · [Browse the catalogue](https://stemularity.github.io/#page=list) · [Contribute a finding](https://github.com/gearashi/STEMularity/blob/main/CONTRIBUTING.md)

This repository publishes the reviewed website for Project: STEMularity. Search tools, examples, progress map proposals and reviews belong in the [contributor repository](https://github.com/gearashi/STEMularity).

The deployment workflow checks the release commit and Git tree before publishing. For each new edition, review the public files and update the pinned commit, tree, manifest checksum and file count together. The site contains [source credits](https://stemularity.github.io/sources.txt) and [license information](https://stemularity.github.io/licenses.txt).

## Reading maps in another language

Choose a language from the menu or above a progress map. The first selection downloads a language pack. The app translates on the reader’s device as they browse. The English original is available for comparison, including while an item is expanded. Check mathematical statements against the original. Copied prompts and data files keep their original text.

The site serves [Mozilla’s translation models](https://github.com/mozilla/translations) with the [Bergamot translator](https://github.com/browsermt/bergamot-translator). Both use the Mozilla Public License 2.0. The build verifies each model’s size and SHA-256 digest before publication. [The manifest](packs.json) lists the original paths under `https://firefox-settings-attachments.cdn.mozilla.net/`. The app never sends reading material to a translation service.
