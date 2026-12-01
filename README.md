# Microblog UI Test Automation (pytest + Selenium)

![Tests](../../actions/workflows/tests.yml/badge.svg)

An automated test suite for **[Microblog](https://github.com/miguelgrinberg/microblog)**,
the Flask app from Miguel Grinberg's *Flask Mega-Tutorial*. It uses **pytest** to
run the tests, **Selenium WebDriver** to drive the browser, the **Page Object Model**,
pytest fixtures, and **GitHub Actions** for CI.

| | |
|---|---|
| Course | Software Quality Engineering – Project 1 |
| Team | Azka Nadeem (GitHub `@AzkaNadeem1601`), Sadia Sehar (GitHub `@Sadia-Sehar`) |
| App under test | `miguelgrinberg/microblog` @ `a975ef6` (MIT licence), copied unchanged into `microblog/` |

## What is tested

| Layer | Count | What |
|---|---|---|
| Unit (`tests/unit`) | 122 | Password hashing, avatars, follow logic and the timeline query, reset/API tokens, `to_dict`/`from_dict`, pagination helper, form validation with 140-character boundary values, search/translate/locale helpers, notifications |
| Integration (`tests/integration`) | 28 | Access control (`login_required`), open-redirect protection, 404 HTML vs JSON, the REST API's token authentication, validation and authorisation |
| UI (`tests/ui`) | 64 | Registration, login/logout, protected pages, password-reset request, posting, 140-character limits (browser and server side), explore page, pagination boundary (25/26 posts), editing a profile, follow/unfollow, private messages, navigation, 404 page |

The suite covers positive, negative and boundary/error cases throughout.

**Out of scope:** search (needs Elasticsearch), sending e-mail, live translation
(needs a Microsoft API key) and background export jobs (need Redis). The code
around them is still unit-tested, with those services mocked or switched off.

### Defects / observations found
* **Users cannot be deleted.** `User` relationships are write-only and have no
  `passive_deletes`, so `db.session.delete(user)` raises `InvalidRequestError`.
  This is recorded as a strict `xfail` test in `tests/unit/test_tokens.py::test_user_can_be_deleted`.
* Usernames are case-sensitive at login (`Alice` ≠ `alice`). This is covered by a UI test.

## Project structure

```
.
├── microblog/                 # application under test (unchanged copy)
├── framework/                 # reusable test infrastructure
│   ├── settings.py            #   browser / headless / timeout settings (CLI + env vars)
│   ├── driver_factory.py      #   creates Chrome / Firefox / Edge drivers
│   ├── live_server.py         #   runs Microblog in a background thread
│   ├── app_config.py          #   test configurations (in-memory DB, services off)
│   └── data_factory.py        #   unique users/posts + Seeder for UI tests
├── pages/                     # Page Object Model
│   ├── base_page.py           #   explicit waits, flash/field-error helpers
│   ├── components.py          #   NavBar, PostList (+ pagination)
│   └── *_page.py              #   one class per page
├── tests/
│   ├── conftest.py            #   app / db / client / factory fixtures
│   ├── unit/
│   ├── integration/
│   └── ui/
│       └── conftest.py        #   live_server, driver, page factory, logged_in fixtures
├── conftest.py                # CLI options + screenshot-on-failure hook
├── pytest.ini                 # markers, python path
└── .github/workflows/tests.yml
```

**Design rules:**
* Page objects hold the locators and interactions, and tests hold the assertions.
  No test calls `find_element` directly.
* All waits are explicit (`WebDriverWait`). There is no `time.sleep`.
* Each UI test gets a fresh browser and its own unique user, so tests are
  independent and can run in any order.
* Test data is seeded straight into the database (fast). Only the workflow
  being tested goes through the UI.

## Running the tests

```bash
python -m venv .venv
source .venv/bin/activate          # Windows Git Bash: source .venv/Scripts/activate
pip install -r requirements.txt

pytest                              # everything
pytest -m unit                      # only unit tests
pytest -m "unit or integration"     # no browser needed
pytest -m ui                        # Selenium tests (headless Chrome)
pytest -m smoke                     # quick critical subset
pytest -m ui --headed               # watch the browser
pytest -m ui --browser firefox      # another browser
pytest --html=reports/report.html --self-contained-html
pytest -m "unit or integration" --cov=app --cov-report=term-missing
```

| Option / env var | Default | Meaning |
|---|---|---|
| `--browser` / `BROWSER` | `chrome` | `chrome`, `firefox` or `edge` |
| `--headed` / `HEADLESS=false` | headless | show the browser window |
| `--ui-timeout` / `UI_TIMEOUT` | `10` | explicit-wait timeout (seconds) |
| `CHROMEDRIVER_PATH` | auto | use a specific driver binary instead of Selenium Manager |

You need Google Chrome installed. Selenium Manager downloads the matching driver
for you. Screenshots of failed UI tests are saved to `reports/screenshots/`.

## Continuous integration

`.github/workflows/tests.yml` runs:
* on **every push** (that includes the push to `main` when a pull request is merged)
* on **every pull request** to `main`
* **by hand** from the Actions tab, where you can pick Chrome or Firefox.

Job 1 runs the unit and integration tests on Python 3.12 and 3.13, with coverage.
Job 2 runs the Selenium tests in headless Chrome. HTML reports, JUnit XML and
failure screenshots are uploaded as build artifacts.

## Adding new tests

1. **A new page?** Create `pages/<name>_page.py` that subclasses `BasePage`,
   sets `PATH` and the locators, and adds methods for what a user can do there.
   Export it in `pages/__init__.py`.
2. **A new UI test?** Use the fixtures: `page(MyPage).open()`, `logged_in`, `user`,
   and `seed.user()` / `seed.posts()` / `seed.follow()`.
3. **A new browser?** Add a builder function to `framework/driver_factory.py`
   and register it in `_BUILDERS`.
4. **A new unit test?** Use `app`, `db`, `make_user`, `make_posts` and `request_ctx`.

## Workflow

Work is tracked in GitHub Issues, and each issue is assigned to one member.
Each issue is done on its own branch (`feature/<issue>-<short-name>`) and merged
through a pull request. The other member reviews it, and CI must pass before merging.
