# portal

Invoices and contacts for our customers.

## Adding a page

1. Write the function in `portal/pages.py` and register its path with `router.page`.
2. Call `require_user` first in the function, unless anyone may see the page.
3. Add the path to `NEED_A_USER` in `tests/test_access.py` if the page needs a signed-in user.
4. Add a link to the menu.
