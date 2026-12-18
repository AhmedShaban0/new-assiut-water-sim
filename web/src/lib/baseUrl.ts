/**
 * Resolve a public/data/geo/tile/worker asset path against Vite's configured `base`
 * (`/` locally, `/new-assiut-water-sim/` on GitHub Pages).
 */
export function assetUrl(relPath: string): string {
  const base = import.meta.env.BASE_URL || '/';
  const cleanBase = base.endsWith('/') ? base : `${base}/`;
  const cleanPath = relPath.replace(/^\/+/, '');
  return `${cleanBase}${cleanPath}`;
}
