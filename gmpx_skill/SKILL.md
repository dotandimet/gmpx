---
name: gmpx
description: Read Gmail from the command line using the gmpx tool. Assumes gmpx is installed and authenticated.
---

Use `gmpx` to inspect Gmail. There are four commands: `list`, `search`, `read`, and `auth`.

## Commands

| Command                | Purpose                                     | Arguments / Options                            |
| ---------------------- | ------------------------------------------- | ---------------------------------------------- |
| `gmpx list`            | List recent messages (most recent first)    | `--limit N` (default 10), `--page-token TOKEN` |
| `gmpx search "QUERY"`  | Search using Gmail query syntax             | `--limit N` (default 10), `--page-token TOKEN` |
| `gmpx read MESSAGE_ID` | Print full headers + body of one message    | `MESSAGE_ID` (required, from the ID column)    |
| `gmpx auth`            | Authenticate and persist a token (run once) | —                                              |

You do not need `--help`; the table above is the full interface.

## Search query syntax

`search` accepts standard Gmail operators. Quote the whole query. Combine operators with spaces (AND) or `OR`.

```bash
gmpx search "from:substack.com newer_than:30d"     # sender + age
gmpx search "subject:invoice has:attachment"       # subject + attachments
gmpx search "from:(boss@work.com) is:unread"       # unread from a sender
gmpx search "newer_than:7d -category:promotions"   # exclude a category
gmpx search "after:2026/01/01 before:2026/02/01"   # explicit date range
```

Common operators: `from:`, `to:`, `subject:`, `is:unread`, `has:attachment`,
`label:`, `category:{primary,social,promotions,updates,forums}`,
`newer_than:Nd` / `older_than:Nd` (also `m`=month, `y`=year), `after:`/`before:` (YYYY/MM/DD).

## Workflow: search then read

`list` and `search` return a table whose **From** and **Subject** columns are
truncated with `…`. To get full sender addresses, subjects, and body text, copy
the `ID` and call `read`:

```bash
gmpx search "from:substack.com newer_than:30d" --limit 40   # 1. find messages
gmpx read 19eb55354b958801                                  # 2. read one fully
```

`read` outputs `Subject:` and `From:` headers followed by the plain-text body.
Subjects may be MIME-encoded (e.g. `=?UTF-8?q?...?=`).

## Pagination

Both `list` and `search` print a `Next page token:` line when more results
exist. Pass it back to fetch the next page:

```bash
gmpx search "from:substack.com" --limit 20
# Next page token: 17181754133276199816
gmpx search "from:substack.com" --limit 20 --page-token 17181754133276199816
```

## Tips

- The default `--limit` is only 10; raise it (e.g. `--limit 40`) when scanning a month of mail.
- An occasional `No result provided` line can be a transient glitch — just retry the same command.
- To process many messages, capture IDs from `search`, then loop `read` over them.
