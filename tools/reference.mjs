// Read the released SDK as data. Never load a compiler or run code from the release.
import { readFileSync, mkdirSync, writeFileSync } from 'node:fs'
import { join } from 'node:path'
import ts from 'typescript'

const [sdk, out = 'docs/api'] = process.argv.slice(2)
if (!sdk) throw Error('Usage: node tools/reference.mjs path/to/extensions/sdk [output]')
const read = file => readFileSync(join(sdk, file), 'utf8')
const pages = new Map()
const code = value => '`' + value + '`'
const fence = (text, lang = 'ts') => '```' + lang + '\n' + text + '\n```'
function page(name, title, lead) {
  const blocks = ['# ' + title, lead, '> Generated from the latest stable Quack SDK. [All guides](../README.md)']
  pages.set(name + '.md', blocks)
  return blocks
}

const api = page('quack', 'Quack API', 'Import these namespaces from `"quack"`. See also [command context](context.md) and [types and errors](types.md).')
const context = page('context', 'Command context', 'Quack passes `ctx` to a command or view action. See [commands](../commands.md) for a complete example.')
const types = page('types', 'Types and errors', 'Import types from `"quack"` with `import type`. Follow [the document guide](../documents.md) to use positions, ranges and revisions.')
const tests = page('test', 'Test API', 'Import helpers from `"quack/test"`. See [testing](../testing.md) for a working test.')
const globals = page('globals', 'Host globals', 'These globals supplement the ECMAScript library. For network requests use [http.fetch](quack.md#httpfetch).')

function source(name) {
  const file = ts.createSourceFile(name, read(name), ts.ScriptTarget.Latest, true)
  if (file.parseDiagnostics.length) throw Error(file.parseDiagnostics[0].messageText)
  return file.statements
}

// Keep examples intact, including template strings and multiline code.
function comments(node) {
  const doc = node.jsDoc?.[0]
  if (!doc) return []
  const blocks = [ts.getTextOfJSDocComment(doc.comment)]
  for (const tag of doc.tags || []) {
    const [label, ...rest] = tag.getText().replace(/\n\s*\* ?/g, '\n').trim().split(/\s+/)
    const text = rest.join(' ')
    switch (label) {
      case '@example': blocks.push(fence(ts.getTextOfJSDocComment(tag.comment).trim())); break
      case '@param': blocks.push('**Parameter** ' + code(rest[0]) + ' ' + rest.slice(1).join(' ')); break
      case '@returns': blocks.push('**Returns** ' + text); break
      case '@throws': blocks.push('**Throws** ' + text); break
      default: blocks.push(tag.getText().trim())
    }
  }
  return blocks.filter(Boolean)
}

function declaration(blocks, node, prefix = '') {
  if (ts.isImportDeclaration(node)) return
  const variable = ts.isVariableStatement(node)
  const item = variable ? node.declarationList.declarations[0] : node
  if (variable && node.declarationList.declarations.length !== 1) throw Error('Split declaration: ' + node.getText())
  const name = item.name?.text
  if (!name) throw Error('Unknown declaration: ' + node.getText())
  blocks.push((prefix ? '### ' : '## ') + prefix + name)
  const notes = comments(node)
  const children = ts.isModuleDeclaration(node) ? node.body.statements :
    variable && ts.isTypeLiteralNode(item.type) ? item.type.members :
    blocks === context ? node.members : null
  if (children) {
    blocks.push(...notes)
    for (const child of children) declaration(blocks, child, (blocks === context ? 'ctx' : name) + '.')
    return
  }
  const indent = node.getSourceFile().getLineAndCharacterOfPosition(node.getStart()).character
  const signature = node.getText().replace(new RegExp('\n {' + indent + '}', 'g'), '\n').replace(/^(export |declare )/, '')
  blocks.push(fence(signature), ...notes)
}

for (const mod of source('quack.d.ts')) {
  if (!ts.isModuleDeclaration(mod) || !['quack', 'quack/test'].includes(mod.name.text)) throw Error('Unexpected SDK module')
  const target = mod.name.text === 'quack' ? api : tests
  target.push(...comments(mod))
  for (const node of mod.body.statements) {
    const isType = ts.isInterfaceDeclaration(node) || ts.isTypeAliasDeclaration(node) || ts.isClassDeclaration(node)
    declaration(target === api && isType ? (node.name.text === 'CommandContext' ? context : types) : target, node)
  }
}
for (const node of source('globals.d.ts')) declaration(globals, node)

const schema = JSON.parse(read('manifest.schema.json'))
const manifest = page('manifest', 'Manifest fields', 'Use [the manifest guide](../manifest.md) for a complete `quack.json`. A star in a path stands for a name you choose. Brackets mean an array item.')
function describe(s) {
  const parts = []
  if (s.type) parts.push(code(s.type))
  if (s.enum) {
    const values = s.enum.map(v => code(JSON.stringify(v)))
    parts.push(values.join(values.length > 4 ? ', ' : ' or '))
  }
  if (s.const !== undefined) parts.push(code(JSON.stringify(s.const)))
  if (s.description) parts.push(s.description.replace(/\.$/, ''))
  if (s.required) parts.push('Required fields are ' + s.required.map(code).join(', '))
  if (s.additionalProperties === false) parts.push('Only listed fields are allowed')
  const names = s.propertyNames
  if (names?.pattern) parts.push('Names must match ' + code(names.pattern))
  if (names?.enum) parts.push('Allowed names are ' + names.enum.map(code).join(', '))
  if (names?.maxLength) parts.push('Names have a maximum length of ' + code(names.maxLength))
  for (const key of ['pattern', 'minItems', 'maxItems', 'minLength', 'maxLength', 'minProperties', 'maxProperties', 'uniqueItems']) {
    if (key in s) parts.push(code(key) + ' ' + code(s[key]))
  }
  return parts.join(' · ')
}

function fields(s, path) {
  manifest.push((path.includes('.') ? '### ' : '## ') + path, describe(s))
  for (const [name, child] of Object.entries(s.properties || {})) fields(child, path + '.' + name)
  if (typeof s.additionalProperties === 'object') fields(s.additionalProperties, path + '.*')
  if (s.items) fields(s.items, path + '[]')
}
manifest.push(describe(schema))
for (const [name, child] of Object.entries(schema.properties)) fields(child, name)
manifest.push('## Conditional requirements', 'The schema also checks combinations of fields. See [API versions and entry points](../manifest.md#entry-points).',
  fence(JSON.stringify({ if: schema.if, then: schema.then, else: schema.else, allOf: schema.allOf }, null, 2), 'json'))

// Fail on missing sections instead of silently publishing an incomplete reference.
for (const [name, blocks] of pages) {
  if (!blocks.some(b => b.startsWith('## '))) throw Error('Empty reference: ' + name)
}
mkdirSync(out, { recursive: true })
for (const [name, blocks] of pages) writeFileSync(join(out, name), blocks.join('\n\n') + '\n')
