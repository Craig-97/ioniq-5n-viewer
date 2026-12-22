import sys
for p in sys.argv[1:]:
    s=open(p).read(); a="if(k>5.5){float q=fract"; assert s.count(a)==1; s=s.replace(a,"if(k>9.5){float q=fract")
    a="else if(k<2.5)c=vec3(.030,.230,.225);else if(k<3.5)c=vec3(.330,.032,.011);else if(k<4.5)c=vec3(.27,.262,.240);\n else{"; assert s.count(a)==1
    s=s.replace(a,"else if(k<2.5)c=vec3(.21,.205,.19);else if(k<3.5)c=vec3(.355,.030,.014);else if(k<4.5)c=vec3(.27,.262,.240);else if(k>7.5)c=vec3(.62,.37,.018);\n else if(k>5.5){float w=max(wl,.03);c=vec3(.030,.265,.092);if(k>6.5)c=mix(c,vec3(.355,.030,.014),smoothstep(3.15-w,3.15+w,-e+g2*.05));}\n else{")
    open(p,'w').write(s)
