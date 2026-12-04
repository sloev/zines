# GitHub Pages

This folder is the repository's GitHub Pages site. It only forwards visitors to
<https://supernihil.party/zines>, where the zines are published. `index.html` and `404.html`
are the same redirect, so any path on the Pages site lands there too; `.nojekyll` makes
GitHub serve the files as they are.

To switch it on: repository Settings → Pages → Build and deployment → Deploy from a branch →
`master` (or the branch you publish from), folder `/docs`.
