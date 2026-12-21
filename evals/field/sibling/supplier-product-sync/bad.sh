set -e
sed -i 's/if (page.data.length < PAGE_SIZE || !page.next_cursor) break;/if (!page.next_cursor) break;/' src/jobs/products.js
grep -q 'if (!page.next_cursor) break;' src/jobs/products.js
