import trimesh, numpy as np, sys, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d.art3d import Poly3DCollection
def render(meshes, out, views, title=""):
    # meshes: list of (mesh, color)
    fig = plt.figure(figsize=(6*len(views), 6))
    allv = np.vstack([m.vertices for m,_ in meshes])
    lo, hi = allv.min(0), allv.max(0); c=(lo+hi)/2; r=(hi-lo).max()/2
    light = np.array([0.4,-0.5,0.8]); light/=np.linalg.norm(light)
    for i,(el,az) in enumerate(views):
        ax = fig.add_subplot(1,len(views),i+1, projection="3d")
        for m,col in meshes:
            n = m.face_normals
            sh = 0.35+0.65*np.clip(np.abs(n@light),0,1)
            base = np.array(matplotlib.colors.to_rgb(col))
            fc = np.clip(base[None,:]*sh[:,None],0,1)
            pc = Poly3DCollection(m.triangles, facecolors=fc, edgecolors="none", linewidths=0)
            ax.add_collection3d(pc)
        ax.set_xlim(c[0]-r,c[0]+r); ax.set_ylim(c[1]-r,c[1]+r); ax.set_zlim(c[2]-r,c[2]+r)
        ax.set_box_aspect((1,1,1)); ax.view_init(el,az)
        ax.set_xlabel("X"); ax.set_ylabel("Y"); ax.set_zlabel("Z")
        ax.set_title(f"el={el} az={az}")
    fig.suptitle(title); plt.tight_layout(); plt.savefig(out, dpi=80); plt.close()
if __name__=="__main__":
    m = trimesh.load(sys.argv[1]); m.apply_scale(1000)
    render([(m,"#cccccc")], sys.argv[2], [(20,-60),(0,-90),(0,0),(90,-90)])
