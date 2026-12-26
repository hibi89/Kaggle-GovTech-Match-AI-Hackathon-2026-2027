import nbformat as nb
from pathlib import Path
read=lambda name:Path(name).read_text(encoding='utf-8-sig')
code=read('cityfit.py')
code=code[:code.index("if __name__")]+code[code.index('def panel'):]
cells=[]
def step(md,src):
    cells.extend([nb.v4.new_markdown_cell(md),nb.v4.new_code_cell(src.strip())])
step('# CITYFIT　/　One report over\nCan a city run its proposed pilot? Attach the competition files and enable Internet. Install CPU inference dependencies only if absent. No model API or secret is used.',"""import importlib.util, subprocess, sys
for package in ['onnxruntime==1.23.2','tokenizers==0.22.2','ipywidgets==8.1.7','beautifulsoup4==4.13.4']:
    if not importlib.util.find_spec(package.split('==')[0].replace('beautifulsoup4','bs4')):
        subprocess.check_call([sys.executable,'-m','pip','install','-q',package])""")
p=code.index('# Search only')
s=code.index('# Keep procurement')
step('## 01　/　Read the RIL directory and index descriptions\nUse multilingual E5 on this CPU for Spanish, Portuguese and English retrieval. Verify pinned assets and fingerprint the CSV so changes invalidate the index. Record numbers count data rows from one.',code[:p]+'\nrows,version=directory()\nvectors=index(rows,version)\nprint(SOURCE,len(rows),version,vectors.shape)')
step('## 02　/　Search publisher pages\nSearch the supplied public URLs for relevant passages without sending the city query. Cache within an hour. Missing, redirected or inaccessible pages supply no evidence. A website excerpt cannot override an explicit constraint.',code[p:s])
step('## 03　/　Screen before ranking\nRequire lexical overlap and semantic relevance. Keep missing evidence separate from rejection. Enumerate changes to volume and channel readiness only. Compare keyword order within the same topic pool. Expand each check for its evidence.',code[s:])
for label,args in [('A · A city plans 200 reports',''),('B · Change only the workload to 201',',volume=201'),('C · Ask for lunar seismic sensing outside the directory',',q=NONE,channel=False,volume=0')]:
    step('## '+label+'\nRun the actual search and inspect whether any candidate clears every mandatory check. Results depend on the attached directory.',f'from IPython.display import HTML,display\ndisplay(HTML(panel(match(rows,vectors{args}))))')
step('## Your turn　/　Edit the city profile\nRun in a live session. Change the question, country, channel readiness, budget rule or policy. Press Check pilot to recompute. A zero report count disables the capacity requirement. The default pilot is time limited. Verify its duration before proceeding.',read('controls.py'))
n=nb.v4.new_notebook(cells=cells,metadata={'kernelspec':dict(name='python3',display_name='Python 3',language='python')})
nb.write(n,'CITYFIT.ipynb')
