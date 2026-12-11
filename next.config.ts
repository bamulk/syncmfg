import type { NextConfig } from "next";
import { legacyRedirects } from "./src/lib/legacy-redirects";

const nextConfig: NextConfig = {
  images: {
    // Hero photos carry a ?v=<hash> cache-buster (see src/lib/heroes.ts);
    // local images with a query string must be allowed explicitly.
    localPatterns: [{ pathname: "/**" }],
  },
  // Next's built-in "remove the trailing slash" redirect runs before every
  // redirect below, which would send a legacy URL such as
  // veronarubberworks.com/about-us/ through an extra 308 hop on the old
  // domain. It is switched off and the identical rule is re-added as the last
  // redirect, so the legacy rules answer in one hop and syncmfg.com behaves
  // exactly as before (/about/ → 308 → /about).
  skipTrailingSlashRedirect: true,
  async redirects() {
    return [
      ...legacyRedirects(),
      { source: "/:path+/", destination: "/:path+", permanent: true },
    ];
  },
};

export default nextConfig;
