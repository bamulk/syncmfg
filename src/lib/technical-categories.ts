/**
 * Technical Center categories, in navigation order, from the client's tracker
 * ("Knowledge Center Map" and "Brett Website Brief").
 *
 * Kept apart from technical.ts so the header menu can list them without
 * pulling every article into the browser bundle. technical.ts re-exports
 * them. scripts/import-tech-articles.py checks article bylines against these
 * names: keep its CATEGORIES in step.
 */

export type CategorySlug =
  | "processes"
  | "materials"
  | "tooling"
  | "applications"
  | "quality";

export type Category = {
  slug: CategorySlug;
  name: string;
  /** /technical-center/<slug> */
  path: string;
  /** One-line purpose, from the tracker */
  purpose: string;
  /** Navigation order */
  order: number;
};

const category = (
  slug: CategorySlug,
  name: string,
  purpose: string,
  order: number,
): Category => ({ slug, name, path: `/technical-center/${slug}`, purpose, order });

export const CATEGORIES: readonly Category[] = [
  category(
    "processes",
    "Process Selection & Molding",
    "Manufacturing processes, comparisons, selection tradeoffs and DFM",
    1,
  ),
  category(
    "materials",
    "Materials & Compounds",
    "Elastomer and plastic material selection and compound performance",
    2,
  ),
  category(
    "tooling",
    "Tooling & Engineering",
    "Tooling, mold design, prototyping and reverse engineering",
    3,
  ),
  category(
    "applications",
    "Applications & Industries",
    "Application-specific design and manufacturing requirements",
    4,
  ),
  category(
    "quality",
    "Quality & Technical Standards",
    "Technical standards, quality methods and manufacturing specifications",
    5,
  ),
];
