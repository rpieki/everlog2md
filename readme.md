# everlog2md
everlog2md is a small Python tool that converts an Everlog `.json` backup into individual Markdown files compatible with Cozy Journal.

*If you have a problem or a suggestion, feel free to open an issue on GitHub.*

- Preserves title, date and coordinates.
- Does not export images, location names or comments.
- **Important:** Use Open Existing Cozy Journal to open the exported journal folder. Importing the files through Cozy’s Markdown importer seems to remove coordinates and truncate filenames.

**Example Output**
```
---
title: December 17, 2026 Finished everlog2md
date: 2026-12-17
coords: [-48.876667000000000, -123.393333000000000]
---

Today I finished implementing everlog2md to migrate my Everlog entries to Cozy Journal.

```

### Requirements
- macOS (tested with macOS 15 Sequoia)
- Python (tested with Python 3.15, uses only the Python standard library)
- Everlog `.json` backup (tested with Everlog version 3.0.2)

### Usage
Open a terminal and navigate to the project folder. Execute the script:

```
python3 everlog2md.py
```

Select your Everlog `.json` backup. The converted Markdown files are saved in an `output` folder next to the script, organized by journal.

