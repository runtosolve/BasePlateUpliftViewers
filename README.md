# BasePlateUpliftViewers

Interactive viewers of base plate uplift analyses on a slab on grade (LDPM concrete, solid-element plate, column and anchors, steel-concrete contact), served by GitHub Pages at https://runtosolve.github.io/BasePlateUpliftViewers/.

Each viewer is a ShowMeFEA.jl / Bonito.jl export split into a small `index.html` and gzipped chunks of the recorded session under `data/`, so that every file stays under GitHub's 100 MB limit. The page fetches and inflates the chunks in the browser (DecompressionStream), then hands them to Bonito exactly as the single-file export would.
