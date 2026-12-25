import assert from 'node:assert/strict'
import { after, test } from 'node:test'
import { fileURLToPath } from 'node:url'
import { createServer } from 'vite'

// Use the frontend's own TypeScript loader without opening a listening port.
const vite = await createServer({
  root: fileURLToPath(new URL('../', import.meta.url)),
  configFile: false,
  server: { middlewareMode: true, ws: false, hmr: false, watch: null },
  optimizeDeps: { noDiscovery: true },
})
after(() => vite.close())
const { explainReference, rankPatterns, holdsReference, matchesReference, matchingExample } = await vite.ssrLoadModule('/src/lib/patternSearch.ts')
const pattern = (id, suffix) => ({
  id, handle: id + '#abcd', stub: 'abcd', hash: `sema:${id}#mh:SHA-256:abcd${suffix.repeat(60)}`,
})
const one = pattern('One', '0')
const other = pattern('Other', '1')
const search = (query) => rankPatterns([one, other], query).map((result) => result.pattern.id)

test('a prefix can be ambiguous and the full reference selects just one card', () => {
  assert.deepEqual(search('#abcd'), ['One', 'Other'])
  assert.deepEqual(search(one.handle), ['One'])
  assert.deepEqual(search(other.hash), ['Other'])
  assert.equal(matchesReference(one, 'One#mh:SHA-256:abcd'), true)
})

test('an incorrect full ID never becomes a name or short lookup', () => {
  assert.deepEqual(search('sema:#abcd'), [])
  assert.deepEqual(search(one.hash.slice(one.hash.indexOf('#'))), [])
  for (const ref of [one.hash.slice(0, -1) + '1', one.hash.slice(0, -1),
                     one.hash.replace('SHA-256', 'other'), 'One#', 'One#abcd#abcd', 'One#ffff']) {
    assert.deepEqual(search(ref), [], ref)
  }
})

test('ordinary text may contain a number sign', () => {
  const cards = [{ ...one, gloss: 'Close issue#42' }, other]
  for (const text of ['issue#42', 'F# parser', 'which C# library', 'main.py#L20 fails',
                      'issue #42 and issue #43', 'https://example.org/a#part-two', '#planning']) {
    assert.equal(holdsReference(cards, text), false, text)
  }
  assert.deepEqual(rankPatterns(cards, 'issue#42').map((r) => r.pattern.id), ['One'])
  for (const text of ['#abcd', 'One#abcd', 'Missing#abcd', 'What is One#abcd?', 'sema:One#',
                      'see #mh:SHA-256:abcd']) {
    assert.equal(holdsReference(cards, text), true, text)
  }
})

test('an ID of an earlier version gets the answer of the service', async (t) => {
  const asked = []
  const answer = (status, detail) => t.mock.method(globalThis, 'fetch', async (url) => {
    asked.push(url)
    return { status, json: async () => ({ detail }) }
  })
  answer(409, 'One#1111 matches an older version of this word.')
  assert.equal(await explainReference('One#1111'), 'One#1111 matches an older version of this word.')
  answer(404, "Pattern 'Missing' not found.")
  assert.equal(await explainReference('Missing#1111'), null)
  assert.deepEqual(asked, ['/api/patterns/One%231111', '/api/patterns/Missing%231111'])
})

test('a weakly related example does not speak for the user', () => {
  const hint = 'He keeps helping his way, even though she needs something else.'
  assert.equal(matchingExample(hint, ['keeping', 'someone', 'company']), undefined)
  assert.equal(matchingExample(hint, ['helping', 'needs']), hint)
  assert.equal(matchingExample(hint, ['helping']), hint)
  assert.equal(matchingExample(hint, []), undefined)
})

test('ordinary searches can still find partial names and mechanisms', () => {
  assert.deepEqual(search('Oth'), ['Other'])
  assert.equal(rankPatterns([{ ...one, mechanism: 'Reserve a place' }], 'reserve')[0].pattern.id, 'One')
})
