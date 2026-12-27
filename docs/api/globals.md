# Host globals

These globals supplement the ECMAScript library. For network requests use [http.fetch](quack.md#httpfetch).

> Generated from the latest stable Quack SDK. [All guides](../README.md)

## AbortSignal

```ts
interface AbortSignal {
  readonly aborted: boolean
  /** The QuackError with the code "Cancelled", once aborted. */
  readonly reason: unknown
  /** Calls `f` once on abort, or right away if that has already happened. */
  onAbort(f: () => void): { dispose(): void }
  throwIfAborted(): void
}
```

Tells work that it should stop.

## console

Writes to log.txt of the extension in Quack's state folder.

### console.debug

```ts
debug(...values: unknown[]): void
```

### console.log

```ts
log(...values: unknown[]): void
```

### console.info

```ts
info(...values: unknown[]): void
```

### console.warn

```ts
warn(...values: unknown[]): void
```

### console.error

```ts
error(...values: unknown[]): void
```

## setTimeout

```ts
function setTimeout<A extends unknown[]>(f: (...args: A) => void, ms?: number, ...args: A): number
```

## clearTimeout

```ts
function clearTimeout(id: number | undefined): void
```
