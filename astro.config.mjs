import { defineConfig } from 'astro/config';

// When the site gets its own domain, set SITE_URL in the Cloudflare build settings.
export default defineConfig({
  site: process.env.SITE_URL || 'https://travels.mikkadeniss.workers.dev',
  trailingSlash: 'always',
  build: { format: 'directory' },
});
