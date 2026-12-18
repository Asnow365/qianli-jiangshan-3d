"""Adjust the shared day and moon rasterizer to the geographic model."""
from pathlib import Path
import os
p=Path(os.getenv('BASE','..'))/'src'/'canal.cpp'
s=p.read_text()
s=s.replace('1810,NY=63,NZ=189','638,NY=50,NZ=679').replace('V{40,6,93}','V{386,4,352}')
s=s.replace('24800,3250,10.f,{1288,0,0}', '9350,9160,8.f,{-122,0,-98}')
s=s.replace('V l{2800,800,800},h{-800,-800,-800}','V l{5000,5000,5000},h{-5000,-5000,-5000}')
s=s.replace('400*int(floorf(p.z/7))','511*int(floorf(p.z/7))')
s=s.replace('z=t.uv[2]*.01f','z=t.uv[2]*.1f').replace('k.dist+114','k.dist*1.52f+160')
s=s.replace('  if(ortho)return fabsf(d.dot(right))','  if(ortho)return z+r<0||z-r>2*k.dist||fabsf(d.dot(right))')
s=s.replace('z-r>k.dist+185','z-r>k.dist+633')
s=s[:s.index(' if(h<.16f){\n  for(int i=0;i<3')]+s[s.index(' return bg;\n}',s.index(' if(h<.16f){\n  for(int i=0;i<3')):]
s=s[:s.index(' float cover=ramp(k.dist')]+''' float cover=ramp(k.dist*.52f,k.dist*1.42f+24,d);
 float haze=ramp(0.f,149.f,d)*ramp(10.f,-3.f,p.y);
 float vapor=.016f+.083f*cover+.064f*haze+.33f*ramp(k.dist,k.dist+217.f,d)+.26f*ramp(k.dist+92.f,k.dist+432.f,d)+.42f*ramp(k.dist+397.f,k.dist+615.f,d);
 V tint=mix(a.fog,mix(V{.43,.78,.80},V{.12,.24,.36},a.night),.47f*ramp(k.dist*.91f,k.dist+145.f,d));
 if(m.ortho){
   vapor=.019f+.035f*cover+.21f*ramp(k.dist-10,k.dist+170,d)+.51f*ramp(k.dist+145,k.dist*1.92f,d)+ramp(k.dist*1.85f,k.dist*1.98f,d);
   tint=mix(a.fog,V{.72,.80,.68},.61f);
 }
''' +s[s.rindex('if(!m.reflected){',0,s.index('float billow')):]
s=s.replace('vapor+=.21f*ramp(8.9f+5.f*billow','vapor+=.26f*ramp(11.9f+7.f*billow')
s=s.replace('(.022f*ao+.032f*min(2.f,edge))','(.023f*ao+.057f*min(2.f,edge))')
s=s.replace('V{.303,.519,.474}','V{.224,.562,.557}').replace('V{.16,.26,.254}','V{.104,.277,.298}')
s=s.replace('a.fill=palette({.504,.562,.663}','a.fill=palette({.544,.588,.69}')
s=s.replace(' V key=a.key*(.327f+.72f*max(0.f,diff));',' V key=a.key*(.38f+.65f*max(0.f,diff));if(t.id!=5)direct=mix(direct,ramp(.42,.54,direct),.63f);')
s=s.replace(' float blurScale=', ' float blurScale=')
s=s.replace('addRadiance(p,.26f)','addRadiance(p,.061f)').replace('a.lights*bounce*.84f','a.lights*bounce*.57f')
s=s.replace('(.209f+.35f*a.lights)','(.209f+.209f*a.lights)').replace('(.223f+.725f*a.lights)','(.223f+.231f*a.lights)')
s=s.replace('flicker*a.lights*pattern','flicker*a.lights*pattern*.84f')
Path('demo/paint.cpp').write_text(s)
with open('demo/paint.cpp','a') as out:
 out.write('''
extern "C" void storeShade(unsigned short *buf){
 for(int j=0;j<4096;j++)for(int i=0;i<4096;i++){
   int x=int(fixedShadow.bx)+i-2048;
   int z=int(fixedShadow.bz)+j-2048-512;
   *buf++=static_cast<unsigned short>(clamp(roundf((1+fixedShadow.z[z*fixedShadow.w+x])*900),0.f,65535.f));
 }
}
''')
