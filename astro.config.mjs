// The site is built by scripts/build.mjs (npm run build), which writes its own Astro config for each section.
import { defineConfig } from 'astro/config';
export default defineConfig({ site: 'https://www.alevelclassicstutor.com', trailingSlash: 'always' });
