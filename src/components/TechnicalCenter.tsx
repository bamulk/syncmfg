import Link from "next/link";
import { Fragment } from "react";
import {
  articlePath,
  articlesIn,
  getCategory,
  type Category,
  type Inline,
  type TechArticle,
  type TechBlock,
} from "@/lib/technical";
import { ArrowIcon } from "./Icons";
import ShowMoreList from "./ShowMoreList";
import { Card } from "./ui";

/**
 * Building blocks for the Technical Center (src/app/technical-center). The
 * article copy is the client's, verbatim (src/content/technical); these
 * components only decide the layout.
 */

const linkClass =
  "font-medium text-blue underline decoration-blue/30 underline-offset-2 hover:decoration-blue";

/** Inline runs: bold, italic, internal links via next/link, external in a new tab. */
export function RichText({ content }: { content: Inline[] }) {
  return (
    <>
      {content.map((i, n) => {
        let node: React.ReactNode = i.text;
        if (i.italic) node = <em>{node}</em>;
        if (i.bold) node = <strong className="font-semibold text-navy">{node}</strong>;
        if (i.href?.startsWith("/")) {
          node = (
            <Link href={i.href} className={linkClass}>
              {node}
            </Link>
          );
        } else if (i.href) {
          const web = /^https?:/.test(i.href);
          node = (
            <a
              href={i.href}
              className={linkClass}
              {...(web && { target: "_blank", rel: "noopener" })}
            >
              {node}
            </a>
          );
        }
        return <Fragment key={n}>{node}</Fragment>;
      })}
    </>
  );
}

const bodyText = "text-[17px] leading-relaxed text-muted";

/** The article body: paragraphs, h2s, lists and tables. */
export function ArticleBody({ blocks }: { blocks: TechBlock[] }) {
  // Each table is labelled by the heading of the section it sits in.
  const sections: string[] = [];
  let current = "";
  for (const b of blocks) {
    if (b.type === "h2") current = b.text;
    sections.push(current);
  }
  return (
    <div>
      {blocks.map((b, i) => {
        const first = i === 0;
        switch (b.type) {
          case "h2":
            return (
              <h2
                key={i}
                id={b.id}
                className={`scroll-mt-28 text-2xl font-bold leading-tight text-navy sm:text-[28px] ${
                  first ? "" : "mt-12"
                }`}
              >
                {b.text}
              </h2>
            );
          case "p":
            return (
              <p key={i} className={`${bodyText} ${first ? "" : "mt-5"}`}>
                <RichText content={b.content} />
              </p>
            );
          case "ol":
          case "ul": {
            const List = b.type;
            return (
              <List
                key={i}
                className={`${bodyText} mt-5 space-y-3 pl-6 marker:font-semibold marker:text-navy ${
                  b.type === "ol" ? "list-decimal" : "list-disc"
                }`}
              >
                {b.items.map((item, n) => (
                  <li key={n} className="pl-1">
                    <RichText content={item} />
                  </li>
                ))}
              </List>
            );
          }
          case "table":
            return <Table key={i} block={b} label={sections[i] || "Table"} />;
        }
      })}
    </div>
  );
}

function Cell({ value }: { value: string | Inline[] }) {
  return typeof value === "string" ? value : <RichText content={value} />;
}

function Table({
  block: b,
  label,
}: {
  block: Extract<TechBlock, { type: "table" }>;
  label: string;
}) {
  return (
    // Scrolls sideways on narrow screens; focusable so keyboard users can too.
    <div
      role="region"
      aria-label={label}
      tabIndex={0}
      className="mt-6 overflow-x-auto rounded-lg border border-line focus:outline-none focus-visible:ring-2 focus-visible:ring-blue"
    >
      <table
        className={`w-full border-collapse text-left text-[15px] leading-snug ${
          b.head.length > 2 ? "min-w-[36rem]" : "min-w-[28rem]"
        }`}
      >
        <thead className="bg-navy text-white">
          <tr>
            {b.head.map((h) => (
              <th key={h} scope="col" className="px-4 py-3 font-semibold">
                {h}
              </th>
            ))}
          </tr>
        </thead>
        <tbody>
          {b.rows.map((row, r) => (
            <tr key={r} className="border-t border-line even:bg-surface">
              {row.map((cell, c) =>
                c === 0 && b.rowHeader ? (
                  <th
                    key={c}
                    scope="row"
                    className="px-4 py-3 align-top font-semibold text-navy"
                  >
                    <Cell value={cell} />
                  </th>
                ) : (
                  <td key={c} className="px-4 py-3 align-top text-muted">
                    <Cell value={cell} />
                  </td>
                ),
              )}
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}

/** Card for an article list. Heading level 3: lists sit under an h2. */
export function ArticleCard({ article }: { article: TechArticle }) {
  const category = getCategory(article.category);
  return (
    <Card href={articlePath(article)} className="flex h-full flex-col">
      {category && (
        <p className="text-xs font-semibold uppercase tracking-[0.16em] text-blue">
          {category.name}
        </p>
      )}
      <h3 className="mt-3 text-lg font-bold leading-snug text-navy group-hover:text-blue">
        {article.title}
      </h3>
      <p className="mt-3 text-[15px] leading-relaxed text-muted">
        {article.summary}
      </p>
      <p className="mt-auto flex items-center justify-between gap-4 pt-5 text-sm">
        <span className="text-gray-metal">{article.readingMinutes} min read</span>
        <span className="inline-flex items-center gap-2 font-semibold text-blue group-hover:gap-3">
          Read article
          <ArrowIcon />
        </span>
      </p>
    </Card>
  );
}

/** `initial`: show that many cards, with a "Show all" button for the rest. */
export function ArticleGrid({
  items,
  initial,
}: {
  items: TechArticle[];
  initial?: number;
}) {
  const className = "grid gap-5 sm:grid-cols-2 lg:grid-cols-3";
  const cards = items.map((a) => (
    <li key={a.slug}>
      <ArticleCard article={a} />
    </li>
  ));
  if (initial === undefined) return <ul className={className}>{cards}</ul>;
  return (
    <ShowMoreList initial={initial} noun="articles" className={className}>
      {cards}
    </ShowMoreList>
  );
}

export function countLabel(n: number) {
  return n === 0 ? "Coming soon" : `${n} article${n === 1 ? "" : "s"}`;
}

/** Topic card for the hub: name, purpose, article count. */
export function CategoryCard({ category }: { category: Category }) {
  const n = articlesIn(category.slug).length;
  return (
    <Card href={category.path} className="flex h-full flex-col">
      <h3 className="text-lg font-bold leading-snug text-navy group-hover:text-blue">
        {category.name}
      </h3>
      <p className="mt-2 text-[15px] leading-relaxed text-muted">
        {category.purpose}
      </p>
      <p className="mt-auto pt-5 text-sm">
        <span
          className={`inline-flex rounded-full px-2.5 py-1 text-xs font-semibold ${
            n === 0 ? "bg-surface text-gray-metal" : "bg-[#eaf2fb] text-blue"
          }`}
        >
          {countLabel(n)}
        </span>
      </p>
    </Card>
  );
}
