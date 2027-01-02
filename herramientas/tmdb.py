"""Consulta TMDB (solo dentro de GitHub Actions, que es quien tiene el token).
Lee pedidos-tmdb/ID.json: {"titulos":[{"id":clave,"tipo":"movie|tv","buscar":texto,"anio":2020,"tmdb":id opcional,"temporada":n opcional (solo tv: fotogramas de sus episodios)}], "tendencias":true}
y escribe datos-tmdb/ID.json con ficha, fechas en España y rutas de fotogramas SIN texto (iso_639_1 nulo).
Las imágenes se bajan después de https://image.tmdb.org/t/p/original/RUTA (no necesita token)."""
import json,glob,os,urllib.request,urllib.parse
T=os.environ['TMDB_TOKEN']
def get(p,**q):
    q.setdefault('language','es-ES'); u=f"https://api.themoviedb.org/3/{p}?"+urllib.parse.urlencode(q)
    return json.loads(urllib.request.urlopen(urllib.request.Request(u,headers={'Authorization':'Bearer '+T}),timeout=60).read())
os.makedirs('datos-tmdb',exist_ok=True)
for f in sorted(glob.glob('pedidos-tmdb/*.json')):
    out='datos-tmdb/'+os.path.basename(f)
    if os.path.exists(out): continue
    P=json.load(open(f,encoding='utf-8')); R={'titulos':{}}
    for t in P.get('titulos',[]):
        tp=t.get('tipo','movie')
        try:
            i=t.get('tmdb')
            if not i:
                q={'query':t['buscar']}
                if t.get('anio'): q['year' if tp=='movie' else 'first_air_date_year']=t['anio']
                rs=get('search/'+tp,**q)['results']
                if not rs: print('sin resultados',t); continue
                i=rs[0]['id']
            d=get(f'{tp}/{i}',append_to_response='credits,images,'+('release_dates' if tp=='movie' else 'watch/providers'),include_image_language='null')
            B=sorted(d['images']['backdrops'],key=lambda b:-b['vote_count'])
            es=[r for r in d.get('release_dates',{}).get('results',[]) if r['iso_3166_1']=='ES']
            R['titulos'][t['id']]={'tmdb':i,'titulo':d.get('title') or d.get('name'),'original':d.get('original_title') or d.get('original_name'),
              'fecha':d.get('release_date') or d.get('first_air_date'),'es':es,'min':d.get('runtime'),'temporadas':[(s['name'],s['episode_count'],s['air_date']) for s in d.get('seasons',[])],
              'generos':[g['name'] for g in d['genres']],'sinopsis':d['overview'],'presupuesto':d.get('budget'),'taquilla':d.get('revenue'),
              'direccion':[c['name'] for c in d['credits']['crew'] if c['job'] in('Director','Director of Photography')][:6] or [c['name'] for c in d.get('created_by',[])],
              'reparto':[c['name'] for c in d['credits']['cast'][:8]],'fondos':[[b['file_path'],b['width'],b['vote_count']] for b in B[:36]]}
            if tp=='tv' and t.get('temporada'):
                # fotogramas de episodios (still_path y las imágenes de cada episodio), sin texto
                n=t['temporada']; S=get(f'tv/{i}/season/{n}'); E=[]
                for ep in S.get('episodes',[]):
                    fs=[]
                    try: fs=[s['file_path'] for s in get(f"tv/{i}/season/{n}/episode/{ep['episode_number']}/images",include_image_language='null')['stills']]
                    except Exception as e: print('sin stills',ep['episode_number'],e)
                    if ep.get('still_path') and ep['still_path'] not in fs: fs.insert(0,ep['still_path'])
                    E.append({'ep':ep['episode_number'],'titulo':ep.get('name'),'fecha':ep.get('air_date'),'min':ep.get('runtime'),'stills':fs})
                R['titulos'][t['id']]['episodios']=E
            print('ok',t['id'],i,len(B))
        except Exception as e: print('error',t,type(e).__name__,e)
    if P.get('tendencias'):
        R['tendencias']={k:[(r.get('title') or r.get('name'),r['id']) for r in get(f'trending/{k}/day')['results']] for k in('movie','tv')}
    json.dump(R,open(out,'w',encoding='utf-8'),ensure_ascii=False,indent=1)
