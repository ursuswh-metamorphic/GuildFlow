import { units } from "../lib/api";

export function Exact({value}:{value:string}) {
  return <span className="exact-units">{units(value).split(",").map((group,i)=>
    <span key={i}>{i>0 && <>,<wbr/></>}<span style={{whiteSpace:"nowrap"}}>{group}</span></span>)}</span>;
}
