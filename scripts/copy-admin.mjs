// The blog editor is served from our own site, at the version pinned in package.json.
import { cpSync, existsSync } from 'node:fs';
const from = 'node_modules/@sveltia/cms/dist/', to = 'public/admin/';
cpSync(from + 'sveltia-cms.js', to + 'sveltia-cms.js');
if (existsSync(from + 'chunks')) cpSync(from + 'chunks', to + 'chunks', { recursive: true, filter: (f) => !f.endsWith('.map') });
