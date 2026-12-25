## Slices and Append Pitfalls

> "`append` should not be seen as an immutable `add` to a slice."

### Core Concept

A Go slice is a (pointer, length, capacity) descriptor over a backing array. `append` returns a slice that **may or may not share** that backing array with the caller — it depends on the current capacity. This makes `append` ergonomically pleasant and operationally treacherous: most of the time the shortcut works, but the cases where it doesn't are silent data corruption.

The two rules that cover almost everything:

1. **Always assign the result of `append`** back to a variable. `append(s, x)` alone has no effect.
2. **Treat a slice as shared backing storage** whenever it crossed a function boundary or its capacity is non-obvious. When in doubt, allocate a fresh one.

### The classic Datadog mistake: appending tags

```go
// ❌ Subtle: both calls may write to the same backing array.
//    Depending on cap(tags), the second append overwrites "good" with "bad"
//    before the metric client has even read the first slice.
func observe(good, bad int, tags []string) {
    client.Incr("ok",  append(tags, "good"))
    client.Incr("bad", append(tags, "bad"))
}

// ✅ Force a fresh backing array on each call
client.Incr("ok",  append([]string{"good"}, tags...))
client.Incr("bad", append([]string{"bad"},  tags...))
```

This bug is hard to spot because tests pass: in unit tests the slice usually arrives with `cap == len`, so `append` allocates a new array. In production, slices come from pools or upstream allocations where `cap > len`, the backing array is reused, and the most recent `append` wins. Observability pipelines are the worst place for this because metric clients buffer.

### Pre-allocation: `make` length vs. capacity

```go
sliceWithLen := make([]int, 5)        // length 5, capacity 5, all zeros
sliceWithCap := make([]int, 0, 5)     // length 0, capacity 5

for i := 0; i < 5; i++ {
    sliceWithLen = append(sliceWithLen, i)
    sliceWithCap = append(sliceWithCap, i)
}

fmt.Println(sliceWithLen) // [0 0 0 0 0 0 1 2 3 4] — wrong
fmt.Println(sliceWithCap) // [0 1 2 3 4]             — what you wanted
```

`make([]T, n)` gives you `n` zero-valued elements; `make([]T, 0, n)` gives you an empty slice with capacity hint `n`. When the final length is known, use `make([]T, 0, n)` and `append` — never `make([]T, n)` followed by `append`.

### Sub-slicing keeps the backing array alive

```go
// ❌ Holds a giant []byte from a 100 MB read just to keep the 4-byte header.
//    The garbage collector can't reclaim the rest.
header := buf[:4]

// ✅ Copy to a fresh slice when the survivor outlives the source.
header := append([]byte(nil), buf[:4]...)
```

If a small sub-slice escapes to a long-lived caller (cache, return value, struct field) while the original slice goes out of scope, the original's backing array stays pinned. This is a slow memory leak — the heap grows over time and looks like a leak in something else.

### Full-slice expressions when you mean to bound capacity

```go
// ❌ Reader may append into trailing capacity that doesn't belong to them
func headers(buf []byte) []byte { return buf[:headerLen] }

// ✅ Cap the result at headerLen too — appending forces a new backing array
func headers(buf []byte) []byte { return buf[:headerLen:headerLen] }
```

The three-index slice `buf[low:high:max]` lets you set the capacity. Use it when handing out a sub-slice that the caller might `append` to.

### `copy` and `slices.Clone`

```go
// ✅ Defensive copy with `copy`
out := make([]T, len(src))
copy(out, src)

// ✅ Or `slices.Clone` (Go 1.21+)
out := slices.Clone(src)
```

`copy(dst, src)` copies `min(len(dst), len(src))` elements — make sure `dst` is sized first. `slices.Clone` is the modern one-liner.

### Range-loop variable capture (Go 1.21 and earlier)

```go
// ❌ Pre-Go-1.22: all goroutines see the last value because v is one variable
for _, v := range items {
    go func() { process(v) }()
}

// ✅ Rebind explicitly, or pass as a parameter
for _, v := range items {
    v := v
    go func() { process(v) }()
}

// ✅ Or pass it in
for _, v := range items {
    go func(v Item) { process(v) }(v)
}
```

Go 1.22 changed loop semantics so `v` is per-iteration. If the project's `go.mod` says `go 1.22` or later, the explicit rebind is no longer required — but the pattern survives in older code and is worth recognizing in review.

### Detection checklist

- A function takes `[]T` and `append`s to it inside, returning to the caller — flag and consider whether the caller's array is being mutated.
- `append(s, x)` whose result is not assigned — bug.
- `make([]T, n)` followed by `append` in the same function — almost always meant `make([]T, 0, n)`.
- A small slice retained long-term that originated as a sub-slice of a large buffer — flag for `slices.Clone`.
- A function returning a sub-slice without `[:high:high]` capacity bound when the caller might `append` — recommend the full-slice expression.

### Summary

1. **`append` may share or may copy.** Never rely on it allocating.
2. **Pass-in slices are shared backing storage.** Force a fresh array when handing them to anything that buffers (metrics clients, queues, goroutines).
3. **`make([]T, 0, n)`** when the size is known, never `make([]T, n)` then `append`.
4. **Sub-slices pin their parent's backing array.** Clone when the lifetime crosses scopes.
5. **Use full-slice expressions** (`s[a:b:b]`) to bound capacity at handoff.
6. **Always assign the result** of `append`.

**References:**
- [Golang tips and tricks — Slice append behavior](https://datadoghq.atlassian.net/wiki/spaces/CP/pages/3450930361/Golang+tips+and+tricks)
- [Go blog — Arrays, slices (and strings): The mechanics of 'append'](https://go.dev/blog/slices)
- [Go blog — Slices: usage and internals](https://go.dev/blog/slices-intro)
- [100 Go Mistakes — slice and append](https://100go.co/)
- [Go playground — the `observe(tags)` bug](https://go.dev/play/p/rHeWtKhw-Uo)
