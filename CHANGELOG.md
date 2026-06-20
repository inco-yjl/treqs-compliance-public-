# Changelog

## 1.7 (2026-03-27)

- Rework on `treqs create` by @oerich
  - refactoring
  - use of labels in templates
  - do not try to locate the templates folder in the installation folder, since it won't be available on PyPi

## 1.6.4 (2025-12-11)

- Make `outlinks` field optional in TTIM by @latiif

## 1.6.3 (2025-12-04)

- Support external element resolution by @latiif

## 1.6.2 (2025-10-31)

- Improve README.md by @latiif
- Automated deployment to PyPi by @latiif

## 1.6.1 (2025-08-11)

- provide better error messages for typical errors in ttim.yaml by @oerich

## 1.6.0 (2025-08-09)

- Discover plugins by group instead of name by @latiif

## 1.5.7 (2025-08-08)

- Support Python3.13 by @latiif

## 1.5.6 (2025-08-08)

- Enable XML parser recovery mode for more robust parsing of seemingly malformed files by @latiif

## 1.5.5 (2025-07-11)

- treqs check now respects falsy and truthy values of links by @latiif

## 1.5.4 (2025-07-09)

- treqs check now provides the number of findings by @oerich

## 1.5.3 (2025-06-29)

- Fix issue with redundant calls for processing inlinks.

## 1.5.2 (2025-06-27)

- Feature: Support multiple output formats for treqs commands by @TesfuTe
  - Introduced `--output` option with support for `table` (human-readable) and `json` formats
  - All relevant treqs CLI commands now adapt their output dynamically based on the selected mode

## 1.5.1 (2025-06-26)

- Feature: Safely follow symbolic links during directory traversal by @latiif
  - Detect and gracefully handle circular symlinks to prevent infinite loops or crashes

## 1.5.0 (2025-06-12)

- Feature: support specifying inlinks and making them mandatory by @latiif, @oerich
  - ``link`` is now deprecated, ``outlink`` should be used instead

## 1.4.0 (2025-05-22)

- Feature: Support nested `.treqs-ignore` files in subdirectories by @latiif

## 1.3.1 (2025-05-13)

- Expose treqs check and list_elements_strategy as top-level classes
- Moved system.exit from list_elements and check_elements to main

## 1.3.0 (2025-04-07)

- Expose treqs services (create, list, process) as top-level classes for easier external access and integration.

## 1.2.0 (2025-04-07)

- Check
  - Refactor: convert checking and logging into two distinct steps, so that a treqs UI can use method calls instead of parsing the CLI output (ongoing)
  - bug fix: show all occurances of duplicated IDs
 - Feature: Print number of files considered and time used.
- List
  - Refactor: Use a strategy pattern for logging output and unify the way that list works for both markdown table output and plantuml output
  - Testing: Increase test coverage and fix minor problems
  - Feature: Print number of files considered, number of items listed, and time used.
- General improvements
  - Fixed a problem where unit tests show a warning about files not being closed (by making sure that the files are closed in treqs create with templates)

## 1.1.1 (2025-03-14)

- Fix a bug with handling treqs-ignore, which caused treqs check to raise errors from test files on Windows by @TesfuTe

## 1.1.0 (2025-03-13)

- Allow to filter in treqs list by any attributes by @TesfuTe
- Allow to print version and this changelog by @oerich
- Allow to load plugins through extension point by @jinluy
- Allow to follow links recursively in treqs list with plantuml option by @oerich

## 1.0.1 (2024-11-20)

- Fix file traverser problems by @latiif

## 1.0.0 (2021-09-02)

Initial version after cleanup. by @grischal
