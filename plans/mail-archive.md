# Plan — A mail archive QM can own

**Status: stub. Nothing here is built or tested, and the decisions below are
open.**

**Stamped 2027-01-01.** What this page says of an outside product was read from
that product's own pages on that day. Re-read them before acting.

## What this is for

Mail exported from Outlook arrives as a PST file, which few programs read. This
plan keeps each PST safe, makes a copy in open formats, backs both up, and lets
the people allowed to read the mail search it.

## The rule it must meet

The corpus names no approved product for mail. It has a proposed licence rule,
[the open-license record](../records/DRAFT-open-license-exclusion-and-upstream-remediation.md):
every component that runs carries an OSI-approved or FSF-free license. Outlook
and Purview produce the export and are not part of the archive.

## The proposed steps

| Step | Tool | What happens |
|---|---|---|
| Export | Classic Outlook, or Purview for a whole organisation | The PST is exported with no password: `readpst` documents no way to open one |
| Archive | A SHA-256 manifest | Each PST is hashed on arrival and made read-only. Work is done on a copy |
| Convert | `readpst -e -D`, GPL-2.0 | Writes `.eml`, `.ics` and `.vcf` files, deleted items included |
| Back up | restic, BSD-2-Clause | Encrypted, with a copy off-site, a scheduled test restore, and the key stored apart from the backup |
| Access | Piler, GPL-3.0 | Imports the `.eml` files. Reached on the private network, with a login for each person |

QM writes one small command-line tool that runs the steps and compares message
counts before and after conversion.

**Mail, manifests and mailbox names stay out of every repository.** The tool's
code can be public.

## Considered, and not proposed

**Open Archiver** (AGPL-3.0) imports PST files directly. Its default setup runs
Meilisearch, whose license includes BUSL-1.1 parts, which the rule excludes.
Its audit log, retention and legal holds are in the paid edition. Its PST import
has open defects, such as
[embedded messages archived as 8-byte files](https://github.com/LogicLabs-OU/OpenArchiver/issues/475).

## To establish before building

- **`readpst` converts a real PST completely.** Its last release was in 2021.
  Compare folder counts, attachments and non-English text on one real file.
- **Piler controls and records who reads what.** Its access roles and audit log
  are unconfirmed, as are the licenses of its database and search engine.
- **A backup restores.** The plan rests on a test restore that has not been run.

## Decisions nobody has made

1. How many people need to search the mail? For one or two, Thunderbird can
   open the converted mail and no server is needed.
2. Whose mail is archived, and who may read it, client mail above all?
3. How long is mail kept, and who approves deleting it?
4. Where do the archive and its off-site copy live, and who holds the key?
5. Which repository holds the tool?

## What would make this plan wrong

The mail is needed only once, for one search. Then a read-only PST and its
backup are enough, and the conversion and the server are work nobody needed.

## Sources

[`readpst` manual](https://manpages.debian.org/bookworm/pst-utils/readpst.1.en.html) ·
[libpst](https://github.com/pst-format/libpst) ·
[Purview export](https://learn.microsoft.com/en-us/purview/edisc-search-export) ·
[restic](https://github.com/restic/restic) ·
[Piler](https://github.com/jsuto/piler) ·
[Open Archiver](https://github.com/LogicLabs-OU/OpenArchiver) ·
[Meilisearch license](https://github.com/meilisearch/meilisearch/blob/main/LICENSE)
