import sys; f=sys.argv[1]; s=open(f).read(); n0=len(s)
def rep(a,b):
    global s; assert s.count(a)==1,(s.count(a),a[:60]); s=s.replace(a,b)
rep("c=mix(vec3(.50,.495,.47),vec3(.016,.075,.27),f)","c=mix(vec3(.52,.515,.49),vec3(.040,.290,.385),f)")
rep("else if(k<2.5)c=vec3(.024,.155,.140);else c=vec3(.32,.030,.025);","""else if(k<2.5)c=vec3(.030,.230,.225);else if(k<3.5)c=vec3(.40,.050,.030);else if(k<4.5)c=vec3(.27,.262,.240);
 else{float q=-e,w=max(wl,.03);c=mix(vec3(.40,.050,.030),vec3(.070,.082,.030),smoothstep(1.58-w,1.58+w,q+g2*.05));c=mix(c,vec3(.060,.270,.095),smoothstep(1.80-w,1.80+w,q+g2*.05));}""")
a=s.index(" float d=-sl;if(d>1.&&d<204.)"); b=s.index(" pt*=wear;a=mix(a,vec3(.56",a)
s=s[:a]+""" // grid: rows of three and two by turns, a line across the front of each place and its number behind it
 if(sl>14.&&sl<80.){float r=(sl-17.4)/6.5,i=floor(r+.7),d=sl-17.4-i*6.5,w=min(ws,6.),od=mod(i,2.),m=lat-(od>.5?.6:.15),cx=od>.5?(m>0.?1.55:-1.55):clamp(floor(m/3.05+.5),-1.,1.)*3.05;
  float ln=band(d,-.06,.06,w)*band(m-cx,-.46,.46,wl),nr=band(d+1.55,-.09,.09,w)*band(m-cx-.12,-.17,.17,wl)*(.55+.45*sin(m*61.+i*9.));pt=max(pt,max(ln,nr*.8)*step(i,8.5)*step(-.5,i));}
"""+s[b:]
rep("vec3 v=vec3(.215,.180,.138)*c2","vec3 v=vec3(.262,.240,.196)*c2")
rep("float rake=sin(dot(p,vec2(.86,.51))*7.+n2*9.);b=mix(b,n2_.xy*1.9+n3_.xy+vec2(.86,.51)*rake*.10*smoothstep(60.,8.,dist),mg);","float ra=dot(p,vec2(.86,.51))*11.+n2*5.+n1*1.2,rake=sin(ra),rf=smoothstep(70.,12.,dist)*smoothstep(1.2,.3,fwidth(ra));v*=1.+.16*cos(ra)*rf;b=mix(b,n2_.xy*1.9+n3_.xy+vec2(.86,.51)*rake*.42*rf,mg);")
open(f,'w').write(s); print(n0,len(s))
