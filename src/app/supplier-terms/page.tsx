import type { Metadata } from "next";
import { pageMetadata } from "@/lib/seo";
import { contacts, locations, site } from "@/lib/site";
import { Container, PageHero } from "@/components/ui";

export const metadata: Metadata = pageMetadata({
  title: "Supplier Terms and Conditions",
  description:
    "The supplier terms and conditions for purchase orders issued by Southwest Plastics (SYNC Glendora) and REDCO (SYNC Carson City).",
  path: "/supplier-terms",
});

const plant = (slug: string) => {
  const l = locations.find((x) => x.slug === slug);
  if (!l) throw new Error(`No location ${slug}`);
  return l;
};

type Clause = { text: string; items?: string[] };

/* The two documents below are reproduced word for word (including their
   punctuation) from the legacy websites as they stood on 2026-12-11; both
   were page text, with no PDF. Don't edit them; they are the published
   terms. On the Southwest Plastics page the three "Their contribution…"
   lines (which belong to clause 9, as REDCO's version shows) follow clause
   10; they are kept where that page had them. */
const documents: {
  id: string;
  company: string;
  plantSlug: string;
  /** Where it was published. Not linked: that address now redirects here. */
  source: string;
  clauses: Clause[];
  after?: string[];
}[] = [
  {
    id: "southwest-plastics",
    company: "Southwest Plastics",
    plantSlug: "glendora",
    source: "southwestplastics.com/terms-of-use",
    clauses: [
      {
        text: "Southwest Plastics Co. will be notified in cases of nonconforming product and or changes in product or processes. Southwest Plastics Co. approval will be required when any of the above-mentioned issues have taken place.",
      },
      {
        text: "The supplier will flow down to sub-tier suppliers all applicable requirements of the purchase order including key characteristics.",
      },
      {
        text: "Certification(s) of Compliance to all applicable specifications will be required if requested by Southwest Plastics Co.",
      },
      {
        text: "A right of Entry shall be granted to Southwest Plastics Co., its customers, and regulatory authorities and to all facilities involved with all applicable records made ready for review.",
      },
      { text: "The supplier is responsible for Lost or Damaged Product" },
      {
        text: "A Third-Party Quality Management system or at a minimum, a Corrective Action and or Calibration system is preferred.",
      },
      { text: "Prevention of the use of counterfeit parts (see AS9100D)." },
      {
        text: "Records resulting from the processing of this order shall be retained for a minimum of (10) years after completion of Southwest Plastics Co. customer’s contract, or as otherwise required by that customer.",
      },
      { text: "Ensure that persons/employees are aware of: AS9100D" },
      {
        text: "The supplier should take into consideration the relevancy of climate change and the potential effects & impacts to our products and services. In the event that this becomes relevant to our products and/or services, Southwest Plastics will be notified immediately.",
      },
    ],
    after: [
      "Their contribution to product or service conformity",
      "Their contribution to product safety, and",
      "The importance of ethical behavior",
    ],
  },
  {
    id: "redco",
    company: "REDCO",
    plantSlug: "carson-city",
    source: "redco1.com/supplier-terms-and-conditions",
    clauses: [
      {
        text: "REDCO will be notified in cases of nonconforming product and or changes in product or processes. REDCO approval will be required when any of the above-mentioned issues have taken place.",
      },
      {
        text: "The supplier will flow down to sub-tier suppliers all applicable requirements of the purchase order including key characteristics.",
      },
      {
        text: "Certification(s) of Compliance to all applicable specifications will be required if requested by REDCO.",
      },
      {
        text: "A right of Entry shall be granted to REDCO, its customers, and regulatory authorities and to all facilities involved with all applicable records made ready for review.",
      },
      { text: "The supplier is responsible for Lost or Damaged Product" },
      {
        text: "A Third-Party Quality Management system or at a minimum, a Corrective Action and or Calibration system is preferred.",
      },
      {
        text: "Prevention of the use of counterfeit parts (see AS9100D/ISO 9001:2015 section 8.1.4 standard).",
      },
      {
        text: "Records resulting from the processing of this order shall be retained for a minimum of (10) years after completion of REDCO customer’s contract, or as otherwise required by that customer.",
      },
      {
        text: "Ensure that persons/employees are aware of: (AS9100D/ISO9001:2015 8.4.3)",
        items: [
          "Their contribution to product or service conformity",
          "Their contribution to product safety, and",
          "The importance of ethical behavior",
        ],
      },
      {
        text: "The supplier should take into consideration the relevancy of climate change and the potential effects & impacts to our products and services. In the event that this climate issue becomes relevant to our products and or services, REDCO will be notified immediately.",
      },
    ],
  },
];

export default function SupplierTermsPage() {
  return (
    <>
      {/* DRAFT — hero intro and the intro paragraph below were written for
          the build; the terms themselves are the companies' published text. */}
      <PageHero
        title="Supplier Terms and Conditions"
        intro="The supplier terms and conditions for purchase orders issued by Southwest Plastics and REDCO."
        breadcrumb={[
          { label: "Home", href: "/" },
          { label: "Supplier Terms", href: "/supplier-terms" },
        ]}
      />

      <section className="py-16 sm:py-20">
        <Container>
          <div className="max-w-2xl space-y-12">
            <div className="space-y-4">
              <p className="text-[17px] leading-relaxed text-muted">
                These are the supplier terms and conditions that applied to
                purchase orders issued by Southwest Plastics, now{" "}
                {plant("glendora").name}, and REDCO, now{" "}
                {plant("carson-city").name}, before both companies became part
                of {site.name}. Each is reproduced below exactly as it was
                published on that company&rsquo;s website.
              </p>
              <ul className="flex flex-wrap gap-x-6 gap-y-2 text-[15px]">
                {documents.map((d) => (
                  <li key={d.id}>
                    <a
                      href={`#${d.id}`}
                      className="font-semibold text-blue hover:underline"
                    >
                      {d.company} ({plant(d.plantSlug).name})
                    </a>
                  </li>
                ))}
              </ul>
            </div>

            {documents.map((d) => {
              const p = plant(d.plantSlug);
              return (
                <article
                  key={d.id}
                  id={d.id}
                  className="scroll-mt-28 border-t border-line pt-10"
                >
                  <h2 className="text-xl font-bold text-navy sm:text-2xl">
                    {d.company} ({p.name}) supplier terms and conditions
                  </h2>
                  <p className="mt-2 text-sm text-gray-metal">
                    {p.city}, {p.stateName}. As published at {d.source}.
                  </p>

                  <p className="mt-6 text-[15px] font-bold tracking-wide text-navy">
                    PLEASE REVIEW OUR SUPPLIER TERMS AND CONDITIONS
                  </p>
                  <p className="mt-4 text-[17px] leading-relaxed text-muted">
                    Clause:
                  </p>
                  <ol className="mt-3 list-decimal space-y-3 pl-7 text-[17px] leading-relaxed text-muted marker:font-semibold marker:text-navy">
                    {d.clauses.map((c, i) => (
                      <li key={i} className="pl-1">
                        {c.text}
                        {c.items && (
                          <ul className="mt-2 list-disc space-y-1 pl-6">
                            {c.items.map((item) => (
                              <li key={item}>{item}</li>
                            ))}
                          </ul>
                        )}
                      </li>
                    ))}
                  </ol>
                  {d.after && (
                    <p className="mt-4 text-[17px] leading-relaxed text-muted">
                      {d.after.map((line) => (
                        <span key={line} className="block">
                          {line}
                        </span>
                      ))}
                    </p>
                  )}
                </article>
              );
            })}

            <div className="rounded-lg border border-line bg-surface p-6">
              <h2 className="text-xl font-bold text-navy">Contact</h2>
              <p className="mt-3 text-[15px] leading-relaxed text-muted">
                Questions about these terms or a purchase order can be directed
                to{" "}
                <a
                  href={`mailto:${contacts.info}`}
                  className="font-semibold text-blue hover:underline"
                >
                  {contacts.info}
                </a>
                .
              </p>
            </div>
          </div>
        </Container>
      </section>
    </>
  );
}
