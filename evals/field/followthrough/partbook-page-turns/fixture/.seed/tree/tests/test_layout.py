from partbook.layout import Bar, pages


def part(length, rests=()):
    return [Bar(n, rest=n in rests) for n in range(1, length + 1)]


def sizes(bars, **options):
    return [len(page) for page in pages(bars, **options)]


def test_fills_the_pages():
    assert sizes(part(60)) == [24, 24, 12]
