# BasePlateUpliftViewers

Interactive viewers of base plate uplift analyses on a slab on grade (LDPM concrete, solid-element plate, column and anchors, steel-concrete contact), served by GitHub Pages at https://runtosolve.github.io/BasePlateUpliftViewers/.

Each viewer is a ShowMeFEA.jl / Bonito.jl export split into a small `index.html` and gzipped chunks of the recorded session under `data/`, so that every file stays under GitHub's 100 MB limit. The page fetches and inflates the chunks in the browser (DecompressionStream), then hands them to Bonito exactly as the single-file export would.

## Adding a viewer

```
python3 tools/split_viewer.py typeN.html typeN 16 "https://cdn.jsdelivr.net/gh/runtosolve/BasePlateUpliftViewers@main/typeN/"
```
then add a link on `index.html`, commit and push. The chunks are fetched in parallel from jsDelivr (a CDN mirror of
the repository, much faster than GitHub Pages on some networks) and from the page's own folder if that fails.
After the first push, replace `@main` in the page's CDN prefix with the full SHA of the commit that holds the chunks
(`sed -i '' "s|@main/typeN/|@$(git rev-parse HEAD)/typeN/|" typeN/index.html`) and push again: jsDelivr resolves a
branch name through a cache that can lag for hours and answers 404 for new files until then, while a commit is served at once.
