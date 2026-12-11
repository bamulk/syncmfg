import type { Metadata } from "next";
import { getHero } from "@/lib/heroes";
import { pageMetadata } from "@/lib/seo";
import Link from "next/link";
import { articlesIn, CATEGORIES } from "@/lib/technical";
import { ArrowIcon } from "@/components/Icons";
import { ArticleGrid } from "@/components/TechnicalCenter";
import { Container, CtaBand, PageHero, SectionHeading } from "@/components/ui";

// DRAFT: hub copy written for the build; the client's documents cover the
// articles only.
const INTRO =
  "Practical articles on process selection, materials, tooling, applications and quality standards for engineers specifying molded rubber and plastic components.";

export const metadata: Metadata = pageMetadata({
  title: "Technical Center",
  description: INTRO,
  path: "/technical-center",
});

/** Newest articles shown per topic; the topic page lists the rest. */
const PER_TOPIC = 3;

export default function TechnicalCenterPage() {
  // Every topic with articles, in navigation order (articlesIn is newest first).
  const topics = CATEGORIES.map((category) => ({
    category,
    items: articlesIn(category.slug),
  })).filter((t) => t.items.length > 0);

  return (
    <>
      <PageHero
        eyebrow="Technical Center"
        title="Engineering guidance for molded and compounded components"
        intro={INTRO}
        breadcrumb={[
          { label: "Home", href: "/" },
          { label: "Technical Center", href: "/technical-center" },
        ]}
        image={getHero("about")}
      />

      <section className="py-16 sm:py-20">
        <Container>
          <SectionHeading
            eyebrow="Browse by topic"
            title="Technical articles by topic"
          />
          <nav aria-label="Article topics" className="mt-8">
            <ul className="flex flex-wrap gap-2.5">
              {topics.map(({ category: c, items }) => (
                <li key={c.slug}>
                  <a
                    href={`#topic-${c.slug}`}
                    className="inline-flex min-h-10 items-center rounded-full bg-[#eaf2fb] px-4 py-2 text-sm font-semibold text-blue transition-colors hover:bg-blue hover:text-white"
                  >
                    {c.name} ({items.length})
                  </a>
                </li>
              ))}
            </ul>
          </nav>

          {topics.map(({ category: c, items }, i) => (
            <div
              key={c.slug}
              id={`topic-${c.slug}`}
              className={`scroll-mt-24 lg:scroll-mt-36 ${
                i === 0 ? "mt-12" : "mt-14 border-t border-line pt-14"
              }`}
            >
              <h3 className="text-2xl font-bold leading-tight text-navy">
                {c.name}
              </h3>
              <p className="mt-2 text-[15px] leading-relaxed text-muted">
                {c.purpose}
              </p>
              <div className="mt-6">
                <ArticleGrid items={items.slice(0, PER_TOPIC)} heading="h4" />
              </div>
              <Link
                href={c.path}
                className="mt-6 inline-flex items-center gap-2 text-sm font-semibold text-blue hover:gap-3"
              >
                {items.length > PER_TOPIC
                  ? `View all ${items.length} ${c.name} articles`
                  : "View topic"}
                <ArrowIcon />
              </Link>
            </div>
          ))}
        </Container>
      </section>

      <CtaBand
        title="Have a part to discuss?"
        intro="Send drawings, specifications, volumes and service conditions. Our engineering team will review material, process and tooling options with you."
        primary={{ href: "/contact#quote", label: "Request a quote" }}
      />
    </>
  );
}
