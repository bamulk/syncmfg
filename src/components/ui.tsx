import Image from "next/image";
import { breadcrumbSchema } from "@/lib/seo";
import JsonLd from "./JsonLd";
import Link from "next/link";
import { ArrowIcon, CheckIcon } from "./Icons";

export function Container({
  children,
  className = "",
}: {
  children: React.ReactNode;
  className?: string;
}) {
  return (
    <div className={`mx-auto w-full max-w-[1200px] px-5 sm:px-8 ${className}`}>
      {children}
    </div>
  );
}

export function Eyebrow({
  children,
  tone = "blue",
}: {
  children: React.ReactNode;
  tone?: "blue" | "light";
}) {
  return (
    <p
      className={`text-xs font-semibold uppercase tracking-[0.18em] ${
        tone === "light" ? "text-[#8fc4f5]" : "text-blue"
      }`}
    >
      {children}
    </p>
  );
}

export function SectionHeading({
  eyebrow,
  title,
  intro,
  tone = "dark",
  align = "left",
}: {
  eyebrow?: string;
  title: string;
  intro?: string;
  tone?: "dark" | "light";
  align?: "left" | "center";
}) {
  return (
    <div
      className={`${align === "center" ? "mx-auto max-w-2xl text-center" : "max-w-2xl"}`}
    >
      {eyebrow && (
        <div className="mb-3">
          <Eyebrow tone={tone === "light" ? "light" : "blue"}>
            {eyebrow}
          </Eyebrow>
        </div>
      )}
      <h2
        className={`text-3xl font-bold leading-[1.12] sm:text-4xl ${
          tone === "light" ? "text-white" : "text-navy"
        }`}
      >
        {title}
      </h2>
      {intro && (
        <p
          className={`mt-4 text-lg leading-relaxed ${
            tone === "light" ? "text-[#c3d3e6]" : "text-muted"
          }`}
        >
          {intro}
        </p>
      )}
    </div>
  );
}

type ButtonProps = {
  href: string;
  children: React.ReactNode;
  variant?: "primary" | "outline" | "ghost" | "light";
  className?: string;
};

export function Button({
  href,
  children,
  variant = "primary",
  className = "",
}: ButtonProps) {
  const styles = {
    primary:
      "bg-blue text-white hover:bg-[#0060bb] shadow-[0_1px_2px_rgba(1,35,76,.25)]",
    outline:
      "border border-line bg-white text-navy hover:border-blue hover:text-blue",
    ghost:
      "border border-white/30 text-white hover:border-white hover:bg-white/10",
    light: "bg-white text-navy hover:bg-[#eaf2fb]",
  }[variant];

  const cls = `inline-flex items-center justify-center gap-2 rounded-md px-6 py-3 text-sm font-semibold transition-colors ${styles} ${className}`;

  // Email and phone links are plain anchors, not client-side routes.
  if (/^(mailto|tel):/.test(href)) {
    return (
      <a href={href} className={cls}>
        {children}
      </a>
    );
  }

  return (
    <Link href={href} className={cls}>
      {children}
    </Link>
  );
}

export type HeroImageProp = {
  src: string;
  alt: string;
  position?: string;
  /** id of an element describing the photo (e.g. a caption under the hero) */
  describedBy?: string;
};

export function PageHero({
  eyebrow,
  title,
  intro,
  breadcrumb,
  image,
  imageLayout = "split",
}: {
  /** Text, or e.g. a link to the page's category */
  eyebrow?: React.ReactNode;
  title: string;
  intro?: string;
  breadcrumb?: { label: string; href: string }[];
  /** Photo for the hero. Omit for the plain navy field. */
  image?: HeroImageProp;
  /** split: photo on the right fading into navy. banner: full-width photo under the text. */
  imageLayout?: "split" | "banner";
}) {
  const split = image && imageLayout === "split";
  const banner = image && imageLayout === "banner";

  return (
    <section className="bg-steel-field relative overflow-hidden">
      {split && (
        <div className="absolute inset-0 lg:left-auto lg:w-[62%] lg:[mask-image:linear-gradient(to_right,transparent_0%,#000_42%)]">
          <Image
            src={image.src}
            alt={image.alt}
            aria-describedby={image.describedBy}
            fill
            priority
            sizes="(min-width: 1024px) 62vw, 100vw"
            className="object-cover"
            style={{ objectPosition: image.position ?? "center" }}
          />
          {/* Mobile: tint the photo so text stays legible. Desktop: the mask
              above fades its left edge into the navy field, so no tint. */}
          <div className="absolute inset-0 bg-navy/80 lg:hidden" />
        </div>
      )}
      <div
        className="bg-grid absolute inset-0"
        aria-hidden="true"
        style={
          split
            ? {
                maskImage:
                  "linear-gradient(to right, #000 30%, transparent 60%)",
                WebkitMaskImage:
                  "linear-gradient(to right, #000 30%, transparent 60%)",
              }
            : undefined
        }
      />
      <Container
        className={`relative ${split ? "py-20 sm:py-24 lg:py-28" : "py-16 sm:py-20"}`}
      >
        {breadcrumb && <JsonLd data={breadcrumbSchema(breadcrumb)} />}
        {breadcrumb && (
          <nav aria-label="Breadcrumb" className="mb-6">
            <ol className="flex flex-wrap items-center gap-2 text-sm text-[#9fb8d4]">
              {breadcrumb.map((c, i) => (
                <li key={c.href} className="flex items-center gap-2">
                  {i > 0 && <span aria-hidden="true">/</span>}
                  <Link href={c.href} className="hover:text-white">
                    {c.label}
                  </Link>
                </li>
              ))}
            </ol>
          </nav>
        )}
        {eyebrow && (
          <div className="mb-3">
            <Eyebrow tone="light">{eyebrow}</Eyebrow>
          </div>
        )}
        <h1
          className={`text-4xl font-bold leading-[1.08] text-white sm:text-5xl ${
            split ? "max-w-xl" : "max-w-4xl"
          }`}
        >
          {title}
        </h1>
        {intro && (
          <p
            className={`mt-5 text-lg leading-relaxed text-[#c3d3e6] ${
              split ? "max-w-lg" : "max-w-2xl"
            }`}
          >
            {intro}
          </p>
        )}
      </Container>

      {banner && (
        <div className="relative h-56 [mask-image:linear-gradient(to_bottom,transparent_0%,#000_22%)] sm:h-72 lg:h-[420px]">
          <Image
            src={image.src}
            alt={image.alt}
            aria-describedby={image.describedBy}
            fill
            priority
            sizes="100vw"
            className="object-cover"
            style={{ objectPosition: image.position ?? "center" }}
          />
        </div>
      )}
    </section>
  );
}

export function Card({
  href,
  children,
  className = "",
}: {
  href?: string;
  children: React.ReactNode;
  className?: string;
}) {
  const cls = `group block rounded-lg border border-line bg-white p-6 transition-all ${
    href
      ? "hover:-translate-y-0.5 hover:border-blue/40 hover:shadow-[0_8px_24px_rgba(1,35,76,.09)]"
      : ""
  } ${className}`;
  return href ? (
    <Link href={href} className={cls}>
      {children}
    </Link>
  ) : (
    <div className={cls}>{children}</div>
  );
}

export function IconBadge({
  children,
  size = "md",
  tone = "navy",
}: {
  children: React.ReactNode;
  size?: "sm" | "md" | "lg";
  tone?: "navy" | "light";
}) {
  const dims = { sm: "h-10 w-10", md: "h-12 w-12", lg: "h-14 w-14" }[size];
  const colors =
    tone === "navy"
      ? "bg-navy text-white"
      : "bg-white/10 text-white ring-1 ring-white/20";
  return (
    <span
      className={`inline-flex shrink-0 items-center justify-center rounded-full ${dims} ${colors}`}
    >
      {children}
    </span>
  );
}

export function CheckList({
  items,
  columns = 1,
  tone = "dark",
}: {
  items: readonly string[];
  columns?: 1 | 2;
  tone?: "dark" | "light";
}) {
  return (
    <ul
      className={`grid gap-x-8 gap-y-3 ${columns === 2 ? "sm:grid-cols-2" : ""}`}
    >
      {items.map((item) => (
        <li key={item} className="flex items-start gap-3">
          <CheckIcon
            className={`mt-0.5 h-5 w-5 shrink-0 ${
              tone === "light" ? "text-[#4ea3f0]" : "text-blue"
            }`}
          />
          <span
            className={`text-[15px] leading-snug ${
              tone === "light" ? "text-[#d3e0ee]" : "text-ink"
            }`}
          >
            {item}
          </span>
        </li>
      ))}
    </ul>
  );
}

export function CtaBand({
  eyebrow,
  title,
  intro,
  primary = { href: "/contact", label: "Request a quote" },
  secondary,
}: {
  eyebrow?: string;
  title: string;
  intro?: string | readonly string[];
  primary?: { href: string; label: string };
  secondary?: { href: string; label: string };
}) {
  return (
    <section className="bg-steel-field relative overflow-hidden">
      <div className="bg-grid absolute inset-0" aria-hidden="true" />
      <Container className="relative py-16 sm:py-20">
        <div className="flex flex-col gap-8 lg:flex-row lg:items-center lg:justify-between">
          <div className="max-w-2xl">
            {eyebrow && (
              <div className="mb-3">
                <Eyebrow tone="light">{eyebrow}</Eyebrow>
              </div>
            )}
            <h2 className="text-3xl font-bold leading-tight text-white sm:text-4xl">
              {title}
            </h2>
            {(typeof intro === "string" ? [intro] : (intro ?? [])).map(
              (p, i) => (
                <p
                  key={i}
                  className="mt-4 text-lg leading-relaxed text-[#c3d3e6]"
                >
                  {p}
                </p>
              ),
            )}
          </div>
          <div className="flex shrink-0 flex-wrap gap-3">
            <Button href={primary.href} variant="light">
              {primary.label}
              <ArrowIcon />
            </Button>
            {secondary && (
              <Button href={secondary.href} variant="ghost">
                {secondary.label}
              </Button>
            )}
          </div>
        </div>
      </Container>
    </section>
  );
}

export function Prose({ paragraphs }: { paragraphs: readonly string[] }) {
  return (
    <div className="space-y-5">
      {paragraphs.map((p, i) => (
        <p key={i} className="text-[17px] leading-relaxed text-muted">
          {p}
        </p>
      ))}
    </div>
  );
}

/** Faded photo behind a card's text, fading out toward the copy. */
export function CardPhoto({ src, position }: { src: string; position?: string }) {
  return (
    <div
      aria-hidden="true"
      className="pointer-events-none absolute inset-y-0 right-0 w-[62%] opacity-[0.22] transition-opacity duration-300 [mask-image:linear-gradient(to_right,transparent_0%,#000_70%)] group-hover:opacity-[0.34]"
    >
      <Image
        src={src}
        alt=""
        fill
        sizes="(min-width: 640px) 380px, 62vw"
        className="object-cover"
        style={{ objectPosition: position ?? "center" }}
      />
    </div>
  );
}
