import { useEffect, useLayoutEffect, useRef, useState } from "react";
import { EditorialCTA } from "./Editorial";
import { gsap, prefersReducedMotion, ScrollTrigger } from "../utils/motion";

export interface HeadlineLine {
  text: string;
  accent?: boolean;
  outlined?: boolean;
}

export function AccentText({
  children,
  outlined = false,
  className = "",
}: {
  children: React.ReactNode;
  outlined?: boolean;
  className?: string;
}) {
  return (
    <span
      className={[
        outlined ? "accent-text-outline" : "accent-text-cobalt",
        className,
      ]
        .filter(Boolean)
        .join(" ")}
    >
      {children}
    </span>
  );
}

export function SectionLabel({
  children,
  dot = true,
}: {
  children: React.ReactNode;
  dot?: boolean;
}) {
  return (
    <span className="kicker hero-kicker">
      {dot && <i aria-hidden="true" />}
      {children}
    </span>
  );
}

/**
 * Container-aware, non-splitting hero display heading.
 * Waits for fonts, measures the longest line against the actual column width via ResizeObserver,
 * and applies one uniform font-size so words and punctuation never break mid-word.
 */
export function EditorialHeroHeading({
  lines,
  as = "h1",
  maxPx = 138,
  minPx = 40,
  className = "",
}: {
  lines: HeadlineLine[];
  as?: "h1" | "h2";
  maxPx?: number;
  minPx?: number;
  className?: string;
}) {
  const Tag = as;
  const containerRef = useRef<HTMLHeadingElement>(null);
  const [fontSize, setFontSize] = useState<number>(() =>
    typeof window !== "undefined" && window.innerWidth < 640 ? 52 : 96,
  );

  useLayoutEffect(() => {
    const el = containerRef.current;
    if (!el) return;

    const fitText = () => {
      const available = el.clientWidth;
      if (!available) return;
      const spans = Array.from(
        el.querySelectorAll<HTMLElement>(".hero-line__inner"),
      );
      if (!spans.length) return;

      // Measure at a reference size (100px) to compute exact uniform scale factor
      const prevSize = el.style.fontSize;
      el.style.fontSize = "100px";
      let maxLineWidth = 0;
      for (const span of spans) {
        const w = span.scrollWidth;
        if (w > maxLineWidth) maxLineWidth = w;
      }
      el.style.fontSize = prevSize;

      if (maxLineWidth > 0) {
        const target = Math.floor(((available - 4) / maxLineWidth) * 100);
        const clamped = Math.max(minPx, Math.min(maxPx, target));
        setFontSize(clamped);
      }
    };

    fitText();
    if (document.fonts?.ready) {
      document.fonts.ready.then(fitText);
    }

    const ro = new ResizeObserver(fitText);
    ro.observe(el);
    return () => ro.disconnect();
  }, [lines, maxPx, minPx]);

  return (
    <Tag
      ref={containerRef}
      className={`editorial-hero-heading ${className}`.trim()}
      style={{ fontSize: `${fontSize}px` }}
    >
      {lines.map((line, i) => (
        <span className="hero-line" key={`${line.text}-${i}`}>
          <span
            className={[
              "hero-line__inner",
              line.outlined
                ? "accent-text-outline"
                : line.accent
                  ? "accent-text-cobalt"
                  : "",
            ]
              .filter(Boolean)
              .join(" ")}
          >
            {line.text}
          </span>
        </span>
      ))}
    </Tag>
  );
}

/**
 * Legacy alias keeping compatibility with closing CTAs while using non-splitting line spans.
 */
export function AnimatedHeading({
  lines,
  as = "h1",
  className = "",
}: {
  lines: HeadlineLine[];
  as?: "h1" | "h2";
  className?: string;
}) {
  return (
    <EditorialHeroHeading
      lines={lines}
      as={as}
      maxPx={as === "h2" ? 96 : 138}
      minPx={36}
      className={className}
    />
  );
}

/**
 * Unified editorial hero with coordinated GSAP entrance sequence:
 * 1. label -> 2. headline lines -> 3. supporting copy -> 4. CTA -> 5. artwork.
 */
export function EditorialHero({
  label,
  lines,
  subhead,
  description,
  actions,
  artwork,
  note,
  maxPx = 136,
}: {
  label: string;
  lines: HeadlineLine[];
  subhead?: React.ReactNode;
  description: React.ReactNode;
  actions?: React.ReactNode;
  artwork: React.ReactNode;
  note?: React.ReactNode;
  maxPx?: number;
}) {
  const rootRef = useRef<HTMLElement>(null);

  useEffect(() => {
    const root = rootRef.current;
    if (!root || prefersReducedMotion()) return;

    const ctx = gsap.context(() => {
      const tl = gsap.timeline({ defaults: { ease: "power3.out" } });
      const kicker = root.querySelector(".hero-kicker");
      const lineInners = root.querySelectorAll(".hero-line__inner");
      const copyEls = root.querySelectorAll(".hero-stagger");
      const artEl = root.querySelector(".hero-editorial__art");

      if (kicker) {
        tl.from(kicker, { y: 16, opacity: 0, duration: 0.55 });
      }
      if (lineInners.length) {
        tl.from(
          lineInners,
          { yPercent: 105, duration: 0.88, stagger: 0.12 },
          "-=0.32",
        );
      }
      if (copyEls.length) {
        tl.from(
          copyEls,
          { y: 20, opacity: 0, duration: 0.65, stagger: 0.09 },
          "-=0.45",
        );
      }
      if (artEl) {
        tl.from(
          artEl,
          { scale: 0.94, opacity: 0, duration: 0.95 },
          "-=0.65",
        );
      }
    }, root);

    return () => ctx.revert();
  }, [lines]);

  return (
    <section ref={rootRef} className="hero-editorial">
      <div className="hero-editorial__copy">
        <SectionLabel>{label}</SectionLabel>
        <EditorialHeroHeading lines={lines} maxPx={maxPx} />
        {subhead && <h2 className="cover-subhead hero-stagger">{subhead}</h2>}
        <p className="hero-stagger" style={{ maxWidth: "50ch" }}>
          {description}
        </p>
        {note && (
          <p className="hero-stagger" style={{ fontSize: "0.84rem" }}>
            {note}
          </p>
        )}
        {actions && <div className="actions hero-stagger">{actions}</div>}
      </div>
      <div className="hero-editorial__art">{artwork}</div>
    </section>
  );
}

/**
 * GSAP ScrollTrigger-driven entrance reveal (once only, accessible fallback).
 */
export function ScrollReveal({
  children,
  delayMs = 0,
  className = "",
}: {
  children: React.ReactNode;
  delayMs?: number;
  className?: string;
}) {
  const ref = useRef<HTMLDivElement>(null);

  useEffect(() => {
    const el = ref.current;
    if (!el || prefersReducedMotion()) return;

    const ctx = gsap.context(() => {
      gsap.from(el, {
        y: 26,
        opacity: 0,
        duration: 0.72,
        delay: delayMs / 1000,
        ease: "power3.out",
        clearProps: "transform,opacity",
        scrollTrigger: {
          trigger: el,
          start: "top 88%",
          once: true,
        },
      });
    }, el);

    return () => ctx.revert();
  }, [delayMs]);

  return (
    <div ref={ref} className={className}>
      {children}
    </div>
  );
}

export function MaskedTextReveal({
  children,
  className = "",
}: {
  children: React.ReactNode;
  className?: string;
}) {
  const ref = useRef<HTMLDivElement>(null);

  useEffect(() => {
    const el = ref.current;
    if (!el || prefersReducedMotion()) return;

    const ctx = gsap.context(() => {
      gsap.from(el, {
        yPercent: 25,
        opacity: 0,
        duration: 0.85,
        ease: "power3.out",
        clearProps: "transform,opacity",
        scrollTrigger: {
          trigger: el,
          start: "top 88%",
          once: true,
        },
      });
    }, el);

    return () => ctx.revert();
  }, []);

  return (
    <div ref={ref} className={className}>
      {children}
    </div>
  );
}

/**
 * Full-colour photograph reveal with clean mask and subtle hover scale (1.04).
 */
export function ImageReveal({
  src,
  alt,
  caption,
  eager = false,
  className = "",
}: {
  src: string;
  alt: string;
  caption?: string;
  eager?: boolean;
  className?: string;
}) {
  return (
    <ScrollReveal className={`image-reveal ${className}`.trim()}>
      <figure className="photo-frame">
        <img
          src={src}
          alt={alt}
          loading={eager ? "eager" : "lazy"}
          decoding="async"
        />
        {caption && <figcaption>{caption}</figcaption>}
      </figure>
    </ScrollReveal>
  );
}

/**
 * Kinetic horizontal marquee with GSAP scroll-scrubbed drift and reduced-motion support.
 */
export function AnimatedMarquee({
  items,
}: {
  items: ReadonlyArray<{ text: string; accent?: boolean }>;
}) {
  const wrapRef = useRef<HTMLDivElement>(null);
  const track = [...items, ...items, ...items];

  useEffect(() => {
    const wrap = wrapRef.current;
    if (!wrap || prefersReducedMotion()) return;
    const el = wrap.querySelector(".kinetic-marquee__track");
    if (!el) return;

    const ctx = gsap.context(() => {
      gsap.to(el, {
        xPercent: -8,
        ease: "none",
        scrollTrigger: {
          trigger: wrap,
          start: "top bottom",
          end: "bottom top",
          scrub: 0.6,
        },
      });
    }, wrap);

    return () => ctx.revert();
  }, []);

  return (
    <div
      ref={wrapRef}
      className="kinetic-marquee"
      aria-label="SymbioLink principles"
    >
      <div className="kinetic-marquee__track">
        {track.map((item, i) => (
          <span
            key={i}
            className={item.accent ? "accent-text-cobalt" : undefined}
          >
            {item.text}
            <i aria-hidden="true"> — </i>
          </span>
        ))}
      </div>
    </div>
  );
}

/**
 * Sculptural 3D artwork with scroll parallax, floating motion, and desktop-only cursor tilt.
 */
export function AnimatedArtwork({
  src,
  alt,
  variant = "float",
  eager = false,
  parallax = 36,
  className = "",
}: {
  src: string;
  alt: string;
  variant?: "float" | "orbit" | "static";
  eager?: boolean;
  parallax?: number;
  className?: string;
}) {
  const stageRef = useRef<HTMLDivElement>(null);
  const [offset, setOffset] = useState({ x: 0, y: 0 });

  useEffect(() => {
    const el = stageRef.current;
    if (!el || prefersReducedMotion() || !parallax) return;

    const ctx = gsap.context(() => {
      gsap.fromTo(
        el,
        { y: parallax * 0.5 },
        {
          y: -parallax * 0.5,
          ease: "none",
          scrollTrigger: {
            trigger: el,
            start: "top bottom",
            end: "bottom top",
            scrub: 0.7,
          },
        },
      );
    }, el);

    return () => ctx.revert();
  }, [parallax]);

  const handleMouseMove = (e: React.MouseEvent<HTMLDivElement>) => {
    if (
      prefersReducedMotion() ||
      (typeof window !== "undefined" &&
        window.matchMedia("(pointer: coarse)").matches)
    ) {
      return;
    }
    const rect = e.currentTarget.getBoundingClientRect();
    const nx = ((e.clientX - rect.left) / rect.width - 0.5) * 14;
    const ny = ((e.clientY - rect.top) / rect.height - 0.5) * 14;
    setOffset({ x: nx, y: ny });
  };

  return (
    <div
      ref={stageRef}
      className={`sculpture-stage sculpture-stage--${variant} ${className}`.trim()}
      onMouseMove={handleMouseMove}
      onMouseLeave={() => setOffset({ x: 0, y: 0 })}
    >
      <img
        src={src}
        alt={alt}
        loading={eager ? "eager" : "lazy"}
        decoding="async"
        className="sculpture-img"
        style={{
          transform: `translate3d(${offset.x}px, ${offset.y}px, 0)`,
        }}
      />
    </div>
  );
}

export const SculpturalArtwork = AnimatedArtwork;

export function FluidMaterialArtwork({
  eager = false,
  className = "",
}: {
  eager?: boolean;
  className?: string;
}) {
  return (
    <AnimatedArtwork
      src="/artwork/homepage-recycling-loop.webp"
      alt="Cobalt blue fluid metallic ribbon sculpture with recycled polymer pellets and flakes"
      variant="float"
      eager={eager}
      className={className}
    />
  );
}

export function ArchitecturalArtwork({
  eager = false,
  className = "",
}: {
  eager?: boolean;
  className?: string;
}) {
  return (
    <AnimatedArtwork
      src="/artwork/07-material-data-architecture.webp"
      alt="Cobalt blue interlocking modular industrial architecture sculpture"
      variant="static"
      eager={eager}
      className={className}
    />
  );
}

export function CircularityArtwork({
  eager = false,
  className = "",
}: {
  eager?: boolean;
  className?: string;
}) {
  return (
    <AnimatedArtwork
      src="/artwork/12-circularity-knot.webp"
      alt="Cobalt blue continuous twisted circular ribbon sculpture representing closed-loop recovery"
      variant="orbit"
      eager={eager}
      className={className}
    />
  );
}

export function NetworkArtwork({
  eager = false,
  className = "",
}: {
  eager?: boolean;
  className?: string;
}) {
  return (
    <AnimatedArtwork
      src="/artwork/02-industrial-network.webp"
      alt="Cobalt blue 3D metallic node network sculpture representing AI compatibility matching"
      variant="float"
      eager={eager}
      className={className}
    />
  );
}

export interface PrincipleItem {
  code: string;
  title: string;
  description: string;
  artwork?: string;
  artworkAlt?: string;
}

/**
 * Scroll-driven sticky Core Design Principles section.
 * Left column stays sticky on desktop (>=960px) while the 4 sequential panels scroll past,
 * updating the oversized stage number (01 -> 04) and progress bar naturally.
 */
export function StickyPrinciples({
  label = "Project Objectives",
  title = "Core design principles",
  items,
}: {
  label?: string;
  title?: string;
  items: PrincipleItem[];
}) {
  const sectionRef = useRef<HTMLElement>(null);
  const [activeIndex, setActiveIndex] = useState(0);

  useEffect(() => {
    const root = sectionRef.current;
    if (!root || prefersReducedMotion()) return;

    const mm = gsap.matchMedia();
    mm.add("(min-width: 960px)", () => {
      const cards = gsap.utils.toArray<HTMLElement>(
        root.querySelectorAll(".sticky-principles__card"),
      );
      cards.forEach((card, idx) => {
        ScrollTrigger.create({
          trigger: card,
          start: "top 55%",
          end: "bottom 45%",
          onEnter: () => setActiveIndex(idx),
          onEnterBack: () => setActiveIndex(idx),
        });
      });
    });

    return () => mm.revert();
  }, [items.length]);

  const progress = ((activeIndex + 1) / items.length) * 100;

  return (
    <section ref={sectionRef} className="spread sticky-principles">
      <div className="sticky-principles__grid">
        <div className="sticky-principles__rail">
          <SectionLabel>{label}</SectionLabel>
          <h2>{title}</h2>
          <div className="sticky-principles__counter" aria-live="polite">
            <span className="sticky-principles__num">
              {items[activeIndex]?.code || "01"}
            </span>
            <span className="sticky-principles__total">
              / 0{items.length}
            </span>
          </div>
          <div
            className="scroll-progress"
            role="progressbar"
            aria-valuenow={activeIndex + 1}
            aria-valuemin={1}
            aria-valuemax={items.length}
          >
            <div
              className="scroll-progress__bar"
              style={{ width: `${progress}%` }}
            />
          </div>
          <div className="sticky-principles__mini-art artwork-container">
            <img
              src="/artwork/04-circular-processing.webp"
              alt=""
              className="artwork-image"
              loading="lazy"
              decoding="async"
            />
          </div>
        </div>

        <div className="sticky-principles__list">
          {items.map((item, idx) => {
            const isActive = idx === activeIndex;
            return (
              <article
                key={item.code}
                className={`sticky-principles__card ${isActive ? "is-active" : ""}`}
              >
                <div className="sticky-principles__card-head">
                  <span className="editorial-num">{item.code}</span>
                  <h3>{item.title}</h3>
                </div>
                <p>{item.description}</p>
                {item.artwork && (
                  <div className="sticky-principles__card-art artwork-container">
                    <img
                      src={item.artwork}
                      alt={item.artworkAlt || ""}
                      className="artwork-image"
                      loading="lazy"
                      decoding="async"
                    />
                  </div>
                )}
              </article>
            );
          })}
        </div>
      </div>
    </section>
  );
}

export interface TimelineStage {
  stage: string;
  title: string;
  summary: string;
  to: string;
  cta: string;
  artwork?: string;
}

/**
 * Scroll-driven sequential editorial panels (ScrollStack / ProcessTimeline).
 */
export function ProcessTimeline({ stages }: { stages: TimelineStage[] }) {
  return (
    <ol className="process-timeline">
      {stages.map((item, idx) => (
        <li key={item.stage} className="process-timeline__item">
          <ScrollReveal delayMs={idx * 55}>
            <div className="process-timeline__row">
              <div className="process-timeline__num" aria-hidden="true">
                {String(idx + 1).padStart(2, "0")}
              </div>
              <div className="process-timeline__body">
                <span className="kicker">{item.stage}</span>
                <h3>{item.title}</h3>
                <p>{item.summary}</p>
              </div>
              <div className="process-timeline__action">
                <EditorialCTA to={item.to} size="sm">
                  {item.cta}
                </EditorialCTA>
              </div>
            </div>
          </ScrollReveal>
        </li>
      ))}
    </ol>
  );
}
