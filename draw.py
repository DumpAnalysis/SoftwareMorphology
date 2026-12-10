from pathlib import Path
import sys
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, Rectangle, FancyArrowPatch, FancyBboxPatch, Ellipse
from matplotlib.lines import Line2D
from math import sin,cos,pi
P=Path(__file__).parent/'figures';P.mkdir(exist_ok=True)
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':9,'text.color':'#181818','axes.edgecolor':'#555555','figure.facecolor':'white','savefig.facecolor':'white'})
D='#262626'; M='#737373'; L='#dddddd'; pale='#f4f4f4'
def canvas(w=3.0,h=1.5, ylim=(0,1.5)):
 f,a=plt.subplots(figsize=(w,h),dpi=300);f.subplots_adjust(left=.02,right=.98,bottom=.02,top=.98);a.set_xlim(0,3);a.set_ylim(*ylim);a.set_aspect('auto');a.axis('off');return f,a
def save(f,n):f.savefig(P/(n+'.png'),dpi=300);plt.close(f)
def node(a,x,y,label='',dark=False,r=.105,unknown=False):
 c=Circle((x,y),r,facecolor='white' if unknown else (M if dark else L),edgecolor=D,lw=.9,linestyle='--' if unknown else '-');a.add_patch(c)
 if label:a.text(x,y,label,ha='center',va='center',fontsize=8,color='white' if dark else D)
def arr(a,x,y,X,Y,style='-',rad=0,shrink=8):
 a.add_patch(FancyArrowPatch((x,y),(X,Y),arrowstyle='-|>',mutation_scale=9,lw=1,color=D,linestyle=style,connectionstyle=f'arc3,rad={rad}',shrinkA=shrink,shrinkB=shrink))
def label(a,s,x,y,fs=8,ha='center'):a.text(x,y,s,ha=ha,va='center',fontsize=fs)
def chain(a,y,names,broken=None,dark=None):
 xs=np.linspace(.56,2.44,len(names));
 for i in range(len(xs)-1):arr(a,xs[i],y,xs[i+1],y,style='--' if i==broken else '-')
 for i,(x,s) in enumerate(zip(xs,names)):node(a,x,y,s,dark=(dark==i))
 return xs
# comparative chains
f,a=canvas(h=1.65,ylim=(0,1.65));
for y,n,t,dark in [(1.26,['A','B','C'],'Reference',None),(.75,['X','Y','Z'],'Relabeled',None),(.24,['X','Y','Z'],'Lifetime changed',1)]:
 label(a,t,.04,y+.21,7,'left');chain(a,y,n,dark=dark)
save(f,'comparison')
# development
f,a=canvas(h=1.55,ylim=(0,1.55))
for y,t,xalloc in [(1.02,'Eager allocation',.73),(.35,'Lazy allocation',1.73)]:
 label(a,t,.08,y+.28,8,'left');a.plot([.27,2.72],[y,y],color=M,lw=1)
 for x,s in [(.37,'start'),(1.47,'request'),(2.62,'finish')]:node(a,x,y,'',r=.04);label(a,s,x,y-.16,7)
 a.scatter([xalloc],[y],s=25,marker='s',c=D);label(a,'alloc',xalloc,y+.12,7)
save(f,'development')
# deformation grid 2x2
fig,axes=plt.subplots(2,2,figsize=(3,2.35),dpi=300);fig.subplots_adjust(left=.045,right=.985,top=.92,bottom=.05,wspace=.16,hspace=.38)
for k,ax in enumerate(axes.flat):
 def tr(x,y):
  if k==1:return 1.15*x,.75*y
  if k==2:return x+.38*y,y
  if k==3:return x+.14*np.sin(2.3*y)*np.cos(2*x),y+.12*np.sin(2.2*x)*np.cos(2*y)
  return x,y
 v=np.linspace(-1,1,100)
 for t in np.linspace(-1,1,7):
  ax.plot(*tr(v,np.full_like(v,t)),color='#a0a0a0',lw=.45);ax.plot(*tr(np.full_like(v,t),v),color='#a0a0a0',lw=.45)
 ang=np.linspace(0,2*pi,200);x=.72*np.cos(ang);y=.49*np.sin(ang);X,Y=tr(x,y);ax.fill(X,Y,facecolor='#e4e4e4',alpha=.8);ax.plot(X,Y,color=D,lw=1.2)
 ax.set_title(['Identity','Scaling','Shear','Local deformation'][k],fontsize=8,pad=2);ax.set_xlim(-1.45,1.45);ax.set_ylim(-1.17,1.17);ax.set_aspect('equal');ax.axis('off')
save(fig,'deformation')
# scales
f,a=canvas(h=2.15,ylim=(0,2.15));
for i,(y,w,title,desc) in enumerate([(1.73,2.55,'Mega','Cluster and services'),(1.28,2.25,'Macro','Process and trace'),(.83,1.95,'Meso','Objects and blocks'),(.38,1.65,'Micro','Fields and messages')]):
 a.add_patch(FancyBboxPatch((1.5-w/2,y-.15),w,.32,boxstyle='round,pad=0.02',facecolor=['#e3e3e3','#e9e9e9','#efefef','#f5f5f5'][i],edgecolor=D,lw=.7));label(a,title+'  |  '+desc,1.5,y,7.4)
 if i<3:arr(a,1.5,y-.28,1.5,y-.18,shrink=0)
label(a,'Coarse views aggregate finer units',1.5,2.01,8);save(f,'scales')
# residual 3 boxes
f,a=canvas(h=2.05,ylim=(0,2.05))
for y,s,desc in [(1.72,'System morphology','Actual runtime organization'),(1.02,'Residual morphology','Captured and omitted evidence'),(.32,'Diagnostic morphology','Interpretation with provenance')]:
 a.add_patch(FancyBboxPatch((.22,y-.19),2.56,.38,boxstyle='round,pad=0.025',facecolor=pale,edgecolor=D,lw=.8));label(a,s,1.5,y+.055,9);label(a,desc,1.5,y-.095,7.5)
for y,s in [(1.38,'capture'),(.68,'analysis')]:arr(a,1.08,y+.13,1.08,y-.13,shrink=0);label(a,s,1.22,y,7.5,'left')
save(f,'residues')
# trace lanes
f,a=canvas(h=1.45,ylim=(0,1.45));seq='AABBACCA';xs=np.linspace(.53,2.72,8)
for i,x in enumerate(xs):label(a,str(i),x,1.28,7);label(a,seq[i],x,1.08,8)
for j,k in enumerate('ABC'):
 y=.76-.27*j;label(a,k,.15,y,8)
 for i,x in enumerate(xs):a.add_patch(Rectangle((x-.12,y-.09),.24,.18,facecolor=M if seq[i]==k else 'white',edgecolor='#929292',lw=.5))
save(f,'trace_lanes')
# dsp
sys.path.insert(0,str(Path(__file__).parent/'labs'));from morph_lab import grayscale
x=[0,0,1,0,0,4,4,4,0,4,4,4,0,0,1,0,0];op,cl,white,black=grayscale(x)
f,ax=plt.subplots(5,1,figsize=(3,2.55),dpi=300,sharex=True);f.subplots_adjust(left=.26,right=.98,bottom=.13,top=.98,hspace=.14)
for i,(a,vs,lab) in enumerate(zip(ax,[x,op,cl,white,black],['Raw','Opening','Closing','White hat','Black hat'])):
 a.bar(range(17),vs,width=.83,color=D if i==0 else M);a.set_ylim(0,4.6);a.set_xlim(-.5,16.5);a.set_yticks([0,4]);a.tick_params(axis='y',length=2,labelsize=6,pad=1);a.set_ylabel(lab,rotation=0,ha='right',va='center',fontsize=7,labelpad=6);a.spines[['right','top']].set_visible(False);a.tick_params(axis='x',length=0,labelsize=7)
ax[-1].set_xticks([0,4,8,12,16]);ax[-1].set_xlabel('Time bin (1 s)',fontsize=7,labelpad=1)
save(f,'dsp')
# meta network — operations, with typed edges
f,a=canvas(h=2.9,ylim=(0,2.9));
def box(a,x,y,w,h,t):
 a.add_patch(FancyBboxPatch((x-w/2,y-h/2),w,h,boxstyle='round,pad=0.015',edgecolor=D,facecolor=pale,lw=.7));label(a,t,x,y,7.5)
for x,y,t in [(.74,2.45,'Parse snapshot'),(2.26,2.45,'Align history'),(.74,1.76,'Extract graph'),(1.5,1.03,'Check invariant'),(1.5,.30,'Generate report')]:box(a,x,y,1.30 if y>1.3 else 1.65,.29,t)
for x,t in [(.74,'snapshot (raw)'),(2.26,'trace (raw)')]:
 label(a,t,x,2.79,7);arr(a,x,2.69,x,2.61,shrink=0)
arr(a,.74,2.29,.74,1.92,shrink=0);label(a,'records (derived)',1.34,2.10,6.6)
arr(a,.74,1.60,1.18,1.19,shrink=0);label(a,'graph',.37,1.40,6.6);label(a,'(derived)',.37,1.29,6.6)
arr(a,2.26,2.29,1.84,1.19,shrink=0);label(a,'lifetime table',2.52,1.79,6.6);label(a,'(derived)',2.52,1.66,6.6)
arr(a,1.5,.87,1.5,.46,shrink=0);label(a,'hypothesis',2.05,.67,7);save(f,'meta')
# memory snapshots; normal/fault/fixed
f,a=canvas(h=1.65,ylim=(0,1.65));
for y,t,dark in [(1.24,'Normal',None),(.76,'Fault',1)]:label(a,t,.04,y+.21,7,'left');chain(a,y,['1','2','3'],dark=dark)
y=.24;label(a,'Corrected',.04,y+.2,7,'left');xs=[.56,1.5,2.44];arr(a,xs[0],y,xs[2],y,rad=.24);arr(a,xs[1],y,xs[2],y,style='--');
for i,x0 in enumerate(xs):node(a,x0,y,str(i+1),dark=(i==1))
save(f,'memory_lab')
# atlas uniform 2 panels vertical

def atlas(name,top,bottom,labels=('Expected form','Variant to investigate')):
 f,a=canvas(h=1.65,ylim=(0,1.65));label(a,labels[0],.07,1.50,8,'left');label(a,labels[1],.07,.72,8,'left');a.plot([.08,2.92],[.83,.83],color='#aaaaaa',lw=.5);top(a,1.14);bottom(a,.36);save(f,'atlas_'+name)
atlas('linear',lambda a,y:chain(a,y,['A','B','C','D']),lambda a,y:chain(a,y,['A','B','C','D'],broken=1))
def branch(a,y,n):
 x=.45;node(a,x,y,'R');for_y=np.linspace(y-.23,y+.23,n)
 for i,Y in enumerate(for_y):arr(a,x,y,2.35,Y);node(a,2.35,Y,str(i+1),dark=(n==3 and i==2),r=.085)
atlas('branch',lambda a,y:branch(a,y,2),lambda a,y:branch(a,y,3))
# Roomier cycle plate with independent label bands.
f,a=canvas(h=1.85,ylim=(0,2.15))
label(a,'Expected form',.07,2.02,8,'left')
y=1.60
xs=[.53,1.5,2.47]
for i in range(2):arr(a,xs[i],y,xs[i+1],y,shrink=12)
for x,t in zip(xs,['R','P','Rtn']):node(a,x,y,t,r=.16)
arr(a,2.47,y,.53,y,rad=.24,shrink=12)
label(a,'repeat',1.50,1.18,7.5)
a.plot([.08,2.92],[1.08,1.08],color='#aaaaaa',lw=.5)
label(a,'Variant to investigate',.07,.95,8,'left')
y=.48
node(a,.72,y,'T1',r=.15);node(a,2.28,y,'T2',r=.15)
arr(a,.72,y,2.28,y,rad=.28,shrink=13);arr(a,2.28,y,.72,y,rad=.28,shrink=13)
label(a,'waits for',1.5,.80,7.5);label(a,'waits for',1.5,.15,7.5)
save(f,'atlas_cycle')
def layers(a,y,bad=False):
 for i in range(3):a.add_patch(Rectangle((.5,y-.23+i*.15),2,.105,edgecolor=D,facecolor=L,lw=.6))
 if bad:arr(a,1.85,y-.18,1.85,y+.16,shrink=0);label(a,'!',2.65,y,11)
atlas('layer',lambda a,y:layers(a,y),lambda a,y:layers(a,y,True))
def cells(a,y,free):
 for i in range(8):a.add_patch(Rectangle((.26+i*.31,y-.14),.28,.28,facecolor='white' if i in free else M,edgecolor=D,lw=.8))
atlas('fragment',lambda a,y:cells(a,y,{2,3,4,5}),lambda a,y:cells(a,y,{1,2,5,6}))
def bars(a,y,vals):
 for i,v in enumerate(vals):a.add_patch(Rectangle((.35+i*.41,y-.23),.28,.09*v,facecolor=M,edgecolor=D,lw=.5))
atlas('accum',lambda a,y:bars(a,y,[2,3,2,3,2,3]),lambda a,y:bars(a,y,[1,2,3,4,5,6]))
def symmetry(a,y,imbal=False):
 for i,n in enumerate([4,4] if not imbal else [7,1]):
  x=.5+i*1.35;label(a,'W'+str(i+1),x+.42,y+.18,7)
  for j in range(n):a.add_patch(Rectangle((x+(j%4)*.21,y-.18+(j//4)*.16),.17,.13,facecolor=M,edgecolor=D,lw=.4))
atlas('symmetry',lambda a,y:symmetry(a,y),lambda a,y:symmetry(a,y,True))
def gap(a,y,unk=False):
 xs=[.5,1.5,2.5];
 for i in range(2):arr(a,xs[i],y,xs[i+1],y,style='--' if unk else '-')
 for i,x in enumerate(xs):node(a,x,y,'?' if unk and i==1 else str(i+1),unknown=unk and i==1)
atlas('gap',lambda a,y:gap(a,y),lambda a,y:gap(a,y,True))
print('figures:',len(list(P.glob('*.png'))))
