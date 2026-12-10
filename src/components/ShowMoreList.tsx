"use client";

import {
  Children,
  cloneElement,
  isValidElement,
  useEffect,
  useId,
  useRef,
  useState,
} from "react";

/**
 * A <ul> that shows its first `initial` items and a "Show all N <noun>"
 * button. Every item is in the server HTML (links stay crawlable); the rest
 * just carry the `hidden` attribute until the button is pressed. The items
 * arrive already rendered as <li> children, so no data reaches client code.
 */
export default function ShowMoreList({
  children,
  initial,
  noun,
  className,
}: {
  children: React.ReactNode;
  initial: number;
  noun: string;
  className?: string;
}) {
  const id = useId();
  const listRef = useRef<HTMLUListElement>(null);
  const [expanded, setExpanded] = useState(false);
  const items = Children.toArray(children);
  const collapsible = items.length > initial;

  // After expanding, put keyboard focus on the first revealed card's link,
  // without scrolling: it sits where the button was.
  useEffect(() => {
    if (!expanded || !collapsible) return;
    const first = listRef.current?.children[initial];
    first?.querySelector<HTMLElement>("a, button")?.focus({ preventScroll: true });
  }, [expanded, collapsible, initial]);

  return (
    <>
      <ul id={id} ref={listRef} className={className}>
        {items.map((child, i) =>
          collapsible && !expanded && i >= initial && isValidElement(child)
            ? cloneElement(child as React.ReactElement<{ hidden?: boolean }>, {
                hidden: true,
              })
            : child,
        )}
      </ul>
      {collapsible && !expanded && (
        <div className="mt-10 flex justify-center">
          {/* Same classes as <Button variant="outline"> in ui.tsx. */}
          <button
            type="button"
            aria-expanded={false}
            aria-controls={id}
            onClick={() => setExpanded(true)}
            className="inline-flex items-center justify-center gap-2 rounded-md px-6 py-3 text-sm font-semibold transition-colors border border-line bg-white text-navy hover:border-blue hover:text-blue"
          >
            Show all {items.length} {noun}
          </button>
        </div>
      )}
    </>
  );
}
