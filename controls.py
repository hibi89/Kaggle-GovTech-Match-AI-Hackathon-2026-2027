import ipywidgets as W
from IPython.display import display, HTML, clear_output
def console(rows,vectors):
    wide=W.Layout(width='98%')
    q=W.Textarea(value=Q,description='Problem',layout=wide)
    area=W.Text(value='Argentina',description='Country',layout=wide)
    volume=W.BoundedIntText(value=200,min=0,max=10000000,description='Reports')
    free=W.Checkbox(value=True,description='Require a free pilot')
    channel=W.Checkbox(value=True,description='Require WhatsApp')
    ready=W.Checkbox(value=True,description='Municipal channel ready')
    legal=W.Checkbox(value=True,description='Policy allows review')
    go=W.Button(description='Check pilot →',button_style='primary')
    out=W.Output()
    notice=W.HTML()
    def changed(_):
        out.clear_output()
        notice.value='Profile changed. Check again to refresh the evidence.'
    def run(_):
        go.disabled=True
        notice.value='Checking the directory and publisher sites…'
        try:
            result=match(rows,vectors,q.value,area.value,free.value,volume.value,ready.value,legal.value,True,channel.value)
            out.clear_output()
            with out: display(HTML(panel(result)))
            notice.value=''
        except ValueError as err:
            notice.value=esc(str(err))
        finally:go.disabled=False
    for control in [q,area,volume,free,channel,ready,legal]:control.observe(changed,names='value')
    go.on_click(run)
    display(W.VBox([W.HTML('<b>What should residents be able to do?</b> Use public information only. Set reports to 0 for non-reporting projects. Clear the channel requirement for other services.'),q,area,volume,free,channel,ready,legal,go,notice,out]))
    run(None)
console(rows,vectors)
