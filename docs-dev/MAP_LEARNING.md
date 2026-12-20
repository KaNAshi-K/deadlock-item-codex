# Interactive map and Learning Center

Both modules are static local previews in the integrated navigation; `docs/` remains unchanged.

The map's geometry, category names, marker labels, descriptions and coordinates are fictional. They do not describe the current game. Users can drag to pan, use buttons to pan, zoom or reset, filter markers, and select marker details using either an accessible SVG marker or a standard list button. Keyboard controls and the list provide alternatives to pointer interaction. No external map assets are loaded. Actual geometry, marker positions, names, patch applicability and artwork permissions require independent qualification before real data can be used.

The Learning Center searches locally authored topic summaries and category filters. Labels distinguish verified **application behavior** from editorial guidance and illustrative examples; they do not assert independently verified gameplay mechanics. Gameplay fundamentals direct users to current in-client learning material rather than inventing game rules. Tool links use the integrated navigation, while standalone pages link back to the same static shell. Existing item data and previous guide content retain their documented rights and accuracy limitations.

Run `node tests/map_learning.test.cjs` for pure map and search logic, and `node tests/integrated_browser.test.cjs` with the repository served over HTTP for pointer, keyboard, filtering, search, navigation and responsive checks. The integrated browser tests run in the branch-specific Linux workflow. No backend or external data service is required.
