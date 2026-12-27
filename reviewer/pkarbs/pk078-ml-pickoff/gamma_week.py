import json,urllib.request,sys
def get(u): return json.load(urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent':'curl/8.5.0','Accept-Encoding':'identity'}), timeout=40))
seen={}
for tag in ['earnings','kpis','macro-indicators','economic-policy','fed','fed-rates','inflation','jobs','gdp','economy']:
    for closed in ('true','false'):
        off=0
        while True:
            u=f'https://gamma-api.polymarket.com/events?tag_slug={tag}&closed={closed}&end_date_min=2026-12-14T00:00:00Z&end_date_max=2026-12-24T23:59:59Z&limit=50&offset={off}'
            try: d=get(u)
            except Exception as e: print('ERR',tag,closed,off,e); break
            for e in d:
                seen.setdefault(e['id'],e); e.setdefault('_tags',set()); seen[e['id']]['_tags']=set(seen[e['id']].get('_tags',set()))|{tag}
            if len(d)<50: break
            off+=50
out=[]
for e in seen.values():
    out.append({'id':e['id'],'slug':e['slug'],'title':e['title'],'closed':e.get('closed'),'endDate':e.get('endDate'),'volume':e.get('volume'),'tags':sorted(e['_tags']),
                'markets':[{'conditionId':m.get('conditionId'),'question':m.get('question'),'closed':m.get('closed'),'endDate':m.get('endDate'),'volume':m.get('volumeNum',m.get('volume')),'outcomePrices':m.get('outcomePrices'),'groupItemTitle':m.get('groupItemTitle')} for m in e.get('markets',[])]})
json.dump(out,open(sys.argv[1],'w'))
print(len(out))
for e in sorted(out,key=lambda x:x['endDate'] or ''): print((e['endDate'] or '')[:16],'|',e['closed'],'|',len(e['markets']),'|',round(float(e['volume'] or 0)),'|',e['title'][:70],'|',','.join(e['tags'])[:30])
