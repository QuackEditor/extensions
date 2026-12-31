# Manifest fields

Use [the manifest guide](../manifest.md) for a complete `quack.json`. A star in a path stands for a name you choose. Brackets mean an array item.

> Generated from the latest stable Quack SDK. [All guides](../README.md)

`object` · Required fields are `id`, `name`, `version`, `api` · Only listed fields are allowed

## $schema

`string`

## id

`string` · publisher.name, in lowercase. Settings and storage belong to it, so don't change it · `pattern` `^[a-z][a-z0-9-]*(\.[a-z][a-z0-9-]*)+$` · `maxLength` `64`

## name

`string` · `minLength` `1` · `maxLength` `40`

## version

`string` · `pattern` `^[0-9]+\.[0-9]+\.[0-9]+$`

## description

`string`

## author

`string` · `maxLength` `120`

## license

`string` · `maxLength` `120`

## categories

`array` · `maxItems` `10`

## categories[]

`string` · `minLength` `1` · `maxLength` `40`

## icon

`string` · Path to a PNG or JPEG in the repository · `maxLength` `255`

## screenshots

`array` · `maxItems` `3`

## screenshots[]

`string` · `minLength` `1` · `maxLength` `255`

## api

`1`, `2`, `3`, `4`, `5`, `6`, `7`, `8`, `9`, `10`, `11`, `12`, `13`, `14`, `15`, `16`

## inlineHints

`true` · Provide inline completions when selected in project settings

## main

`string` · The file that exports activate. Leave it out if the extension only adds file associations, language servers, snippets or themes · `pattern` `\.ts$`

## fileAssociations

`object` · API 4. Map lowercase suffixes to built-in syntax names without running code · Names must match `^\.[a-z0-9_+-]{1,32}$` · `minProperties` `1` · `maxProperties` `100`

### fileAssociations.*

`"ada"`, `"assembly"`, `"c"`, `"c#"`, `"c++"`, `"clojure"`, `"cobol"`, `"css"`, `"dart"`, `"delphi"`, `"desktop entry"`, `"dockerfile"`, `"editorconfig"`, `"elixir"`, `"elm"`, `"erlang"`, `"f#"`, `"fortran"`, `"gdscript"`, `"git config"`, `"gleam"`, `"glsl"`, `"go"`, `"go checksums"`, `"go module"`, `"groovy"`, `"haskell"`, `"html"`, `"ini"`, `"java"`, `"javascript"`, `"json"`, `"jsx"`, `"julia"`, `"kotlin"`, `"lisp"`, `"lua"`, `"makefile"`, `"markdown"`, `"matlab"`, `"mojo"`, `"nix"`, `"objective-c"`, `"ocaml"`, `"odin"`, `"perl"`, `"php"`, `"plain text"`, `"powershell"`, `"prolog"`, `"python"`, `"r"`, `"ruby"`, `"rust"`, `"scala"`, `"shell"`, `"solidity"`, `"sql"`, `"swift"`, `"systemd"`, `"toml"`, `"tsx"`, `"typescript"`, `"vba"`, `"visual basic"`, `"yaml"`, `"zig"`

## themes

`object` · API 3. Named palettes with overrides for any built-in theme. Up to 512 KiB for the manifest, including up to 64 KiB outside themes · Names must match `^[a-z][a-zA-Z0-9-]*$` · Names have a maximum length of `64` · `minProperties` `1` · `maxProperties` `512`

### themes.*

`object` · Required fields are `name`, `base`, `colors` · Only listed fields are allowed

### themes.*.name

`string` · `minLength` `1` · `maxLength` `64`

### themes.*.base

`"Quack"` or `"Monokai"` or `"Nord"` or `"Daylight"`

### themes.*.colors

`object` · Allowed names are `bg`, `pane`, `top`, `border`, `hover`, `active`, `lineBG`, `selection`, `fg`, `dim`, `muted`, `blue`, `teal`, `purple`, `green`, `gold`, `red`, `function`, `match`, `thumb`, `searchHit`, `gitNew`, `gitChanged`, `incoming` · `minProperties` `1`

### themes.*.colors.*

`string` · `pattern` `^#[a-fA-F0-9]{6}$`

## snippets

`object` · API 3. Snippets by lowercase file extension or * for all files · Names must match `^([*]|[a-z0-9_+-]+)$` · Names have a maximum length of `32` · `minProperties` `1`

### snippets.*

`object` · Names have a maximum length of `80` · `minProperties` `1`

### snippets.*.*

`string` · `minLength` `1`

## statusBar

`object` · API 10. Clickable counters updated by the extension or a background process · Names must match `^[a-z][a-zA-Z0-9-]*$` · `maxProperties` `12`

### statusBar.*

`object` · Required fields are `icon`, `command` · Only listed fields are allowed

### statusBar.*.icon

`"branch"`, `"check"`, `"clock"`, `"close"`, `"commit"`, `"dot"`, `"download"`, `"file"`, `"folder"`, `"info"`, `"merge"`, `"pencil"`, `"plus"`, `"search"`, `"tag"`, `"upload"`, `"warning"`

### statusBar.*.color

`"blue"`, `"green"`, `"purple"`, `"red"`, `"yellow"`

### statusBar.*.command

`string`

### statusBar.*.tooltip

`string` · `maxLength` `100`

### statusBar.*.priority

`integer` · Higher numbers stay visible longer

### statusBar.*.order

`integer` · Left to right, lowest first

### statusBar.*.process

`string` · ID in permissions.backgroundProcesses. Omit for ui.setStatusCounts

### statusBar.*.persistent

`boolean` · Count saved key and revision pairs. Requires a process

## commands

`object` · Names must match `^[a-z][a-zA-Z0-9-]*$` · `maxProperties` `100`

### commands.*

`object` · Required fields are `title` · Only listed fields are allowed

### commands.*.title

`string` · Shown in the command palette after the name of the extension · `minLength` `1` · `maxLength` `80`

### commands.*.icon

Built-in context menu icon, for example flask. Defaults to the native icon of a single sidebar view, otherwise the extension symbol

### commands.*.sidebar

`boolean` · API 14. List this command in the empty right sidebar with the extension icon. The handler opens a declared WebView on the right

### commands.*.menus

`array` · API 4. Show this command on right-click · `minItems` `1` · `uniqueItems` `true`

### commands.*.menus[]

`"file"`, `"folder"`, `"editor"`, `"selection"`, `"tab"`

### commands.*.when

`object` · Required fields are `extensions` · Only listed fields are allowed

### commands.*.when.extensions

`array` · `minItems` `1` · `maxItems` `100`

### commands.*.when.extensions[]

`string` · `pattern` `^\.[a-z0-9_+-]{1,32}$`

### commands.*.shortcut

`string` · A suggestion such as Ctrl+Alt+K or Ctrl+Alt+K S. It works only while nothing else has it, and the user can change it in Settings · `pattern` `^(((Ctrl\+(Alt\+)?|Alt\+)(Shift\+)?[A-Z0-9]|(Ctrl\+)?(Alt\+)?(Shift\+)?F([1-9]|1[0-2]))( (Ctrl\+)?(Alt\+)?(Shift\+)?[A-Z0-9])?)?$`

## webviews

`object` · Names must match `^[a-z][a-zA-Z0-9-]*$` · `minProperties` `1` · `maxProperties` `20`

### webviews.*

`object` · Required fields are `title`, `entry` · Only listed fields are allowed

### webviews.*.title

`string` · `minLength` `1` · `maxLength` `40`

### webviews.*.icon

API 16. Tab symbol or packaged transparent PNG at 18 logical pixels. Defaults to the extension icon

### webviews.*.entry

`string` · A self-contained HTML file in this extension, up to 1 MiB · `pattern` `[.]html$` · `maxLength` `255`

## views

`object` · Names must match `^[a-z][a-zA-Z0-9-]*$` · `maxProperties` `20`

### views.*

`object` · Required fields are `title` · Only listed fields are allowed

### views.*.title

`string` · Shown above the list in the sidebar, and in the command palette · `minLength` `1` · `maxLength` `40`

### views.*.shortcut

`string` · A suggestion such as Ctrl+Alt+K or Ctrl+Alt+K S. It works only while nothing else has it, and the user can change it in Settings · `pattern` `^(((Ctrl\+(Alt\+)?|Alt\+)(Shift\+)?[A-Z0-9]|(Ctrl\+)?(Alt\+)?(Shift\+)?F([1-9]|1[0-2]))( (Ctrl\+)?(Alt\+)?(Shift\+)?[A-Z0-9])?)?$`

### views.*.icon

API 11. Sidebar heading symbol or a small transparent PNG packaged with the extension. Shown at 18 logical pixels

### views.*.refreshOnFocus

`boolean` · Ask for the items again when the window gets the focus, at most once a minute

## languageServers

`object` · Language servers for files that Quack has none for. They need no code. The user installs the server · Names must match `^[a-z][a-zA-Z0-9-]*$` · `maxProperties` `10`

### languageServers.*

`object` · Required fields are `title`, `command`, `languages` · Only listed fields are allowed

### languageServers.*.title

`string` · Shown when the user clicks the language in the status bar · `minLength` `1` · `maxLength` `40`

### languageServers.*.command

`array` · The program and its arguments. It must speak LSP over its input and output, which often needs --stdio. Use a program name. Legacy ./name entries require explicit project selection. There is no shell. At most 300 bytes, all of which the user sees · `minItems` `1`

### languageServers.*.command[]

`string`

### languageServers.*.languages

`object` · Language IDs of LSP with their files, such as { "zig": [".zig"] } · Names must match `^[a-z][a-zA-Z0-9+#._-]*$` · Names have a maximum length of `40` · `minProperties` `1` · `maxProperties` `20`

### languageServers.*.languages.*

`array` · Lowercase extensions such as .zig, or whole file names such as Justfile · `minItems` `1` · `maxItems` `50`

### languageServers.*.languages.*[]

`string` · `pattern` `^(\.[^A-Z./\\\s]+|[^./\\\s][^/\\\s]*)$` · `minLength` `1` · `maxLength` `60`

### languageServers.*.projectFiles

`array` · Names of other files, such as build.zig.zon, whose changes on disk the server hears about · `maxItems` `50`

### languageServers.*.projectFiles[]

`string` · `pattern` `^[^/\\*]+$` · `minLength` `1` · `maxLength` `60`

### languageServers.*.initializationOptions

`object` · Sent to the server when it starts

### languageServers.*.settings

`object` · Answers to workspace/configuration, by section. Also sent once after the start

## permissions

`object` · Only listed fields are allowed

### permissions.clipboard

`"write"` · API 4. Copy text from a command. No clipboard reads

### permissions.documents

`"read"` or `"edit"` · Open documents. edit includes read

### permissions.project

`"read"` · Read files of the project. API 3 adds file and text searches. With document read, API 4 can read existing diagnostics

### permissions.hosts

`array` · Exact host names for https requests

### permissions.hosts[]

`string` · `pattern` `^[a-z0-9.-]+$`

### permissions.git

`"read"` or `"checkout"` · read gives the names of branches and remotes. With project read, API 3 can list changed paths and API 4 can read diffs. checkout can fetch and switch branches and show the push review

### permissions.commands

`array` · Commands of Quack for ctx.run. The user sees their names · `uniqueItems` `true`

### permissions.commands[]

`"addCursorAbove"`, `"addCursorBelow"`, `"deleteLine"`, `"duplicateLineDown"`, `"duplicateLineUp"`, `"expandSelection"`, `"find"`, `"findInProject"`, `"findNext"`, `"findPrevious"`, `"goBack"`, `"goForward"`, `"goToLastEdit"`, `"goToLine"`, `"goToMatchingBracket"`, `"goToSymbol"`, `"indentWithSpaces"`, `"indentWithTabs"`, `"insertLineAbove"`, `"insertLineBelow"`, `"joinLines"`, `"lastTab"`, `"lowercase"`, `"moveLineDown"`, `"moveLineUp"`, `"newTab"`, `"nextChangedFile"`, `"nextGitChange"`, `"nextTab"`, `"previousChangedFile"`, `"previousGitChange"`, `"previousTab"`, `"quickOpen"`, `"redo"`, `"reopenTab"`, `"replace"`, `"revealFile"`, `"save"`, `"saveAll"`, `"selectAll"`, `"selectAllOccurrences"`, `"selectBrackets"`, `"selectLine"`, `"selectNextOccurrence"`, `"shrinkSelection"`, `"sortLinesAscending"`, `"sortLinesDescending"`, `"splitSelection"`, `"switchTest"`, `"toggleBranchPanel"`, `"toggleComment"`, `"toggleFileBlame"`, `"toggleGitView"`, `"toggleLineBlame"`, `"toggleProblems"`, `"toggleWordWrap"`, `"trimWhitespace"`, `"undo"`, `"uppercase"`

### permissions.backgroundProcesses

`object` · API 9. Map a declared process ID to its TypeScript handler. May keep working after the view or editor closes · `maxProperties` `10`

### permissions.backgroundProcesses.*

`string` · `pattern` `[.]ts$`

### permissions.processes

`object` · API 7. Interactive JSON lines programs scoped to an open WebView. Each runs with the user's full access · Names must match `^[a-z][a-zA-Z0-9-]*$` · `maxProperties` `10`

### permissions.processes.*

`array` · `minItems` `1`

### permissions.processes.*[]

`string`

### permissions.executables

`array` · API 15. Request permission to run each named executable with arbitrary arguments. Requires separate approval per project · `maxItems` `10` · `uniqueItems` `true`

### permissions.executables[]

`string` · `pattern` `^[a-zA-Z0-9_]([a-zA-Z0-9_+.-]*[a-zA-Z0-9_+-])?$`

### permissions.programs

`object` · Programs for ctx.exec, each as a list with the program and its arguments. The user sees all of it. Use a name on PATH, or ./name for a file in the project. There is no shell. At most 300 bytes each · Names must match `^[a-z][a-zA-Z0-9-]*$` · `maxProperties` `10`

### permissions.programs.*

`array` · `minItems` `1`

### permissions.programs.*[]

`string`

### permissions.targets

`object` · API 2. A fixed command with one {file} or {directory} argument and optionally {names} or {segments} for an anchored filter · Names must match `^[a-z][a-zA-Z0-9-]*$` · `maxProperties` `10`

### permissions.targets.*

`array` · `minItems` `2`

### permissions.targets.*[]

`string`

### permissions.formatters

`array` · API 2. Ordered formatters that read a draft on stdin and print code to stdout · `maxItems` `10`

### permissions.formatters[]

`object` · Required fields are `name`, `files`, `command` · Only listed fields are allowed

### permissions.formatters[].name

`string` · `maxLength` `40`

### permissions.formatters[].files

`array` · `minItems` `1` · `maxItems` `100`

### permissions.formatters[].files[]

`string`

### permissions.formatters[].command

`array` · `minItems` `1`

### permissions.formatters[].command[]

`string`

### permissions.formatters[].config

`array` · `maxItems` `50`

### permissions.formatters[].config[]

`string`

### permissions.formatters[].range

`array`

### permissions.formatters[].range[]

`string`

### permissions.formatters[].local

`boolean` · Legacy flag. Users must explicitly select project executables

### permissions.formatters[].fragment

`boolean`

### permissions.customPrograms

`object` · Programs for ctx.exec that the user types in once for each project, such as a build command. The value is a title for the field · Names must match `^[a-z][a-zA-Z0-9-]*$` · `maxProperties` `10`

### permissions.customPrograms.*

`string` · `minLength` `1` · `maxLength` `40`

### permissions.accounts

`object` · Services that the user can sign in to. Quack keeps the token and adds it to requests · Names must match `^[a-z][a-zA-Z0-9-]*$` · `maxProperties` `10`

### permissions.accounts.*

`object` · Required fields are `title` · Only listed fields are allowed

### permissions.accounts.*.title

`string` · `minLength` `1` · `maxLength` `40`

### permissions.accounts.*.server

`string` · The API's host name with an optional port. Without it, the user enters one

### permissions.accounts.*.apiKey

`object` · API 8. Quack stores a bearer key shared across projects. Each project must approve automatic POST requests to these exact HTTPS paths · Required fields are `post` · Only listed fields are allowed

### permissions.accounts.*.apiKey.post

`array` · `minItems` `1` · `maxItems` `8` · `uniqueItems` `true`

### permissions.accounts.*.apiKey.post[]

`string` · `pattern` `^/[a-zA-Z0-9._~-]+(/[a-zA-Z0-9._~-]+)*$` · `maxLength` `160`

### permissions.accounts.*.whoami

`object` · A GET request that tells whose token it is · Required fields are `path`, `name` · Only listed fields are allowed

### permissions.accounts.*.whoami.path

`string` · `pattern` `^/`

### permissions.accounts.*.whoami.name

`string` · The field of the JSON response with the account name

### permissions.accounts.*.auth

`"bearer"` or `"token"` or `"private-token"` · How to send the token: Authorization: Bearer, Authorization: token, or Private-Token. bearer by default

### permissions.accounts.*.tokenCommand

`array` · A program that prints a token, if the user chooses it. {account} and {server} are replaced. At most 60 bytes in all, without spaces in an argument · `minItems` `1` · `maxItems` `12`

### permissions.accounts.*.tokenCommand[]

`string`

### permissions.accounts.*.gitServer

`string` · Offer the login that Git has for this server. It must be the server itself or the end of its name, such as example.com for api.example.com, or {server} if the user enters the server

### permissions.accounts.*.write

`boolean` · Allow ctx.send. The user confirms every request

## Conditional requirements

The schema also checks combinations of fields. See [API versions and entry points](../manifest.md#entry-points).

```json
{
  "if": {
    "required": [
      "main"
    ]
  },
  "then": {
    "anyOf": [
      {
        "required": [
          "inlineHints"
        ]
      },
      {
        "required": [
          "commands"
        ]
      },
      {
        "required": [
          "views"
        ]
      }
    ]
  },
  "else": {
    "properties": {
      "permissions": {
        "maxProperties": 0
      }
    },
    "anyOf": [
      {
        "required": [
          "fileAssociations"
        ]
      },
      {
        "required": [
          "languageServers"
        ]
      },
      {
        "required": [
          "snippets"
        ]
      },
      {
        "required": [
          "themes"
        ]
      }
    ],
    "not": {
      "anyOf": [
        {
          "required": [
            "commands"
          ]
        },
        {
          "required": [
            "views"
          ]
        }
      ]
    }
  },
  "allOf": [
    {
      "if": {
        "required": [
          "permissions"
        ],
        "properties": {
          "permissions": {
            "required": [
              "executables"
            ]
          }
        }
      },
      "then": {
        "properties": {
          "api": {
            "minimum": 15
          }
        }
      }
    },
    {
      "if": {
        "not": {
          "required": [
            "webviews"
          ],
          "properties": {
            "api": {
              "minimum": 14
            }
          }
        }
      },
      "then": {
        "properties": {
          "commands": {
            "additionalProperties": {
              "properties": {
                "sidebar": {
                  "const": false
                }
              }
            }
          }
        }
      }
    },
    {
      "if": {
        "required": [
          "statusBar"
        ]
      },
      "then": {
        "properties": {
          "api": {
            "minimum": 10
          }
        }
      }
    },
    {
      "if": {
        "required": [
          "permissions"
        ],
        "properties": {
          "permissions": {
            "required": [
              "backgroundProcesses"
            ]
          }
        }
      },
      "then": {
        "properties": {
          "api": {
            "minimum": 9
          },
          "permissions": {
            "required": [
              "processes"
            ]
          }
        }
      }
    },
    {
      "if": {
        "properties": {
          "api": {
            "maximum": 7
          }
        }
      },
      "then": {
        "properties": {
          "permissions": {
            "properties": {
              "accounts": {
                "additionalProperties": {
                  "not": {
                    "required": [
                      "apiKey"
                    ]
                  }
                }
              }
            }
          }
        }
      }
    },
    {
      "if": {
        "anyOf": [
          {
            "required": [
              "webviews"
            ]
          },
          {
            "required": [
              "permissions"
            ],
            "properties": {
              "permissions": {
                "required": [
                  "processes"
                ]
              }
            }
          }
        ]
      },
      "then": {
        "required": [
          "webviews",
          "main"
        ],
        "properties": {
          "api": {
            "minimum": 7
          }
        }
      }
    },
    {
      "if": {
        "required": [
          "inlineHints"
        ]
      },
      "then": {
        "required": [
          "main"
        ],
        "properties": {
          "api": {
            "minimum": 6
          }
        }
      }
    },
    {
      "if": {
        "properties": {
          "api": {
            "const": 1
          }
        }
      },
      "then": {
        "properties": {
          "permissions": {
            "not": {
              "anyOf": [
                {
                  "required": [
                    "targets"
                  ]
                },
                {
                  "required": [
                    "formatters"
                  ]
                }
              ]
            }
          }
        }
      }
    },
    {
      "if": {
        "properties": {
          "api": {
            "enum": [
              1,
              2
            ]
          }
        }
      },
      "then": {
        "not": {
          "anyOf": [
            {
              "required": [
                "themes"
              ]
            },
            {
              "required": [
                "snippets"
              ]
            }
          ]
        }
      }
    },
    {
      "if": {
        "properties": {
          "api": {
            "enum": [
              1,
              2,
              3
            ]
          }
        }
      },
      "then": {
        "not": {
          "required": [
            "fileAssociations"
          ]
        },
        "properties": {
          "permissions": {
            "not": {
              "required": [
                "clipboard"
              ]
            }
          },
          "commands": {
            "additionalProperties": {
              "not": {
                "anyOf": [
                  {
                    "required": [
                      "menus"
                    ]
                  },
                  {
                    "required": [
                      "when"
                    ]
                  }
                ]
              }
            }
          }
        }
      }
    }
  ]
}
```
