// Use the SDK preview's verified in-memory representation for single ranges.
// Its static-file fallback misreads both bytes=0-0 and suffix ranges in Vite 8.
export function routeVerifiedPreviewRanges(source) {
  const start = source.indexOf('async function preparePreviewHttpArtifacts(');
  if (start < 0) return source;
  const end = source.indexOf('\n}', start);
  const owner = source.slice(start, end);
  const match = /compression\.send\((request\d*), response, (body\d*)\);/.exec(owner);
  if (!match || !owner.includes('varyEncoding(response);')) throw new Error('Review ForgeaX preview range handling before starting the server.');
  const [, request, body] = match;
  const rangeBranch = `varyEncoding(response);
        if ((${request}.method === 'GET' || ${request}.method === 'HEAD') && ${request}.headers.range !== undefined &&
            ${request}.headers['if-range'] === undefined && ${request}.headers['if-none-match'] === undefined && ${request}.headers['if-modified-since'] === undefined) {
          response.setHeader('Cache-Control', 'no-store');
          return compression.send(${request}, response, ${body});
        }`;
  return source.slice(0, start)+owner.replace('varyEncoding(response);', rangeBranch)+source.slice(end);
}
