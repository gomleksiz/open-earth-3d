# true-ortho colour: sharpened aerial photo sampled in the city grid, with roof lean corrected by measured height
import sys; sys.path.insert(0,'code'); from grade import *
m=np.load('sf/m.npz'); _,kx,ky=np.load('sf/lean.npy'); M=3072
s=np.asarray(Image.open('sf/n_city_sr.png')); h=np.where(m['bld'],m['d']-G['dtm'],0).astype('f4'); h=nd.maximum_filter(h,3)
c=(np.arange(M)+.5)*(2*H/M)-H; X,Y=np.meshgrid(c,-c); j=((X+H)/.25).astype(int).clip(0,N-1); i=((H-Y)/.25).astype(int).clip(0,N-1); hh=h[i,j]; X=X+kx*hh; Y=Y+ky*hh
e=X*np.cos(t)+Y*np.sin(t); q=-X*np.sin(t)+Y*np.cos(t); u=(e0+(e*np.cos(conv)-q*np.sin(conv))*.9996-(lo0+90))/.15-.5; v=(la0+630-n0-(e*np.sin(conv)+q*np.cos(conv))*.9996)/.15-.5
o=np.stack([nd.map_coordinates(s[...,k],[v,u],order=1,mode='nearest') for k in range(3)],2); Image.fromarray(o).save('sf/color.png')
