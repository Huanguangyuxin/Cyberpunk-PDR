// Range responses describe offsets in the stored bundle. Entity bytes are counted
// after HTTP decoding, so compressed Content-Length is not an entity-size check.
export function bundleResponseKind(response, byteLength, range, entry) {
  if (response.status === 206) {
    const value = response.headers.get('content-range') ?? '';
    const match = /^bytes (\d+)-(\d+)\/(\d+)$/i.exec(value);
    if (!match) return 'incomplete';
    const [first, last, total] = match.slice(1).map(Number);
    if (![first, last, total].every(Number.isSafeInteger) || first > last || last >= total || byteLength !== last - first + 1) return 'incomplete';
    if (entry && first === range.offset && byteLength === range.length) return 'entry';
    return first === 0 && byteLength === total ? 'whole' : 'incomplete';
  }
  if (response.status !== 200 || byteLength === 0) return 'incomplete';
  const length = response.headers.get('content-length');
  const coding = response.headers.get('content-encoding');
  if ((!coding || coding === 'identity') && length !== null && Number(length) !== byteLength) return 'incomplete';
  return 'whole';
}
