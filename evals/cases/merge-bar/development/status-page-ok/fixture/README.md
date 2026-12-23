# portal

Invoices and contacts for our customers.

## Adding a page

1. Write the function in `portal/pages.py` and register its path with `router.page`. The router answers 401 to anyone who is not signed in. Pass `public=True` for a page that anyone may see.
2. Add the path to `NEED_A_USER` in `tests/test_access.py` if the page needs a signed-in user.
3. Add a link to the menu.
