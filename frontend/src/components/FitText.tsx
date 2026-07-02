import { useLayoutEffect, useRef, type ReactNode } from "react";

interface Props {
  children: ReactNode;
  className?: string;
}

/**
 * Escala o conteúdo para caber na largura disponível, sempre em **uma linha**,
 * evitando que valores longos (ex.: custo público, contagens grandes) quebrem ou
 * estourem o painel lateral do carrossel.
 *
 * Usa `transform: scale()` em vez de mexer no `font-size`: o transform é puramente
 * visual e **não altera o box de layout**, então reduzir a escala não dispara de
 * volta o `ResizeObserver` (evita laço). Só encolhe — nunca passa do tamanho base
 * definido no CSS. Reage a mudanças de largura do painel e do próprio conteúdo
 * (o número anima/conta a cada frame).
 */
export function FitText({ children, className }: Props) {
  const boxRef = useRef<HTMLSpanElement>(null);
  const innerRef = useRef<HTMLSpanElement>(null);

  useLayoutEffect(() => {
    const box = boxRef.current;
    const inner = innerRef.current;
    if (!box || !inner) return;

    const fit = () => {
      const available = box.clientWidth;
      const needed = inner.offsetWidth; // largura de layout, imune ao transform
      const scale = needed > 0 && available > 0 ? Math.min(1, available / needed) : 1;
      inner.style.transform = scale < 1 ? `scale(${scale})` : "";
    };

    fit();
    const observer = new ResizeObserver(fit);
    observer.observe(box);
    observer.observe(inner);
    return () => observer.disconnect();
  }, []);

  return (
    <span
      ref={boxRef}
      className={className}
      style={{ display: "block", overflow: "hidden", whiteSpace: "nowrap" }}
    >
      <span
        ref={innerRef}
        style={{ display: "inline-block", transformOrigin: "left center", willChange: "transform" }}
      >
        {children}
      </span>
    </span>
  );
}
