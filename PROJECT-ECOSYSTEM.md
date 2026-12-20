# 13-Project Collection — Global Registry

**Purpose:** Global, collection-level context for the 13 independent projects.
**Last reviewed:** 2026-12-20
**Status:** Initial registry; intentionally incomplete where project information has not been confirmed.

This document records the collection's identity and known relationships. It is not a substitute for each project's own repository, README, architecture, roadmap, or decisions.

## Collection principles

- The collection contains 13 independent projects inspired by the zodiac.
- Each project retains its own purpose, architecture, technology stack, repository, roadmap, and release decisions.
- Shared collection membership does not imply shared code, deployment, data, or runtime.
- Do not infer a project's purpose or repository mapping from its zodiac name.
- Unknown details remain explicitly **unknown** until confirmed by the owner or authoritative project documentation.
- VIRGO provides cross-project engineering operations and governance; it does not own the other projects' product direction.

## Project registry

The current 13-name set is taken from the profile README. The Gemini position is represented by **Didymoi**, per the owner's project naming decision.

| # | Collection name | Confirmed purpose / identity | Current knowledge state |
|---:|---|---|---|
| 1 | Aries | Not yet documented in this registry. | Unknown — owner confirmation required |
| 2 | Taurus | Planned local conversational AI assistant: a Jarvis-like study/work companion intended to support natural voice conversation, computer control, note capture and summarization, explanations, and coding assistance. | Concept known; requirements, boundaries, architecture, and repository mapping not yet established |
| 3 | Didymoi | Replaces the former Gemini name in the collection. Its product purpose is not yet documented here. | Name/relationship confirmed; purpose unknown |
| 4 | Cancer | Not yet documented in this registry. | Unknown — owner confirmation required |
| 5 | Leo | Not yet documented in this registry. | Unknown — owner confirmation required |
| 6 | Virgo | Cross-project engineering operations, repository governance, CI/CD, maintenance, quality/security checks, regression prevention, delivery verification, monitoring, and recovery support. | Product defined; implementation is at requirements and architecture stage |
| 7 | Libra | Not yet documented in this registry. | Unknown — owner confirmation required |
| 8 | Scorpio | Not yet documented in this registry. | Unknown — owner confirmation required |
| 9 | Sagittarius | Not yet documented in this registry. | Unknown — owner confirmation required |
| 10 | Capricorn | Not yet documented in this registry. | Unknown — owner confirmation required |
| 11 | Aquarius | Not yet documented in this registry. | Unknown — owner confirmation required |
| 12 | Pisces | Not yet documented in this registry. | Unknown — owner confirmation required |
| 13 | Ophiuchus | Not yet documented in this registry. | Unknown — owner confirmation required |

## Project boundaries and knowledge ownership

| Knowledge layer | Canonical location | Responsibility |
|---|---|---|
| Global collection context | This repository: `Rayenbouzaien/Rayenbouzaien` | Collection registry, project identities, high-level purposes, relationships, and cross-project context |
| VIRGO internal development knowledge | `Rayenbouzaien/virgo-knowledge` | VIRGO-only decisions, PStack, architecture work, roadmap, task state, evidence, and operational history; temporary development vault |
| VIRGO product and implementation | `Rayenbouzaien/virgo` | VIRGO requirements, architecture, source code, tests, configuration, and developer-facing documentation |
| Each other project's own repository | To be confirmed independently | That project's authoritative product requirements, architecture, implementation, tests, and roadmap |

VIRGO may consult this global registry to understand the collection. For safe operation, it should maintain only the minimum target-specific integration profile and operational evidence needed in its own system. It must not copy the entire global knowledge base into the VIRGO vault.

## Repository mapping

Repository names alone are not sufficient evidence of which zodiac project they implement. No repository-to-project mapping is asserted here unless confirmed by the owner or the repository's own authoritative documentation.

Maintain mappings only when verified, including:
- collection project name;
- canonical repository URL;
- repository role (product, library, experiment, archive, or other);
- owner/maintainer;
- lifecycle status;
- authoritative documentation location;
- date and evidence used to verify the mapping.

## Update protocol

When a project identity or purpose is clarified:
1. Update this registry with the owner's exact decision or a link to authoritative project documentation.
2. Keep confirmed facts separate from proposals and assumptions.
3. Add repository mappings only after verification.
4. Update the profile README only for concise, public-facing summaries; keep operational detail here or in the project's own repository.
5. Do not alter VIRGO's internal vault unless the change affects VIRGO's actual integration requirements or operating decisions.

## Current gaps

- Product purpose and status for Aries, Cancer, Leo, Libra, Scorpio, Sagittarius, Capricorn, Aquarius, Pisces, and Ophiuchus.
- A fuller product definition for Didymoi.
- Requirements and scope for Taurus.
- Verified mapping of collection projects to their canonical repositories.
- Confirmation of lifecycle states for all 13 projects.

These gaps are intentional. They must not be filled with guesses.
