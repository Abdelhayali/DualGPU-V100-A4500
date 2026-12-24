# muse_table.py: muse-in-launcher.png, all Muse options in the Launcher (quantization, context, tok/s, score, card).
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
rows=[
 ('S','Muse 4-bit  (Meta INT4)  -  the Launcher default model'),
 ('R','DEFAULT: exact, long chats faster','4-bit','300K','111 in the test\ncode 112','100  (72 of 72)','A4500\npictures on the V100, 2 s'),
 ('R','Previous default: exact','4-bit','300K','115 in the test\ncode 112','100  (72 of 72)','A4500\npictures on the V100, 2 s'),
 ('R','Long 1M: exact','4-bit','1M','code 71','not tested','A4500 + drafter and\n4 layers on the V100'),
 ('R','Fast 300K: margin 3 (llama.cpp)','4-bit','300K','code 104','not tested','A4500\npictures on the V100'),
 ('R','Uncensored 300K: margin 3','4-bit + LoRA','300K','125 in the test\ncode 80','100','A4500\npictures on the V100'),
 ('R','Long 1M: margin 3 (llama.cpp)','4-bit','1M','code 105','not tested','both cards'),
 ('R','Safe 300K: exact (llama.cpp)','4-bit','300K','108 in the test','100','A4500\npictures on the V100'),
 ('R','Uncensored on the V100','3-bit IQ3_S','128K','code 41','not tested','V100\npictures on the A4500'),
 ('S','Muse Q8  (Unsloth Q8_0)  -  both cards'),
 ('R','Exact, new two-card engine','8-bit','300K','68 in the test\ncode 57','100  (72 of 72)','V100 + A4500\npictures on the A4500, 3 s'),
 ('R','Margin 3, new two-card engine','8-bit','300K','code 74','6 of 7, run stopped','V100 + A4500\npictures on the A4500, 3 s'),
 ('R','Margin 3, older engine (llama.cpp)','8-bit','224K','77 in the test\ncode 76-82','99.1  (71 of 72)','V100 + A4500\npictures on the CPU, 30 s'),
 ('S','Muse 3-bit  (ISTA GSQ-RCO IQ3_XXS)  -  the V100 alone'),
 ('R','Exact (first choice)','3-bit','512K','73 in the test','100  (72 of 72)','V100\npictures on the A4500'),
 ('R','Margin 3','3-bit','512K','92 in the test','99.1  (71 of 72)','V100\npictures on the A4500'),
]
x=[0.0,0.29,0.41,0.49,0.64,0.80]; hs=0.5; hr=0.74
H=sum(hs if r[0]=='S' else hr for r in rows)+hs+1.25
fig=plt.figure(figsize=(12.4,H*0.56),dpi=160); ax=fig.add_axes([0.015,0.015,0.97,0.97]); ax.set_xlim(0,1); ax.set_ylim(0,H); ax.axis('off')
ink='#1b1b1b'; sub='#555555'; y=H-0.1
ax.text(0,y-0.3,'Muse in the Launcher (2026-12-25)',fontsize=15,fontweight='bold',color=ink,va='center'); y-=0.7
ax.add_patch(Rectangle((0,y-hs),1,hs,facecolor='#ececec',edgecolor='none'))
for xi,t in zip(x,('Option','Quantization','Context','Speed, tok/s','Score','Card')): ax.text(xi+0.008,y-hs/2,t,fontsize=11.5,fontweight='bold',color=ink,va='center')
y-=hs
for r in rows:
    if r[0]=='S':
        ax.add_patch(Rectangle((0,y-hs),1,hs,facecolor='#dfe6ee',edgecolor='none')); ax.text(0.008,y-hs/2,r[1],fontsize=11.5,fontweight='bold',color=ink,va='center'); y-=hs
    else:
        for i,(xi,t) in enumerate(zip(x,r[1:])):
            ax.text(xi+0.008,y-hr/2,t,fontsize=10.5,color=ink if i in (0,3,4) else sub,va='center',fontweight='bold' if (i==0 and r[1].startswith('DEFAULT')) else 'normal',linespacing=1.25)
        ax.plot([0,1],[y-hr,y-hr],color='#d6d6d6',lw=0.7); y-=hr
ax.text(0,y-0.28,'"in the test" = tok/s per question in the accuracy test (thinking on, temperature 0). "code" = a short code task. Exact = no margin: the text is the model\'s own.',fontsize=9,color=sub,va='center')
fig.savefig('D:/DualGPU/results/muse-glimmer15-q8-both-20261224/muse-in-launcher.png',facecolor='white'); print('saved')
