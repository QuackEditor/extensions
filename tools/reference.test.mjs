import assert from 'node:assert/strict'
import { execFileSync } from 'node:child_process'
import { mkdtempSync, readFileSync, rmSync, writeFileSync } from 'node:fs'
import { tmpdir } from 'node:os'
import { join } from 'node:path'
import { test } from 'node:test'
import { fileURLToPath } from 'node:url'

test('generate the public SDK, including nested fields and examples', t => {
  const dir = mkdtempSync(join(tmpdir(), 'quack-reference-'))
  t.after(() => rmSync(dir, { recursive: true, force: true }))
  const out = join(dir, 'api')
  const write = (name, body) => writeFileSync(join(dir, name), body)
  const read = page => readFileSync(join(out, page + '.md'), 'utf8')
  const generate = () => execFileSync(process.execPath, [
    fileURLToPath(new URL('./reference.mjs', import.meta.url)), dir, out
  ], { stdio: 'pipe' })
  write('quack.d.ts', `
    declare module "quack" {
      export type Answer = "yes" | "no"
      export interface CommandContext {
        /** Ask a question. */
        pick<T>(items: readonly T[]): Promise<T | undefined>
      }
      export namespace documents {
        /**
         * Edit a draft.
         * @param path relative path
         * @throws QuackError "StaleDocument"
         * @example
         * const path = "notes.txt"
         * await documents.edit(path)
         */
        function edit(path: string): Promise<void>
      }
    }
    declare module "quack/test" {
      export const editor: { readonly notices: readonly string[] }
    }`)
  write('globals.d.ts', 'declare const console: { info(value: unknown): void }')
  write('manifest.schema.json', JSON.stringify({
    required: ['name'], properties: {
      name: { type: 'string', maxLength: 40 },
      colors: { propertyNames: { enum: ['bg', 'lineBG'] }, minProperties: 1 },
      snippets: { propertyNames: { minLength: 1, maxLength: 80 } },
      commands: { additionalProperties: { properties: { title: { type: 'string' } } } }
    }
  }))
  generate()
  const original = read('quack')
  assert.match(original, /### documents.edit\n\n```ts\nfunction edit\(path: string\): Promise<void>/)
  assert.match(original, /`path` relative path/)
  assert.match(original, /StaleDocument/)
  assert.match(original, /const path = "notes.txt"\nawait documents.edit\(path\)/)
  assert.match(read('context'), /### ctx.pick[\s\S]+pick<T>/)
  assert.match(read('types'), /type Answer = "yes" \| "no"/)
  assert.match(read('test'), /### editor.notices/)
  assert.match(read('globals'), /### console.info/)
  assert.match(read('manifest'), /Allowed names are `bg`, `lineBG`/)
  assert.match(read('manifest'), /Names have a maximum length of `80`/)
  assert.doesNotMatch(read('manifest'), /undefined/)
  assert.match(read('manifest'), /`maxLength` `40`[\s\S]+### commands\.\*\.title/)
  generate()
  assert.equal(read('quack'), original)
  write('quack.d.ts', 'declare module "quack" { export namespace broken {')
  assert.throws(generate, /expected/)
  assert.equal(read('quack'), original)
})
