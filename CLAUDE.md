# CLAUDE.md

This is the marketing team workspace for **EU MEGA phone**.

## Workspace structure

| Folder | Purpose |
|---|---|
| `_context/` | Brand foundation context files (brand voice guides, positioning, audience, etc.) |
| `_sop/` | Standard operating procedures for marketing workflows |
| `_templates/` | Reusable templates |
| All other folders | Destinations for finished outputs, organized by output type |

## Before starting any task

1. Read the brand voice guides in `_context/` — every output must follow them.
2. Load any additional `_context/` files that are directly relevant to the task. Don't load files that aren't needed.
3. Check `_sop/` for a procedure that covers the task, and follow it if one exists.
4. Check `_templates/` for a template that fits the output, and start from it if one exists.

## Saving outputs

- Save finished outputs in the folder that matches their type.
- Never save finished outputs in `_context/`, `_sop/`, or `_templates/`.

## Key rules

### Brand voice
- All outputs must follow the brand voice guides in `_context/`.

### Creating Claude skills
- Keep skills **brand-agnostic**.
- Skills define the **workflow and process only**.
- Never bake brand-specific details (name, tone, audience, products, messaging) into a skill.
- Skills must pull brand context from `_context/` **at runtime** so they stay reusable.

### Creating agents
- Keep agents **brand-agnostic**.
- Never hardcode brand-specific details into agent files.
- Agents must pull brand context from `_context/` **at runtime** so they stay reusable.
- Give each agent a **clear, non-overlapping role** to avoid conflicts. Before creating a new agent, check existing agents so responsibilities don't duplicate.
