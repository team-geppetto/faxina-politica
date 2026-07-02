// Deterministic circle packing — a faithful port of d3-hierarchy's front-chain
// `packSiblings` (Wang et al.), with no external dependency. Given circles that
// already carry a radius, it assigns each an (x, y) so that siblings are packed
// tightly without overlap. We deliberately drop d3's enclosing-circle step (it
// only recenters and needs a PRNG); callers recenter via `bounds()` instead,
// which keeps the layout fully deterministic and diff-stable.

export interface PackCircle {
  r: number;
  x: number;
  y: number;
}

interface FrontNode<T extends PackCircle> {
  _: T;
  next: FrontNode<T>;
  previous: FrontNode<T>;
}

function node<T extends PackCircle>(circle: T): FrontNode<T> {
  // `next`/`previous` are wired up by the caller immediately after creation.
  return { _: circle, next: null as unknown as FrontNode<T>, previous: null as unknown as FrontNode<T> };
}

/** Place circle `c` tangent to `a` and `b` (mutates c.x/c.y). */
function place(b: PackCircle, a: PackCircle, c: PackCircle): void {
  const dx = b.x - a.x;
  const dy = b.y - a.y;
  const d2 = dx * dx + dy * dy;
  if (d2) {
    let a2 = a.r + c.r;
    a2 *= a2;
    let b2 = b.r + c.r;
    b2 *= b2;
    if (a2 > b2) {
      const x = (d2 + b2 - a2) / (2 * d2);
      const y = Math.sqrt(Math.max(0, b2 / d2 - x * x));
      c.x = b.x - x * dx - y * dy;
      c.y = b.y - x * dy + y * dx;
    } else {
      const x = (d2 + a2 - b2) / (2 * d2);
      const y = Math.sqrt(Math.max(0, a2 / d2 - x * x));
      c.x = a.x + x * dx - y * dy;
      c.y = a.y + x * dy + y * dx;
    }
  } else {
    c.x = a.x + c.r;
    c.y = a.y;
  }
}

function intersects(a: PackCircle, b: PackCircle): boolean {
  const dr = a.r + b.r - 1e-6;
  const dx = b.x - a.x;
  const dy = b.y - a.y;
  return dr > 0 && dr * dr > dx * dx + dy * dy;
}

/** Squared distance from the origin of the weighted midpoint of a node pair. */
function score<T extends PackCircle>(n: FrontNode<T>): number {
  const a = n._;
  const b = n.next._;
  const ab = a.r + b.r;
  const dx = (a.x * b.r + b.x * a.r) / ab;
  const dy = (a.y * b.r + b.y * a.r) / ab;
  return dx * dx + dy * dy;
}

/**
 * Packs the given circles in place. Circles are packed in array order, so sort
 * by descending radius beforehand for a center-heavy layout (largest in the
 * middle). Mutates each circle's x/y.
 */
export function packSiblings<T extends PackCircle>(circles: T[]): T[] {
  const n = circles.length;
  if (n === 0) return circles;

  const c0 = circles[0];
  c0.x = 0;
  c0.y = 0;
  if (n === 1) return circles;

  const c1 = circles[1];
  c0.x = -c1.r;
  c1.x = c0.r;
  c1.y = 0;
  if (n === 2) return circles;

  place(c1, c0, circles[2]);

  let a = node(c0);
  let b = node(c1);
  let c = node(circles[2]);
  a.next = c.previous = b;
  b.next = a.previous = c;
  c.next = b.previous = a;

  pack: for (let i = 3; i < n; ++i) {
    place(a._, b._, circles[i]);
    c = node(circles[i]);

    // Walk the front-chain from both directions, nearest first, looking for the
    // closest circle that the new one would overlap.
    let j = b.next;
    let k = a.previous;
    let sj = b._.r;
    let sk = a._.r;
    do {
      if (sj <= sk) {
        if (intersects(j._, c._)) {
          b = j;
          a.next = b;
          b.previous = a;
          --i;
          continue pack;
        }
        sj += j._.r;
        j = j.next;
      } else {
        if (intersects(k._, c._)) {
          a = k;
          a.next = b;
          b.previous = a;
          --i;
          continue pack;
        }
        sk += k._.r;
        k = k.previous;
      }
    } while (j !== k.next);

    // No overlap — splice c into the chain between a and b.
    c.previous = a;
    c.next = b;
    a.next = b.previous = b = c;

    // Recompute the closest node pair to the centroid for the next placement.
    let aa = score(a);
    while ((c = c.next) !== b) {
      const ca = score(c);
      if (ca < aa) {
        a = c;
        aa = ca;
      }
    }
    b = a.next;
  }

  return circles;
}

export interface Bounds {
  minX: number;
  minY: number;
  maxX: number;
  maxY: number;
  width: number;
  height: number;
}

/** Axis-aligned bounding box of the packed circles (including their radii). */
export function bounds(circles: PackCircle[]): Bounds {
  let minX = Infinity;
  let minY = Infinity;
  let maxX = -Infinity;
  let maxY = -Infinity;
  for (const c of circles) {
    if (c.x - c.r < minX) minX = c.x - c.r;
    if (c.y - c.r < minY) minY = c.y - c.r;
    if (c.x + c.r > maxX) maxX = c.x + c.r;
    if (c.y + c.r > maxY) maxY = c.y + c.r;
  }
  if (!Number.isFinite(minX)) {
    return { minX: 0, minY: 0, maxX: 0, maxY: 0, width: 0, height: 0 };
  }
  return { minX, minY, maxX, maxY, width: maxX - minX, height: maxY - minY };
}
