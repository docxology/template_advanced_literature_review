"""Replot reported data without assuming independent passbands or visits."""
from figures import OUT, INK, TEAL, RUST, SLATE, save, plt, csv
def data(name):
    with (OUT/(name+'.csv')).open(newline='') as stream:
        return list(csv.DictReader(stream))
fig,axes=plt.subplots(1,3,figsize=(7.1,2.8),layout='constrained')
for i,ax in enumerate(axes):
    rows=data('bandpasses')[i*3:i*3+3]
    values=[float(r['percent']) for r in rows]
    ax.errorbar(range(3),values,yerr=[float(r['error']) for r in rows],color=[TEAL,RUST,SLATE][i],lw=1.5,marker='o',capsize=4)
    ax.set(xticks=range(3),xticklabels=['0.75','1.5','3.0'],xlim=(-.35,2.35),ylim=(0,max(values)*1.37))
    ax.set_title(rows[0]['target'],fontsize=11,color=INK,weight='bold')
    ax.grid(axis='y',alpha=.24)
    ax.set_axisbelow(True)
    ax.tick_params(labelsize=8)
    ax.set_xlabel('Window (Å)',fontsize=9)
    ax.text(.96,.90,rows[0]['record'],transform=ax.transAxes,ha='right',color=SLATE,fontsize=8)
axes[0].set_ylabel('Sodium excess (%)')
save(fig,'bandpasses')
fig,ax=plt.subplots(figsize=(7,2.8))
ax.axis('off')
ax.set(xlim=(-2.8,4),ylim=(-.9,5.5))
for j,h in enumerate(['Program','S2645','S2648','S2649']):
    ax.text(j+.5,5,h,ha='center',color=INK,weight='bold')
ax.text(-2.7,5,'NIRISS visit',weight='bold',color=INK)
for i,r in enumerate(data('visit-log')):
    ax.text(-2.7,4.5-i,r['date'],color=INK,va='center')
    ax.text(-.1,4.5-i,r['program']+('/'+r['observation'] if r['observation'] else ''),color=SLATE,va='center',ha='right',fontsize=8)
    for j,k in enumerate(['scheduled','S2645','S2648','S2649']):
        val=r[k]
        ax.add_patch(plt.Rectangle((j+.025,4.07-i),.95,.86,color=TEAL if val=='b' else RUST if val else '#eef2f4'))
        ax.text(j+.5,4.5-i,val or '—',color='white' if val else SLATE,ha='center',va='center',weight='bold')
ax.text(-2.7,-.54,'b and c identify planets. A dash marks an unlisted visit in the four-transit series.',color=SLATE,fontsize=9)
save(fig,'visit-log')
