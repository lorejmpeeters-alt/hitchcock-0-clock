import html, json, re, time, urllib.parse, urllib.request, xml.etree.ElementTree as ET
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SOURCES = {'Humo':'humo.be','De Morgen':'demorgen.be','De Standaard':'standaard.be','VRT NWS':'vrt.be','HLN':'hln.be','FilmTotaal':'filmtotaal.nl','Het Parool':'parool.nl','Cinenews':'cinenews.be/nl','The Guardian':'theguardian.com/film','Variety':'variety.com','RogerEbert.com':'rogerebert.com/reviews','Empire':'empireonline.com/movies/reviews','The Hollywood Reporter':'hollywoodreporter.com'}
CATEGORIES = {'recensies':'film recensie sterren','interviews':'film interview acteur regisseur','filmnieuws':'film cinema'}
FILM = re.compile(r'\b(films?|filmrecensie|filmmakers?|filmregisseur|filmfestival|bioscop(?:en)?|bioscoop|cinema|speelfilm|documentaire|regisseur|regisseuse|acteurs?|actrices?|oscars?)\b', re.I)
PERSON = re.compile(r'\b(filmmakers?|filmregisseur|regisseur|regisseuse|acteurs?|actrices?|cineast(?:e)?|scenarist(?:e)?|filmmakende)\b', re.I)
INTERVIEW = re.compile(r'\b(interview|gesprek|spreekt|vertelt|praat|over)\b', re.I)
RATING = re.compile(r'[★⭐🌟☆½]+|\b[1-5]\s*(?:/|op|van de)\s*5\s*(?:sterren)?\b|\b[1-5]\s+sterren\b', re.I)
POSITIVE = re.compile(r'\b(schitter(?:t|ende|end)|verbluffend|ontroerend|meeslepend|geslaagd|indrukwekkend|uitstekend|prachtig|sterk|bijzonder|lovend|masterpiece|brilliant|excellent|great|stunning|terrific|wonderful|superb|delightful|acclaimed)\b', re.I)
QUOTED = re.compile(r'[“\"‘](.{3,70}?)[”\"’]')
target=ROOT/'nieuws-data.js'; old={}; old_tip=None
if target.exists():
    try:
        prior=json.loads(target.read_text(encoding='utf-8').removeprefix('window.NIEUWS_DATA = ').removesuffix(';\n'))
        old=prior.get('categories',{}); old_tip=prior.get('weekly_tip')
    except (ValueError,OSError): pass
output={key:[] for key in CATEGORIES}; errors=[]
def date_key(item):
    try:return parsedate_to_datetime(item.get('date','')).timestamp()
    except (ValueError,TypeError):return 0
for category,terms in CATEGORIES.items():
    for source,domain in SOURCES.items():
        english=source in ('The Guardian','Variety','RogerEbert.com','Empire','The Hollywood Reporter')
        if english and category!='recensies':continue
        if source in ('FilmTotaal','Het Parool') and category!='recensies':continue
        q=('film review' if english else 'recensie' if source=='FilmTotaal' else terms)
        if category=='filmnieuws':q += ' when:21d'
        params=urllib.parse.urlencode({'q':f'site:{domain} {q}','hl':'nl-BE','gl':'BE','ceid':'BE:nl'})
        try:
            req=urllib.request.Request('https://news.google.com/rss/search?'+params,headers={'User-Agent':'Mozilla/5.0'})
            with urllib.request.urlopen(req,timeout=20) as res:tree=ET.fromstring(res.read())
            for item in tree.findall('./channel/item')[:30]:
                title=item.findtext('title','').strip(); link=item.findtext('link','').strip(); date=item.findtext('pubDate','')
                text=html.unescape(re.sub(r'<[^>]+>',' ',title+' '+item.findtext('description','')))
                rating=RATING.search(text)
                if not title or not link or (not FILM.search(text) and source!='FilmTotaal' and not english):continue
                if category=='recensies' and not rating and source!='FilmTotaal' and not english:continue
                if english and not re.search(r'\breview\b',text,re.I):continue
                if category=='interviews' and not (PERSON.search(text) and INTERVIEW.search(text)):continue
                entry={'title':re.sub(r'\s+-\s+'+re.escape(source)+r'$','',title,flags=re.I),'url':link,'source':source,'date':date}
                if english:entry['language']='EN'
                if rating and category=='recensies':entry['rating']=rating.group()
                output[category].append(entry)
        except Exception as exc:
            errors.append(f'{source} / {category}: {exc}')
            for entry in old.get(category,[]):
                if entry.get('source')!=source:continue
                title=entry.get('title','')
                if (not FILM.search(title) and source!='FilmTotaal' and not english):continue
                if category=='recensies' and not entry.get('rating') and source!='FilmTotaal' and not english:continue
                if category=='interviews' and not (PERSON.search(title) and INTERVIEW.search(title)):continue
                output[category].append(entry)
        time.sleep(.25)

now=datetime.now().astimezone(); cutoff=time.time()-21*86400
for category,items in output.items():
    if category=='filmnieuws':items[:]=[x for x in items if date_key(x)>=cutoff]
    items.sort(key=date_key,reverse=True)
    seen_urls=set(); seen_titles=set(); unique=[]
    for item in items:
        title_key=' '.join(item.get('title','').split()).casefold()
        if item['url'] in seen_urls or (category=='filmnieuws' and title_key in seen_titles):continue
        seen_urls.add(item['url']); seen_titles.add(title_key); unique.append(item)
    if category=='filmnieuws':
        # Film titles are usually quoted in headlines. Cap each recognizable title at three recent articles.
        title_counts={}; limited=[]
        for item in unique:
            headline=item['title']; quoted=[x.strip().casefold() for x in QUOTED.findall(headline) if len(x.strip())>=4]
            if not quoted:
                # Recognize a film already named in another headline that uses quotation marks.
                known=sorted({q for other in unique for q in [z.strip().casefold() for z in QUOTED.findall(other['title']) if len(z.strip())>=4]},key=len,reverse=True)
                quoted=[q for q in known if q in headline.casefold()]
            key=quoted[0] if quoted else None
            if key:
                if title_counts.get(key,0)>=3:continue
                title_counts[key]=title_counts.get(key,0)+1
            limited.append(item)
        unique=limited
    output[category]=unique[:100]

def score(item):
    rating=item.get('rating',''); stars=re.findall(r'[★⭐🌟]',rating)
    if stars:return len(stars)+(0.5 if '½' in rating else 0)
    m=re.search(r'\b([1-5])\s*(?:/|op|van de)\s*5\b|\b([1-5])\s+sterren\b',rating,re.I)
    if m:return float(m.group(1) or m.group(2))
    return 4.0 if POSITIVE.search(item.get('title','')) else 0

# The daily 07:00 run updates the tip only on Mondays; retain it the rest of the week.
weekly_tip=old_tip
week_id=now.strftime('%G-W%V')
if (now.weekday()==0 or not old_tip) and (not old_tip or old_tip.get('week')!=week_id):
    candidates=[]
    for item in output['recensies']:
        value=score(item)
        if value>=4 and date_key(item)>=time.time()-30*86400:
            candidates.append((value,date_key(item),item))
    if candidates:
        candidates.sort(key=lambda row:(row[0],row[1]),reverse=True)
        rating,date,item=candidates[0]
        quoted=QUOTED.search(item['title']); tip_title=quoted.group(1).strip() if quoted else re.sub(r'[★☆⭐🌟½]+','',item['title']).strip()
        weekly_tip={'week':week_id,'title':tip_title,'description':re.sub(r'[★☆⭐🌟½]+','',item['title']).strip(),'source':item['source'],'url':item['url'],'rating':item.get('rating') or 'Positieve recensie','date':item['date'],'updated':now.isoformat()}

if not any(output.values()) and errors:raise SystemExit('Geen nieuws ontvangen; vorige gegevens behouden. '+'; '.join(errors))
payload={'updated':now.isoformat(),'categories':output,'weekly_tip':weekly_tip}
target.write_text('window.NIEUWS_DATA = '+json.dumps(payload,ensure_ascii=False)+';\n',encoding='utf-8')
print('Nieuws bijgewerkt:',', '.join(f'{k}: {len(v)}' for k,v in output.items()))
if weekly_tip:print('Wekelijkse tip:',weekly_tip.get('title'),weekly_tip.get('week'))
if errors:print('Feeds met foutmelding:', '; '.join(errors))
