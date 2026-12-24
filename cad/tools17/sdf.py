import sys,numpy as np; sys.path.insert(0,'.')
import wire_router as wr
k=sys.argv[1]; a={'':dict(),'_k':dict(zones=wr.KEEPOUT),'_cu':dict(only=wr.COPPER)}[k]
np.save(f'out_tower17/sdf{k}.npy',wr.obstacle_field(('w_','tie_'),**a)); print('sdf'+k,'done')
