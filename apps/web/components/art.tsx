import { useId } from "react";

export function Mark() {
  return <svg aria-hidden="true" width="34" height="36" viewBox="0 0 34 36" fill="currentColor">
    <path d="M17 1 34 10 17 19 0 10ZM0 14l15 8v13L0 27zm34 0-15 8v13l15-8z"/>
  </svg>;
}

// Exploded construction drawing. Three layers, no project data encoded.
export default function Art() {
  const id = useId();
  return <figure className="art" aria-hidden="true">
    <svg viewBox="0 0 420 375" fill="none" stroke="#1b2c29" strokeWidth="2">
      <defs>
        <pattern id={id} width="8" height="8" patternUnits="userSpaceOnUse" patternTransform="rotate(-62)">
          <path d="M0 0V8" strokeWidth="2"/>
        </pattern>
      </defs>
      <path strokeDasharray="3 5" strokeWidth="1.5" d="M210 6V370M12 107H408M12 257H408M34 108V258M386 108V258"/>
      {[150,75,0].map((y,i)=><g key={y} transform={'translate(0 '+y+')'}>
        <path fill="#1b2c29" d="M34 107v15l176 90 176-90v-15Z"/>
        <path fill={["#fffdf5","#a9bcad","#fffdf5"][i]} d="M34 107 210 17 386 107 210 197Z"/>
        <path fill={'url(#'+id+')'} d="M34 107 210 17 386 107 210 197Z"/>
        <path fill={i===2?"#ddff53":"#1b2c29"} d="M141 107 210 72 279 107 210 142Z"/>
        <path stroke="#fffdf5" strokeWidth="1" d="M210 198v13"/>
      </g>)}
      <path strokeDasharray="4 5" d="M210 142V370M34 107V270M386 107V270"/>
    </svg>
  </figure>;
}
