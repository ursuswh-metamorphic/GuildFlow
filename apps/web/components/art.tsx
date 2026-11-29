"use client";
import { useEffect, useRef } from "react";
import { drawPrint } from "../lib/print";
export default function Art() {
  const ref = useRef<HTMLCanvasElement>(null);
  useEffect(() => {
    drawPrint(ref.current, "assembly");
  }, []);
  return (
    <figure className="art">
      <canvas
        ref={ref}
        role="img"
        aria-label="Original isometric survey model in slate blue and citron"
      />
      <figcaption>GuildFlow / Independent work</figcaption>
    </figure>
  );
}
