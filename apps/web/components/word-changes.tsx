// Preserve punctuation and whitespace. Compare the passage between matching
// boundaries in linear time, without inferring intent or legal obligations.
function tokens(value: string) {
  return value.match(/[\p{L}\p{M}\p{N}]+|\s+|[^\s\p{L}\p{M}\p{N}]/gu) ?? [];
}

export function WordChanges({ before, after, labels }: {
  before: string | undefined;
  after: string;
  labels: [string, string];
}) {
  const left = tokens(before ?? "");
  const right = tokens(after);
  let start = 0, end = 0;
  const length = Math.min(left.length, right.length);
  while (start < length && left[start] === right[start]) start++;
  while (end < length - start && left.at(-1-end) === right.at(-1-end)) end++;

  const kind = before === undefined ? "Prior text unavailable"
    : before === after ? "Unchanged"
    : start + end === left.length ? "Text added"
    : start + end === right.length ? "Text removed"
    : "Wording revised";

  return (
    <div style={{ overflowWrap: "anywhere" }}>
      <p className="kicker">{kind}</p>
      <div className="diff">
        {[left, right].map((words, i) => {
          const value = i ? after : before;
          const changed = words.slice(start, words.length - end).join("");
          return (
            <section key={i}>
              <strong>{labels[i]}</strong>
              <p style={{whiteSpace:"pre-wrap"}}>
                {value === undefined ? "Unavailable" :
                  before === undefined || !changed ? value : <>
                    {words.slice(0, start).join("")}
                    <mark style={{background:i ? "var(--signal)" : "#ffebcd",color:"var(--night)"}}>{changed}</mark>
                    {words.slice(words.length - end).join("")}
                  </>}
              </p>
            </section>
          );
        })}
      </div>
    </div>
  );
}
