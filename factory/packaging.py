import html

def create_preview_svg(product):
    title=html.escape(product["title"])
    category=html.escape(product["category"])
    accent=product["accent"]
    cards=[]
    for i,name in enumerate(list(product["files"])[:6]):
        x=70+(i%2)*550; y=290+(i//2)*145
        cards.append(f'<rect x="{x}" y="{y}" width="500" height="112" rx="18" fill="#fff"/><circle cx="{x+42}" cy="{y+56}" r="20" fill="{accent}"/><text x="{x+80}" y="{y+66}" font-family="Arial" font-size="24" fill="#24343a">{html.escape(name[:42])}</text>')
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 850"><rect width="1200" height="850" fill="#f2f4f1"/><rect width="1200" height="245" fill="{accent}"/><text x="70" y="82" font-family="Arial" font-size="22" font-weight="700" letter-spacing="5" fill="#52616a">{category}</text><text x="70" y="170" font-family="Arial" font-size="48" font-weight="700" fill="#1d2932">{title}</text><text x="70" y="215" font-family="Arial" font-size="22" fill="#52616a">WHAT'S INSIDE</text>{''.join(cards)}<text x="70" y="780" font-family="Arial" font-size="20" fill="#65716b">EDITABLE CREATIVE ASSETS / DIGITAL DOWNLOAD</text></svg>'''

def create_promo_copy(product):
    files="\n".join("- "+name for name in product["files"])
    return "# "+product["title"]+"\n\n"+product["description"]+"\n\n## Included files\n"+files+"\n\n## Tags\n"+", ".join(product["tags"])+"\n\nDigital download. Preview included PNG files. Replace sample content and verify commercial-use rights before publication.\n"
