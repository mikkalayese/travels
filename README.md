# Our nomad map

A travel site: a world map with a magnet for each country, stamps for each city, and stories.
Built with [Astro](https://astro.build), hosted on Cloudflare Workers, edited at `/admin/` with [Sveltia CMS](https://sveltiacms.app).

## Add or change content

Open `/admin/` on the site and sign in with GitHub. Each save goes to the `main` branch, and Cloudflare rebuilds the site.

- **Stories** belong to a city. A story stays hidden while Draft is on.
- **Cities** hold the stamp photo, the years and the gallery. A city with no photo gets a poster stamp made from its country's magnet.
- **Countries** hold the magnet position and an introduction. A new country also needs `public/magnets/<id>.webp` and `public/stickers/<id>.webp`.
- Turn off **Show** to hide a city or country, for example while you are still there.

The editor shrinks photos, converts them to WebP and removes hidden data such as GPS. Add photos through the editor, not by uploading originals to R2.

## Run it on a computer

    npm install
    npm run dev

`npm run build` writes the site to `dist/`.

## Settings

- `SITE_URL`: build variable with the public address, used for Google and share links.
- `public/admin/config.yml`: the editor's fields, and the R2 bucket for photos.
- `artwork/`: scripts that made the magnets, stickers and map.
