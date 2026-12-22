from photo import *
h=[(480+(x-900)*220/900,-470-y*230/900) for x,y in((1110,105),(1200,130),(1330,250),(1450,115),(1690,320),(1600,440),(1440,640),(1240,760),(1040,600),(1170,430),(980,230))]
m=mask(h,6); r=(nd.maximum_filter(m[...,0],121)>0)&(m[...,0]<.02); g=a[r].reshape(-1,3).mean(0)/b[r].reshape(-1,3).mean(0); print('2018 gain',g.round(2)); a=a*(1-m)+b*g*m
t=mask([(0,72),(18,26),(90,-8),(30,-34),(2,-101),(-24,-38),(-81,-14),(-20,20)],2.2); rng=np.random.default_rng(3); n=nd.gaussian_filter(rng.standard_normal((N,N)),1)*9+nd.gaussian_filter(rng.standard_normal((N,N)),14)*120
yy,xx=np.mgrid[:N,:N]; sl=((((xx+yy)//11)%2)^(((xx-yy)//11)%2))*5.; a=a*(1-t)+(np.array([150,146,138.])+(n+sl)[...,None])*t
# aerial haze out: a little more contrast and warmth
a=np.clip(a,0,255); lo,hi=np.percentile(a[::7,::7],[.5,99.6]); a=np.clip((a-lo)/(hi-lo),0,1); a=(a**.92)*np.array([1.02,1.,.95])*250; Image.fromarray(np.clip(a,0,255).astype('u1')).save('spots/hd/france_p.png'); c=N//2; im=Image.fromarray(np.clip(a,0,255).astype('u1')); im.crop((c-300,c-300,c+1500,c+1500)).resize((1100,1100)).save('c2.jpg')
