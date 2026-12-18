"use client";
import {
  useEffect,
  useRef,
  useState,
  type ReactNode,
  type FormEvent,
} from "react";
export function Json({ value }: { value: unknown }) {
  return <pre>{JSON.stringify(value, null, 2)}</pre>;
}
export function Detail({
  title,
  children,
}: {
  title: string;
  children: ReactNode;
}) {
  return (
    <details>
      <summary>{title}</summary>
      <div className="details-body">{children}</div>
    </details>
  );
}
export function Panel({
  title,
  children,
  className = "",
  id,
}: {
  id?: string;
  title: string;
  children: ReactNode;
  className?: string;
}) {
  return (
    <section id={id} className={`paper ${className}`}>
      <h2>{title}</h2>
      {children}
    </section>
  );
}
export function Feedback({ error }: { error: unknown }) {
  return error ? (
    <p role="alert" className="error">
      {error instanceof Error ? error.message : "Request failed"}
    </p>
  ) : null;
}
export function Form({
  title,
  onSubmit,
  children,
  submit = "Save",
  confirmation = false,
  successMessage = "Saved. Read the updated status before continuing.",
  disabled = false,
}: {
  title: string;
  onSubmit: (data: FormData) => Promise<unknown>;
  children: ReactNode;
  submit?: string;
  confirmation?: boolean;
  successMessage?: string | false;
  disabled?: boolean;
}) {
  const [busy, setBusy] = useState(false),
    [error, setError] = useState<unknown>(),
    [done, setDone] = useState(false);
  async function save(e: FormEvent<HTMLFormElement>) {
    e.preventDefault();
    const data = new FormData(e.currentTarget);
    if (confirmation && !window.confirm("Submit the reviewed change?")) return;
    setBusy(true);
    setError(undefined);
    setDone(false);
    try {
      await onSubmit(data);
      setDone(true);
    } catch (e) {
      setError(e);
    } finally {
      setBusy(false);
    }
  }
  return (
    <form onSubmit={save}>
      <h3>{title}</h3>
      <fieldset disabled={busy || disabled}>
        {children}
        <button className="primary" type="submit">
          {busy ? "Saving…" : submit}
        </button>
      </fieldset>
      <Feedback error={error} />
      {done && successMessage && <p role="status">{successMessage}</p>}
    </form>
  );
}
export function Field({
  label,
  name,
  list,
  type = "text",
  value,
  required = true,
  children,
}: {
  label: string;
  name: string;
  list?: string;
  type?: string;
  value?: string;
  required?: boolean;
  children?: ReactNode;
}) {
  return (
    <label className="field">
      {label}
      {children ? (
        <select name={name} required={required} defaultValue={value}>
          {children}
        </select>
      ) : type === "textarea" ? (
        <textarea name={name} defaultValue={value} required={required} />
      ) : (
        <input
          name={name}
          list={list}
          type={type}
          defaultValue={value}
          required={required}
          autoComplete="off"
        />
      )}
    </label>
  );
}
export const text = (d: FormData, k: string) => String(d.get(k) || "");
export function json<T>(d: FormData, k: string): T {
  return JSON.parse(text(d, k));
}
export function Dialog({
  title,
  close,
  children,
}: {
  title: string;
  close: () => void;
  children: ReactNode;
}) {
  const ref = useRef<HTMLDialogElement>(null);
  useEffect(() => {
    const focus = document.activeElement as HTMLElement;
    const el = ref.current!;
    el.showModal();
    return () => {
      el.close();
      if (focus?.isConnected) focus.focus();
    };
  }, []);
  return (
    <dialog
      ref={ref}
      onCancel={(e) => {
        e.preventDefault();
        close();
      }}
      aria-labelledby="dialog-title"
    >
      <div className="sheet-top">
        <span className="kicker">GuildFlow / Review</span>
        <button className="quiet" onClick={close}>
          Close ×
        </button>
      </div>
      <h2 id="dialog-title">{title}</h2>
      {children}
    </dialog>
  );
}
