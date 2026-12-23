import html, re, urllib.request
from datetime import datetime
from pathlib import Path

URL='https://rollingloop.ca/awards'
PAGE=Path(__file__).resolve().parent/'oscarvoorspellingen.html'
FILMS = {
 'Christopher Nolan':'The Odyssey', 'Lance Oppenheim or Nathan Fielder':'You Can See Everything', 'Javier Calvo or Javier Ambrossi':'La Bola Negra', 'Denis Villeneuve':'Dune: Part Three',
 'John Malkovich':'Wild Horse Nine', 'Andrew Scott':'Elsinore', 'Matt Damon':'The Odyssey', 'Anthony Ippolito':'I Play Rocky', 'Tom Cruise':'Digger',
 'Julianne Moore':'The Debut', 'Inde Navarrette':'Obsession', 'Olivia Wilde':'The Invite', 'Sandra Hüller':'Rose', 'Virginie Efira':'All of a Sudden',
 'Paul Giamatti':'The Debut', 'Andrew Garfield':'Artificial', 'John Leguizamo':'The Odyssey', 'Guitarricadelafuente':'La Bola Negra', 'Sam Rockwell':'Wild Horse Nine',
 'Amanda Seyfried':'You Can See Everything', 'Samantha Morton':'The Odyssey', 'Anne Hathaway':'The Odyssey', 'Tao Okamoto':'All of a Sudden'
}
categories=['Best Picture','Best Director','Best Actor','Best Actress','Best Supporting Actor','Best Supporting Actress']
request=urllib.request.Request(URL,headers={'User-Agent':'Mozilla/5.0'})
with urllib.request.urlopen(request,timeout=30) as response:
    source=response.read().decode('utf-8')
stamp=re.search(r'as of\s+(\d{4}-\d\d-\d\d\s+\d\d:\d\d\s+UTC)',source)
if not stamp: raise SystemExit('Tijdstip in de bron ontbreekt; vorige stand behouden.')
page=PAGE.read_text(encoding='utf-8')
blocks=list(re.finditer(r'(<details class="oscar-category">.*?<ol>)(.*?)(</ol></details>)',page,re.S))
if len(blocks)!=len(categories): raise SystemExit('Onverwacht paginaformaat; vorige stand behouden.')
updates=[]
for category in categories:
    pattern=r'<h2>\s*(?:<a\b[^>]*>)?'+re.escape(category)+r'(?:</a>)?\s*</h2>\s*<ol>(.*?)</ol>'
    match=re.search(pattern,source,re.S|re.I)
    if not match: raise SystemExit('Categorie ontbreekt: '+category+'; vorige stand behouden.')
    rows=[]
    for raw in re.findall(r'<li[^>]*>(.*?)</li>',match.group(1),re.S):
        text=html.unescape(re.sub(r'<[^>]+>','',raw)).strip()
        entry=re.fullmatch(r'(.+?)\s*[—–-]\s*(\d+(?:\.\d+)?)%',text)
        if entry: rows.append((entry.group(1),entry.group(2)))
    if len(rows)<5: raise SystemExit('Minder dan vijf voorspellingen voor '+category+'; vorige stand behouden.')
    def render(name, value):
        film = '' if category == 'Best Picture' else '<small>' + html.escape(FILMS.get(name, 'Film nog niet vastgesteld')) + '</small>'
        return f'<li><span class="oscar-contender">{html.escape(name)}{film}</span><span class="oscar-leader" aria-hidden="true"><span class="oscar-ribbon" style="width:{min(100, max(0, float(value))):g}%"></span></span><strong>{html.escape(value)}%</strong></li>'
    updates.append(''.join(render(name, value) for name, value in rows[:5]))
for block,rows in reversed(list(zip(blocks,updates))): page=page[:block.start(2)]+rows+page[block.end(2):]
checked=datetime.now().astimezone().strftime('%d-%m-%Y %H:%M %Z')
note=('Marktprijzen van Polymarket, geen officiële nominaties of zekere kansen. Stand bron: '+stamp.group(1)+'. Laatst opgehaald: '+checked+'. De bron bepaalt hoe vaak haar gegevens veranderen. <a href="https://rollingloop.ca/awards" target="_blank" rel="noopener noreferrer">Bekijk de bron ↗</a>')
page,n=re.subn(r'(<p class="oscar-source">).*?(</p>)',lambda m:m.group(1)+note+m.group(2),page,count=1,flags=re.S)
if n!=1: raise SystemExit('Bronvermelding ontbreekt; vorige stand behouden.')
tmp=PAGE.with_suffix('.tmp'); tmp.write_text(page,encoding='utf-8'); tmp.replace(PAGE)
print('Oscarvoorspellingen bijgewerkt; stand bron:',stamp.group(1))
