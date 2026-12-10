import type { Metadata } from "next";
import Link from "next/link";
import { notFound } from "next/navigation";
import { getCapabilityPage } from "@/lib/capabilities";
import { articleSchema, faqSchema, pageMetadata } from "@/lib/seo";
import { getSolution } from "@/lib/solutions";
import {
  articlePath,
  articles,
  articlesIn,
  CATEGORIES,
  formatDate,
  getArticle,
  getCategory,
  plainText,
  type Category,
  type TechArticle,
} from "@/lib/technical";
import JsonLd from "@/components/JsonLd";
import { ArrowIcon } from "@/components/Icons";
import {
  ArticleBody,
  ArticleGrid,
  countLabel,
  RichText,
} from "@/components/TechnicalCenter";
import { Button, Container, CtaBand, PageHero } from "@/components/ui";

/**
 * /technical-center/<slug> serves both the five category pages and the
 * articles (the client's brief keeps the category out of article URLs). The
 * importer refuses an article slug that equals a category slug.
 */

type Params = { params: Promise<{ slug: string }> };

const QUOTE = "/contact#quote";
const HUB = { label: "Technical Center", href: "/technical-center" };

export const dynamicParams = false;

export function generateStaticParams() {
  return [
    ...CATEGORIES.map((c) => ({ slug: c.slug })),
    ...articles.map((a) => ({ slug: a.slug })),
  ];
}

export async function generateMetadata({ params }: Params): Promise<Metadata> {
  const { slug } = await params;

  const category = getCategory(slug);
  if (category) {
    const purpose = category.purpose[0].toLowerCase() + category.purpose.slice(1);
    return {
      ...pageMetadata({
        title: `${category.name} Articles`,
        description: `Technical articles from SYNC Manufacturing on ${purpose}.`,
        path: category.path,
      }),
      // A topic with no articles yet is a placeholder: keep it out of search.
      ...(articlesIn(category.slug).length === 0 && {
        robots: { index: false },
      }),
    };
  }

  const article = getArticle(slug);
  if (!article) return {};
  return {
    ...pageMetadata({
      title: article.seoTitle,
      absolute: true,
      description: article.metaDescription,
      path: articlePath(article),
      article: {
        publishedTime: article.published,
        modifiedTime: article.published,
      },
      image: {
        url: article.hero.src,
        width: article.hero.width,
        height: article.hero.height,
        alt: article.hero.alt,
      },
    }),
    keywords: article.keywords,
  };
}

export default async function TechnicalCenterSlugPage({ params }: Params) {
  const { slug } = await params;
  const category = getCategory(slug);
  if (category) return <CategoryView category={category} />;
  const article = getArticle(slug);
  if (!article) notFound();
  return <ArticleView article={article} />;
}

/* ------------------------------------------------------------ category */

function CategoryView({ category }: { category: Category }) {
  const items = articlesIn(category.slug);
  const others = CATEGORIES.filter((c) => c.slug !== category.slug);

  return (
    <>
      <PageHero
        eyebrow="Technical Center"
        title={category.name}
        intro={category.purpose}
        breadcrumb={[
          { label: "Home", href: "/" },
          HUB,
          { label: category.name, href: category.path },
        ]}
      />

      <section className="py-16 sm:py-20">
        <Container>
          {items.length > 0 ? (
            <>
              <h2 className="text-2xl font-bold leading-tight text-navy sm:text-3xl">
                {countLabel(items.length)}
              </h2>
              <div className="mt-8">
                <ArticleGrid items={items} />
              </div>
            </>
          ) : (
            <div className="rounded-lg border border-line bg-surface p-8 sm:p-10">
              <h2 className="text-2xl font-bold leading-tight text-navy">
                Articles for this topic are on the way.
              </h2>
              <p className="mt-3 max-w-2xl text-[17px] leading-relaxed text-muted">
                In the meantime, browse the other technical articles or send us
                your part and requirements.
              </p>
              <div className="mt-6 flex flex-wrap gap-3">
                <Button href={HUB.href} variant="outline">
                  All technical articles
                </Button>
                <Button href={QUOTE}>
                  Request a quote
                  <ArrowIcon />
                </Button>
              </div>
            </div>
          )}

          <nav aria-labelledby="other-topics" className="mt-16 border-t border-line pt-10">
            <h2
              id="other-topics"
              className="text-sm font-semibold uppercase tracking-[0.16em] text-navy"
            >
              Other topics
            </h2>
            <ul className="mt-5 flex flex-wrap gap-3">
              {others.map((c) => (
                <li key={c.slug}>
                  <Link
                    href={c.path}
                    className="inline-flex items-center gap-2 rounded-full border border-line bg-white px-4 py-2 text-sm font-semibold text-navy transition-colors hover:border-blue hover:text-blue"
                  >
                    {c.name}
                    <span className="font-normal text-gray-metal">
                      {countLabel(articlesIn(c.slug).length)}
                    </span>
                  </Link>
                </li>
              ))}
            </ul>
          </nav>
        </Container>
      </section>
    </>
  );
}

/* ------------------------------------------------------------- article */

/** Name (and family) of a /solutions/... page an article links to. */
function relatedLink(href: string) {
  const [, , family, slug] = href.split("/");
  if (slug) {
    const found = getCapabilityPage(family, slug);
    return found
      ? { href, name: found.capability.name, family: found.solution.name }
      : undefined;
  }
  const solution = getSolution(family);
  return solution ? { href, name: solution.name, family: "Solutions" } : undefined;
}

function ArticleView({ article: a }: { article: TechArticle }) {
  const category = getCategory(a.category)!;
  const path = articlePath(a);
  const toc = [
    ...a.blocks.flatMap((b) => (b.type === "h2" ? [{ id: b.id, label: b.text }] : [])),
    { id: "faq", label: "Frequently asked questions" },
  ];
  const related = a.relatedCapabilities
    .map(relatedLink)
    .filter((r) => r !== undefined);
  const sameTopic = articlesIn(a.category).filter((x) => x.slug !== a.slug);
  const more = (sameTopic.length ? sameTopic : articles.filter((x) => x.slug !== a.slug)).slice(0, 3);
  // Every closing panel ends with an RFQ button, even when the document's
  // closing has no link row (LEG-001 links "submit an RFQ" in its text).
  const closingLinks = a.closing.links.some((l) => l.href === QUOTE)
    ? a.closing.links
    : [...a.closing.links, { label: "Request a quote", href: QUOTE }];

  return (
    <>
      <JsonLd
        data={articleSchema({
          type: "Article",
          title: a.title,
          summary: a.metaDescription,
          date: a.published,
          dateModified: a.published,
          path,
          image: a.hero.src,
          section: category.name,
          keywords: a.keywords,
        })}
      />
      <JsonLd
        data={faqSchema(a.faq.map((f) => ({ q: f.q, a: [plainText(f.a)] })))}
      />

      <PageHero
        eyebrow={
          <Link href={category.path} className="hover:text-white">
            {category.name}
          </Link>
        }
        title={a.title}
        image={{
          src: a.hero.src,
          alt: a.hero.alt,
          position: "70% 50%",
          describedBy: a.hero.caption ? "hero-caption" : undefined,
        }}
        breadcrumb={[
          { label: "Home", href: "/" },
          HUB,
          { label: category.name, href: category.path },
        ]}
      />

      {/* The package's photo caption, under the hero, in line with the
          article text column. */}
      {a.hero.caption && (
        <Container>
          <p
            id="hero-caption"
            className="max-w-3xl pt-3 text-[13px] italic leading-snug text-muted sm:text-sm"
          >
            {a.hero.caption}
          </p>
        </Container>
      )}

      <section className={a.hero.caption ? "pb-14 pt-10 sm:pb-16 sm:pt-12" : "py-14 sm:py-16"}>
        <Container>
          <div className="grid gap-12 lg:grid-cols-[minmax(0,1fr)_300px] lg:gap-16">
            <article className="min-w-0 max-w-3xl">
              <p className="flex flex-wrap items-center gap-x-2.5 gap-y-1 border-b border-line pb-6 text-sm text-muted">
                <span className="font-semibold text-navy">By SYNC Manufacturing</span>
                <span aria-hidden="true">&middot;</span>
                <time dateTime={a.published}>{formatDate(a.published)}</time>
                <span aria-hidden="true">&middot;</span>
                <span>{a.readingMinutes} min read</span>
              </p>

              <div className="mt-8">
                <ArticleBody blocks={a.blocks} />
              </div>

              <section aria-labelledby="faq" className="mt-14 border-t border-line pt-10">
                <h2
                  id="faq"
                  className="scroll-mt-28 text-2xl font-bold leading-tight text-navy sm:text-[28px]"
                >
                  Frequently asked questions
                </h2>
                <div className="mt-6 space-y-7">
                  {a.faq.map((f) => (
                    <div key={f.q}>
                      <h3 className="text-lg font-semibold leading-snug text-navy">
                        {f.q}
                      </h3>
                      <p className="mt-2 text-[17px] leading-relaxed text-muted">
                        <RichText content={f.a} />
                      </p>
                    </div>
                  ))}
                </div>
              </section>

              <section
                aria-labelledby="closing"
                className="mt-14 rounded-lg border border-line bg-surface p-7 sm:p-9"
              >
                <h2
                  id="closing"
                  className="text-2xl font-bold leading-tight text-navy"
                >
                  {a.closing.heading}
                </h2>
                {a.closing.body.map((p, i) => (
                  <p key={i} className="mt-4 text-[17px] leading-relaxed text-muted">
                    <RichText content={p} />
                  </p>
                ))}
                <div className="mt-7 flex flex-wrap gap-3">
                  {closingLinks.map((l) =>
                    l.href === QUOTE ? (
                      <Button key={l.label} href={l.href}>
                        {l.label}
                        <ArrowIcon />
                      </Button>
                    ) : (
                      <Button key={l.label} href={l.href} variant="outline">
                        {l.label}
                      </Button>
                    ),
                  )}
                </div>
              </section>
            </article>

            <aside className="space-y-6 lg:sticky lg:top-28 lg:max-h-[calc(100vh-8rem)] lg:self-start lg:overflow-y-auto">
              <nav
                aria-label="On this page"
                className="hidden rounded-lg border border-line p-6 lg:block"
              >
                <h2 className="text-sm font-semibold uppercase tracking-[0.16em] text-navy">
                  On this page
                </h2>
                <ul className="mt-4 space-y-2">
                  {toc.map((t) => (
                    <li key={t.id}>
                      <a
                        href={`#${t.id}`}
                        className="block text-[14px] leading-snug text-muted hover:text-blue"
                      >
                        {t.label}
                      </a>
                    </li>
                  ))}
                </ul>
              </nav>

              {related.length > 0 && (
                <div className="rounded-lg border border-line p-6">
                  <h2 className="text-sm font-semibold uppercase tracking-[0.16em] text-navy">
                    Related capabilities
                  </h2>
                  <ul className="mt-4 space-y-3">
                    {related.map((r) => (
                      <li key={r.href}>
                        <Link
                          href={r.href}
                          className="group block rounded-md border border-line bg-white px-4 py-3 transition-colors hover:border-blue/40"
                        >
                          <span className="block text-xs font-semibold uppercase tracking-wider text-gray-metal">
                            {r.family}
                          </span>
                          <span className="mt-1 flex items-center justify-between gap-3 font-semibold leading-snug text-navy group-hover:text-blue">
                            {r.name}
                            <ArrowIcon />
                          </span>
                        </Link>
                      </li>
                    ))}
                  </ul>
                </div>
              )}

              <div className="rounded-lg bg-navy p-6 text-white">
                <h2 className="text-lg font-bold">Have a part to quote?</h2>
                <p className="mt-2 text-[15px] leading-relaxed text-[#c3d3e6]">
                  Send drawings, specifications and volumes, and our engineering
                  team will review them with you.
                </p>
                <Button href={QUOTE} variant="light" className="mt-5">
                  Request a quote
                  <ArrowIcon />
                </Button>
              </div>
            </aside>
          </div>
        </Container>
      </section>

      {more.length > 0 && (
        <section className="border-t border-line bg-surface py-16 sm:py-20">
          <Container>
            <div className="flex flex-wrap items-end justify-between gap-4">
              <h2 className="text-2xl font-bold leading-tight text-navy sm:text-3xl">
                {sameTopic.length ? `More in ${category.name}` : "More technical articles"}
              </h2>
              <Link
                href={HUB.href}
                className="inline-flex items-center gap-2 text-sm font-semibold text-blue hover:gap-3"
              >
                All technical articles
                <ArrowIcon />
              </Link>
            </div>
            <div className="mt-8">
              <ArticleGrid items={more} />
            </div>
          </Container>
        </section>
      )}

      <CtaBand
        title="Have a part to discuss?"
        intro="Send drawings, specifications, volumes and service conditions. Our engineering team will review material, process and tooling options with you."
        primary={{ href: QUOTE, label: "Request a quote" }}
        secondary={{ href: HUB.href, label: "All technical articles" }}
      />
    </>
  );
}
