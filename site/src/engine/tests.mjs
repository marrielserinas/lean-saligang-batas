// tests.mjs — Charter structural tests (P10), mirroring
// Lang/Bill.charterTests verdict strings clause-for-clause.

export function adjacentIncreasing(keys) {
  for (let i = 1; i < keys.length; i++) if (!(keys[i - 1] < keys[i])) return false;
  return true;
}

export function dupScan(keys) {
  const seen = new Set(), dups = [];
  for (const k of keys) {
    if (seen.has(k) && !dups.includes(k)) dups.push(k);
    seen.add(k);
  }
  return dups;
}

export function charterTests(keys) {
  return [
    adjacentIncreasing(keys) ? "ok: numbering strictly increasing" : "flagged: numbering not strictly increasing",
    dupScan(keys).length === 0 ? "ok: no duplicate keys" : "flagged: duplicate keys present",
  ];
}
