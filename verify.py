from cityfit import *
import nbformat
rows,v=directory()
vectors=index(rows,v)
def run(**args):return match(rows,vectors,web=False,**args)
def check(state,**args):
    result=run(**args)
    assert result['hits'][0]['state']==state, args
    for h in result['hits']:
        assert (h['state']=='REVIEW')==all(x[1]=='OK' for x in h['checks'])
        assert h['quote'] in h['row']['descripcion_solucion']
    return result['hits'][0]
a=check('REVIEW')
assert 'hasta 200 denuncias' in a['row']['poc_piloto_gratuito']
assert run()['baseline'][0]['state']!='REVIEW'
assert check('REVIEW',volume=199)['id']==a['id']
assert check('RESCOPE',volume=201)['id']==a['id']
assert len(check('RESCOPE',ready=False,volume=201)['unlock'])==2
assert check('RESCOPE',ready=False)['unlock']
assert all(not x['unlock'] for x in run(legal=False,volume=201)['hits'])
assert not any(x['state']=='REVIEW' for x in run(country='Islandia')['hits'])
assert not run(q=NONE,volume=0,channel=False)['hits']
assert '<script>' not in panel(run(q=Q+' <script>'))
assert page_url('https://user:pass@example.org')==''
assert page('https://localhost/',0)[1]==[]
for opts in [dict(q=''),dict(country=' '),dict(volume=-1)]:
    try:run(**opts)
    except ValueError:continue
    raise AssertionError
n=nbformat.read('CITYFIT.ipynb',4)
nbformat.validate(n)
assert all(i and n.cells[i-1].cell_type=='markdown' for i,c in enumerate(n.cells) if c.cell_type=='code')
print('OK',len(rows),v,a['id'],len(n.cells))
