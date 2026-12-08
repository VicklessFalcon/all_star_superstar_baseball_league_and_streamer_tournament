# Slaps at frames 4-5, and pull-hitter charges at frames 7-8 (50+ such contacts to rank). Needs frames.pkl (frames.py).
import pandas as pd, io, contextlib
with contextlib.redirect_stdout(io.StringIO()): from counts import NAME
k=pd.read_pickle('frames.pkl'); k['name']=k.batter.map(NAME)
s=k[k.swing_t=='slap']; c=k[(k.swing_t=='charge')&(k.traj=='pull')]
D=pd.DataFrame({'slap45':(s.groupby('name').frame.apply(lambda f:f.between(4,5).mean())*100).round(1),
'pullch78':(c.groupby('name').frame.apply(lambda f:f.between(7,8).mean())*100).round(1),'n_pullch':c.groupby('name').size()})
D.loc[D.n_pullch<50,'pullch78']=None
D.index.name='name'; D.to_csv('frame_extra.csv'); print(D)
