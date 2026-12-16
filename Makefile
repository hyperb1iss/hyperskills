# Hyperskills Plugin - Development Makefile
# ─────────────────────────────────────────────

.PHONY: all lint format check clean help stats install test test-validator test-deslop test-review-runner test-demo-reel test-github-wrapped validate-structure validate-frontmatter

# Colors (SilkCircuit palette)
PURPLE := \033[38;2;225;53;255m
CYAN := \033[38;2;128;255;234m
GREEN := \033[38;2;80;250;123m
YELLOW := \033[38;2;241;250;140m
RED := \033[38;2;255;99;99m
RESET := \033[0m

# File lists. Scoped to tracked files so node_modules and the gitignored
# research corpus never reach a linter; falls back to find outside a checkout.
# Mode 120000 is filtered because prettier errors on an explicitly-named
# symlink, and CLAUDE.md is a tracked symlink to AGENTS.md.
LS := git ls-files -s
NOLINK := awk '$$1 != "120000" { print $$4 }'
TRACKED_MD := ($(LS) '*.md' 2>/dev/null | $(NOLINK) || find . -name '*.md' -type f -not -path './node_modules/*')
TRACKED_JSON := ($(LS) '*.json' 2>/dev/null | $(NOLINK) || find . -name '*.json' -type f -not -path './node_modules/*')
TRACKED_YAML := ($(LS) '*.yml' '*.yaml' 2>/dev/null | $(NOLINK) || find . -name '*.y*ml' -type f -not -path './node_modules/*')

#─────────────────────────────────────────────
# Default target
#─────────────────────────────────────────────
all: check test
	@echo "$(GREEN)✓ All checks passed$(RESET)"

#─────────────────────────────────────────────
# Linting & Validation
#─────────────────────────────────────────────
lint: lint-json lint-yaml lint-md
	@echo "$(GREEN)✓ All lints passed$(RESET)"

lint-json:
	@echo "$(CYAN)→ Linting JSON files...$(RESET)"
	@find . -name "*.json" -type f | xargs -I {} sh -c 'jq empty {} 2>/dev/null || (echo "$(RED)✗ Invalid JSON: {}$(RESET)" && exit 1)'
	@echo "$(GREEN)  ✓ JSON valid$(RESET)"

lint-yaml:
	@echo "$(CYAN)→ Linting YAML files...$(RESET)"
	@if ! command -v yamllint >/dev/null 2>&1; then \
		echo "$(YELLOW)  ⚠ yamllint not installed — YAML NOT checked$(RESET)"; \
	elif [ -z "$$($(TRACKED_YAML))" ]; then \
		echo "$(YELLOW)  ⚠ no YAML files tracked — nothing checked$(RESET)"; \
	elif $(TRACKED_YAML) | xargs yamllint -d relaxed; then \
		echo "$(GREEN)  ✓ YAML valid$(RESET)"; \
	else \
		echo "$(RED)✗ YAML lint failed$(RESET)"; exit 1; \
	fi

lint-md:
	@echo "$(CYAN)→ Linting Markdown files...$(RESET)"
	@if ! command -v markdownlint >/dev/null 2>&1; then \
		echo "$(YELLOW)  ⚠ markdownlint not installed — Markdown NOT checked$(RESET)"; \
	elif $(TRACKED_MD) | xargs markdownlint --config .markdownlint.json; then \
		echo "$(GREEN)  ✓ Markdown valid$(RESET)"; \
	else \
		echo "$(RED)✗ Markdown lint failed$(RESET)"; exit 1; \
	fi

#─────────────────────────────────────────────
# Formatting
#─────────────────────────────────────────────
format: format-md format-json
	@echo "$(GREEN)✓ Formatting complete$(RESET)"

format-md:
	@echo "$(CYAN)→ Formatting Markdown files...$(RESET)"
	@$(TRACKED_MD) | xargs npx prettier --write \
		|| (echo "$(RED)✗ prettier failed$(RESET)" && exit 1)
	@echo "$(GREEN)  ✓ Markdown formatted$(RESET)"

format-json:
	@echo "$(CYAN)→ Formatting JSON files...$(RESET)"
	@$(TRACKED_JSON) | xargs npx prettier --write \
		|| (echo "$(RED)✗ prettier failed$(RESET)" && exit 1)
	@echo "$(GREEN)  ✓ JSON formatted$(RESET)"

format-check:
	@echo "$(CYAN)→ Checking format...$(RESET)"
	@{ $(TRACKED_MD); $(TRACKED_JSON); } | xargs npx prettier --check \
		|| (echo "$(RED)✗ Files need formatting$(RESET)" && exit 1)
	@echo "$(GREEN)  ✓ Format OK$(RESET)"

#─────────────────────────────────────────────
# Validation
#─────────────────────────────────────────────
check:
	@uv run scripts/validate_skills.py
	@uv run scripts/sync_metadata.py --check
	@uv run scripts/release.py check
	@echo "$(GREEN)✓ Plugin structure valid$(RESET)"

.PHONY: sync-metadata
sync-metadata:
	@uv run scripts/sync_metadata.py

validate-structure validate-frontmatter: check

test: test-validator test-deslop test-review-runner test-demo-reel test-github-wrapped test-eval-cases

test-validator:
	@uv run --python '>=3.11' --with 'pyyaml==6.0.3' python -m unittest discover -s tests -v

test-review-runner:
	@uv run --python ">=3.11" python -m unittest discover -s skills/cross-model-review/tests -v

test-deslop:
	@bash skills/deslop/scripts/selftest.sh

test-demo-reel:
	@bash skills/demo-reel/scripts/selftest.sh

test-github-wrapped:
	@bash skills/github-wrapped/scripts/selftest.sh

#─────────────────────────────────────────────
# Install — symlink skills into ~/.agents and ~/.claude
#─────────────────────────────────────────────
AGENTS_SKILLS := $(HOME)/.agents/skills
CLAUDE_SKILLS := $(HOME)/.claude/skills
REPO_SKILLS := $(abspath skills)

install:
	@printf "$(PURPLE)→ Installing hyperskills symlinks$(RESET)\n"
	@printf "$(CYAN)  source: $(REPO_SKILLS)$(RESET)\n"
	@mkdir -p "$(AGENTS_SKILLS)"
	@unified=0; \
	if [ -e "$(CLAUDE_SKILLS)" ]; then \
		c_real=$$(cd "$(CLAUDE_SKILLS)" && pwd -P); \
		a_real=$$(cd "$(AGENTS_SKILLS)" && pwd -P); \
		if [ "$$c_real" = "$$a_real" ]; then unified=1; fi; \
	fi; \
	if [ "$$unified" -eq 1 ]; then \
		printf "$(CYAN)  ~/.claude/skills resolves to ~/.agents/skills — installing once$(RESET)\n"; \
	else \
		mkdir -p "$(CLAUDE_SKILLS)"; \
	fi; \
	ok=0; linked=0; backed_up=0; cleaned=0; ts=$$(date +%Y%m%d-%H%M%S); \
	for dir in skills/*/; do \
		name=$$(basename "$$dir"); \
		src="$(REPO_SKILLS)/$$name"; \
		agent_link="$(AGENTS_SKILLS)/$$name"; \
		a_status=""; c_status=""; \
		if [ -L "$$agent_link" ] && [ ! -e "$$agent_link" ]; then \
			rm -f "$$agent_link"; cleaned=$$((cleaned + 1)); \
		fi; \
		if [ -L "$$agent_link" ] && [ "$$(readlink "$$agent_link")" = "$$src" ]; then \
			a_status="ok"; \
		else \
			if [ -d "$$agent_link" ] && [ ! -L "$$agent_link" ]; then \
				mv "$$agent_link" "$$agent_link.bak-$$ts"; \
				a_status="replaced-dir"; backed_up=$$((backed_up + 1)); \
			else \
				rm -f "$$agent_link"; a_status="linked"; \
			fi; \
			ln -s "$$src" "$$agent_link"; linked=$$((linked + 1)); \
		fi; \
		if [ "$$unified" -eq 1 ]; then \
			c_status="unified"; \
		else \
			claude_link="$(CLAUDE_SKILLS)/$$name"; \
			claude_target="../../.agents/skills/$$name"; \
			if [ -L "$$claude_link" ] && [ ! -e "$$claude_link" ]; then \
				rm -f "$$claude_link"; cleaned=$$((cleaned + 1)); \
			fi; \
			if [ -L "$$claude_link" ] && [ "$$(readlink "$$claude_link")" = "$$claude_target" ]; then \
				c_status="ok"; \
			else \
				if [ -d "$$claude_link" ] && [ ! -L "$$claude_link" ]; then \
					mv "$$claude_link" "$$claude_link.bak-$$ts"; \
					c_status="replaced-dir"; backed_up=$$((backed_up + 1)); \
				else \
					rm -f "$$claude_link"; c_status="linked"; \
				fi; \
				ln -s "$$claude_target" "$$claude_link"; linked=$$((linked + 1)); \
			fi; \
		fi; \
		if [ "$$a_status" = "ok" ] && { [ "$$c_status" = "ok" ] || [ "$$c_status" = "unified" ]; }; then \
			printf "  $(CYAN)= %s$(RESET)  already linked\n" "$$name"; \
			ok=$$((ok + 1)); \
		else \
			if [ "$$a_status" = "replaced-dir" ] || [ "$$c_status" = "replaced-dir" ]; then \
				printf "  $(YELLOW)⚠ %s$(RESET)  agents=%s claude=%s\n" "$$name" "$$a_status" "$$c_status"; \
			else \
				printf "  $(GREEN)+ %s$(RESET)  agents=%s claude=%s\n" "$$name" "$$a_status" "$$c_status"; \
			fi; \
		fi; \
	done; \
	echo ""; \
	printf "$(GREEN)✓ Install complete$(RESET)  $(CYAN)%s ok · %s linked · %s backed up · %s cleaned$(RESET)\n" "$$ok" "$$linked" "$$backed_up" "$$cleaned"; \
	if [ "$$backed_up" -gt 0 ]; then \
		printf "$(YELLOW)  pre-existing directories preserved with suffix .bak-%s$(RESET)\n" "$$ts"; \
	fi

#─────────────────────────────────────────────
# Plugin Testing
#─────────────────────────────────────────────
test-local:
	@echo "$(PURPLE)→ Testing plugin locally...$(RESET)"
	@echo "$(CYAN)  Run: claude --plugin-dir $(shell pwd)$(RESET)"

#─────────────────────────────────────────────
# Stats
#─────────────────────────────────────────────
stats:
	@echo ""
	@echo "$(PURPLE)Hyperskills Stats$(RESET)"
	@echo "$(CYAN)─────────────────────────────────────$(RESET)"
	@echo "$(CYAN)Skills:$(RESET) $$(find skills -maxdepth 1 -type d | tail -n +2 | wc -l | tr -d ' ')"
	@echo ""
	@echo "$(CYAN)Skill list:$(RESET)"
	@for skill in skills/*/; do \
		name=$$(basename $$skill); \
		echo "  $(GREEN)$$name$(RESET)"; \
	done
	@echo ""

#─────────────────────────────────────────────
# Cleanup
#─────────────────────────────────────────────
clean:
	@echo "$(CYAN)→ Cleaning up...$(RESET)"
	@find . -name ".DS_Store" -delete 2>/dev/null || true
	@find . -name "*.bak" -delete 2>/dev/null || true
	@echo "$(GREEN)✓ Cleaned$(RESET)"

#─────────────────────────────────────────────
# Help
#─────────────────────────────────────────────
help:
	@echo ""
	@echo "$(PURPLE)Hyperskills Plugin$(RESET)"
	@echo "$(CYAN)─────────────────────────────────────$(RESET)"
	@echo ""
	@echo "$(CYAN)Usage:$(RESET)"
	@echo "  make [target]"
	@echo ""
	@echo "$(CYAN)Targets:$(RESET)"
	@echo "  $(GREEN)all$(RESET)              Run all checks (default)"
	@echo "  $(GREEN)install$(RESET)          Symlink skills into ~/.agents and ~/.claude"
	@echo "  $(GREEN)lint$(RESET)             Run all linters"
	@echo "  $(GREEN)format$(RESET)           Format all files with prettier"
	@echo "  $(GREEN)format-check$(RESET)     Check if files are formatted"
	@echo "  $(GREEN)check$(RESET)            Validate plugin structure"
	@echo "  $(GREEN)sync-metadata$(RESET)    Regenerate the skill badge, inventory, and tree"
	@echo "  $(GREEN)test$(RESET)             Run validator, scanner, review-runner, demo-reel, and github-wrapped regressions"
	@echo "  $(GREEN)stats$(RESET)            Show plugin statistics"
	@echo "  $(GREEN)test-local$(RESET)       Show command to test locally"
	@echo "  $(GREEN)clean$(RESET)            Remove temp files"
	@echo "  $(GREEN)help$(RESET)             Show this help"
	@echo ""

.PHONY: test-eval-cases
test-eval-cases:
	@python3 evals/cases/test_graders.py
	@python3 evals/cases/screen/test_screen.py
	@python3 evals/cases/prose/preserve/test_preserve.py
	@python3 evals/cases/review/test_review.py
	@python3 evals/replay/test_replay.py
