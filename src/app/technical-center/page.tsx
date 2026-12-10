import type { Metadata } from "next";
import { getHero } from "@/lib/heroes";
import { pageMetadata } from "@/lib/seo";
import { articles, CATEGORIES } from "@/lib/technical";
import {
  ArticleGrid,
  CategoryCard,
} from "@/components/TechnicalCenter";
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

export default function TechnicalCenterPage() {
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
          <SectionHeading eyebrow="Browse by topic" title="Technical topics" />
          <ul className="mt-10 grid gap-5 sm:grid-cols-2 lg:grid-cols-3">
            {CATEGORIES.map((c) => (
              <li key={c.slug}>
                <CategoryCard category={c} />
              </li>
            ))}
          </ul>
        </Container>
      </section>

      <section className="border-t border-line bg-surface py-16 sm:py-20">
        <Container>
          <SectionHeading eyebrow="Latest guides" title="All technical articles" />
          <div className="mt-10">
            <ArticleGrid items={articles} initial={6} />
          </div>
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
