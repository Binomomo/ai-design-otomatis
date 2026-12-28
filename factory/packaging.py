import html

def create_preview_svg(product):
    title = html.escape(product['title'])
    category = html.escape(product['category'])
    rows = []
    for i, name in enumerate(product['files']):
        y = 300 + i * 65
        if y > 680:
            break
        rows.append('<rect x="70" y="' + str(y) + '" width="1060" height="48" rx="10" fill="#fff"/><text x="95" y="' + str(y + 31) + '" font-family="Arial" font-size="23" fill="#27343d">' + html.escape(name) + '</text>')
    return '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 760"><rect width="1200" height="760" fill="' + product['accent'] + '"/><text x="70" y="100" font-family="Arial" font-size="24" fill="#52616a">' + category.upper() + ' / PRODUCT PREVIEW</text><text x="70" y="220" font-family="Arial" font-size="48" font-weight="bold" fill="#1d2932">' + title + '</text>' + ''.join(rows) + '</svg>'

def create_promo_copy(product):
    files = '\n'.join('- ' + name for name in product['files'])
    tags = ', '.join(product['tags'])
    return '# ' + product['title'] + '\n\n' + product['description'] + '\n\n## Included files\n' + files + '\n\n## Suggested tags\n' + tags + '\n\nDigital download. Review compatibility and replace sample content before use. Add real screenshots and verify marketplace rules before publishing.\n'