/**
 * 301 redirects for the retired legacy websites (southwestplastics.com,
 * redco1.com, veronarubberworks.com), used by next.config.ts.
 *
 * The data is generated: edit docs/legacy-redirects/ or the overrides in
 * scripts/build-legacy-redirects.py and re-run it, don't edit the JSON. Every
 * rule only fires when the request's Host is that legacy domain (apex or
 * www), so nothing here touches syncmfg.com. They take effect once a legacy
 * domain is added to the Vercel project and its DNS points here.
 */
import data from "../content/legacy-redirects.json";

type LegacyRedirect = {
  source: string;
  destination: string;
  statusCode: 301;
  has: { type: "host"; value: string }[];
};

export function legacyRedirects(): LegacyRedirect[] {
  const host = new Map(data.domains.map((d) => [d.domain, d.host]));
  const onHost = (domain: string) => [
    { type: "host" as const, value: host.get(domain)! },
  ];
  return [
    ...data.rules.map((r) => ({
      source: r.source,
      destination: r.destination,
      statusCode: 301 as const,
      has: onHost(r.domain),
    })),
    // Anything without its own row goes to the homepage. Must stay last.
    ...data.domains.map((d) => ({
      source: "/:path*",
      destination: data.catchAll,
      statusCode: 301 as const,
      has: onHost(d.domain),
    })),
  ];
}
