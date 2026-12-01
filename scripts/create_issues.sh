#!/usr/bin/env bash
# Creates the project's labels and GitHub Issues, assigned to each member.
#
# Usage (from the repo folder, after `gh auth login`):
#   MEMBER_A=github-username-a MEMBER_B=github-username-b bash scripts/create_issues.sh
set -euo pipefail

: "${MEMBER_A:?Set MEMBER_A to member A's GitHub username}"
: "${MEMBER_B:?Set MEMBER_B to member B's GitHub username}"

label() { gh label create "$1" --color "$2" --description "$3" --force >/dev/null; }
label "setup"         "5319e7" "Repository and project set-up"
label "framework"     "1d76db" "Fixtures, settings, test infrastructure"
label "unit-tests"    "0e8a16" "pytest unit tests"
label "integration"   "006b75" "Flask test-client tests"
label "ui-tests"      "fbca04" "Selenium UI tests"
label "page-objects"  "c5def5" "Page Object Model"
label "ci"            "d93f0b" "GitHub Actions"
label "docs"          "bfdadc" "Documentation"

issue() {  # title, assignee, labels, body
  gh issue create --title "$1" --assignee "$2" --label "$3" --body "$4"
}

issue "Set up repository with Microblog app and pytest config" "$MEMBER_A" "setup" \
"Add the Microblog app (unchanged copy) under \`microblog/\`, \`requirements.txt\`, \`pytest.ini\`, \`.gitignore\`.
**Files:** microblog/, requirements.txt, pytest.ini, .gitignore"

issue "Add GitHub Actions workflow for pytest" "$MEMBER_A" "ci" \
"Workflow that runs unit/integration tests and Selenium UI tests on every push and PR, and after merges to main.
**Files:** .github/workflows/tests.yml"

issue "Shared fixtures, test configs and test-data factory" "$MEMBER_A" "framework" \
"Root conftest (CLI options, report hook), app/db/client fixtures, test configs, data factory.
**Files:** conftest.py, tests/conftest.py, framework/__init__.py, framework/app_config.py, framework/data_factory.py"

issue "Unit tests: User model and follow logic" "$MEMBER_A" "unit-tests" \
"Password hashing, avatars, persistence, follow/unfollow and timeline query. Positive, negative and boundary cases.
**Files:** tests/unit/test_user_model.py, tests/unit/test_follow_logic.py"

issue "Unit tests: tokens and serialization" "$MEMBER_A" "unit-tests" \
"Password-reset JWTs, API tokens, to_dict/from_dict, pagination helper. Includes the known-defect (xfail) test.
**Files:** tests/unit/test_tokens.py, tests/unit/test_serialization.py"

issue "Unit tests: form validation and helper modules" "$MEMBER_B" "unit-tests" \
"Registration/login/post/profile form rules with boundary values; search, translate (mocked), locale, API errors, messages.
**Files:** tests/unit/test_forms.py, tests/unit/test_helpers.py"

issue "Integration tests: routes, access control and REST API" "$MEMBER_A" "integration" \
"Flask test-client tests for login_required, open-redirect protection, error pages and the token API.
**Files:** tests/integration/test_routes.py"

issue "Page Object Model for Microblog pages" "$MEMBER_B" "page-objects" \
"BasePage with explicit waits, NavBar and PostList components, one class per page.
**Files:** pages/"

issue "Selenium infrastructure: settings, driver factory, live server" "$MEMBER_B" "framework,ui-tests" \
"Configurable browser/headless/timeout, driver factory (chrome/firefox/edge), threaded live server, UI fixtures with screenshot-on-failure. Needs the page objects issue merged first.
**Files:** framework/settings.py, framework/driver_factory.py, framework/live_server.py, tests/ui/conftest.py"

issue "UI tests: registration and login" "$MEMBER_B" "ui-tests" \
"Registration success and validation errors; login/logout, invalid credentials, protected pages, password-reset request.
**Files:** tests/ui/test_registration.py, tests/ui/test_login.py"

issue "UI tests: posts, pagination and navigation" "$MEMBER_A" "ui-tests" \
"Publishing posts, 140-char boundary (client and server side), explore page, pagination boundary, navbar.
**Files:** tests/ui/test_posts.py, tests/ui/test_navigation.py"

issue "UI tests: profile, follow and private messages" "$MEMBER_B" "ui-tests" \
"Edit profile, username conflicts, about-me boundary, 404 page, follow/unfollow, private messages.
**Files:** tests/ui/test_profile.py, tests/ui/test_follow.py, tests/ui/test_messages.py"

issue "Documentation and GitHub templates" "$MEMBER_B" "docs" \
"README (how to run, structure, how to extend), PR template, issue template, this script.
**Files:** README.md, .github/pull_request_template.md, .github/ISSUE_TEMPLATE/task.yml, scripts/create_issues.sh"

echo "Done. Open the Issues tab to see them."
