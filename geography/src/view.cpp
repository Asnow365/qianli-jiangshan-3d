// Landscape rasterizer. World distances are metres. The sky never invents relief.
#include <bits/stdc++.h>
using namespace std;
using B=unsigned char;
struct V{
 float x,y,z;
 V operator+(V a)const{return {x+a.x,y+a.y,z+a.z};}
 V operator-(V a)const{return {x-a.x,y-a.y,z-a.z};}
 V operator*(float a)const{return {x*a,y*a,z*a};}
 V operator*(V a)const{return {x*a.x,y*a.y,z*a.z};}
 float dot(V a)const{return x*a.x+y*a.y+z*a.z;}
 V unit()const{return *this*(1.f/sqrtf(dot(*this)+1e-16f));}
};
template<class T>T mix(T a,T b,float k){return a+(b-a)*k;}
float sat(float x){return clamp(x,0.f,1.f);}
float sq(float x){return x*x;}
float step(float a,float b,float x){float t=sat((x-a)/(b-a));return t*t*(3-2*t);}
float hash2(int a,int b){
 unsigned h=(a*1664525u)^(b*4131583u);h^=h>>16;h*=2246822519u;h^=h>>15;h*=3266489917u;return (h>>16)/65535.f;
}
float noise(float u,float v){
 int x=floorf(u),y=floorf(v);
 float dx=u-x,dy=v-y;dx*=dx*(3-2*dx);dy*=dy*(3-2*dy);
 return mix(mix(hash2(x,y),hash2(x+1,y),dx),mix(hash2(x,y+1),hash2(x+1,y+1),dx),dy);
}
float fb(float x,float y){
 return .54f*noise(x,y)+.27f*noise(x*1.6f+.92f*y,y*1.54f-1.17f*x)+.134f*noise(x*3.74f,y*4.1f)+.056f*noise(x*9,y*8);
}
constexpr int X=2801,Y=2401;
static float H[Y][X];static B C[Y][X][4];
static vector<float> depth;
static vector<V> pix;
int W,L;
inline V dye(int i,int j){B* c=C[j][i];return {float(c[0]),float(c[1]),float(c[2])};}
void tri(V a,V b,V c){
 if(min({a.z,b.z,c.z})<=0)return;
 int x0=max(0,(int)ceilf(min({a.x,b.x,c.x}))),x1=min(W-1,(int)floorf(max({a.x,b.x,c.x})));
 if(x0>x1)return;
 int y0=max(0,(int)ceilf(min({a.y,b.y,c.y}))),y1=min(L-1,(int)floorf(max({a.y,b.y,c.y})));
 if(y0>y1)return;
 V p=b-a,q=c-a;
 float det=p.x*q.y-p.y*q.x;
 if(fabsf(det)<.000001f)return;
 float k=1/det,ux=q.y*k,uy=-q.x*k,vx=-p.y*k,vy=p.x*k;
 for(int y=y0;y<=y1;y++){
  float u=(x0-a.x)*ux+(y-a.y)*uy,v=(x0-a.x)*vx+(y-a.y)*vy;
  auto t=depth.data()+W*y;
  for(int x=x0;x<=x1;x++,u+=ux,v+=vx)
   if(u>=-.0001f&&v>=-.0001f&&u+v<=1.0001f)t[x]=max(t[x],a.z+u*p.z+v*q.z);
 }
}
extern "C" void init(){
 FILE* f=fopen("data/raster.bin","rb");assert(f&&fread(H,1,sizeof H,f)==sizeof H);fclose(f);
 f=fopen("data/ink.bin","rb");assert(f&&fread(C,1,sizeof C,f)==sizeof C);fclose(f);
}
// p: target east,height,south, radius,yaw,pitch, focal in heights, time, warmth,
// horizontal parallel extent (0 = perspective), grid increment, sky disc X,Y.
extern "C" void draw(int w,int h,const float* p,B* pixels){
 W=w;L=h;depth.assign(size_t(W)*L,0);pix.resize(depth.size());
 float d=p[3],a=p[4]*.017453293f,b=p[5]*.017453293f,t=p[7],dawn=p[8];
 bool ortho=p[9]>0;
 float fx=ortho?W/p[9]:h*p[6],mx=(W-1)*.5f,my=(L-1)*.5f;
 V forward={-sinf(a)*cosf(b),-sinf(b),-cosf(a)*cosf(b)},right={cosf(a),0,-sinf(a)},up={-sinf(a)*sinf(b),cosf(b),-cosf(a)*sinf(b)};
 V center={p[0],p[1],p[2]},eye=center-forward*d;
 auto project=[&](V P){
  V v=P-eye;float z=v.dot(forward);
  if(z<=1)return V{0,0,-1};
  float q=ortho?fx:fx/z;
  return V{mx+v.dot(right)*q,my-v.dot(up)*q,ortho?(3*d-z):1/z};
 };
 int inc=p[10];
 // Block frustum culling with conservative elevation bounds.
 int tile=40*inc;V prev[41],thisrow[41];
 for(int row=0;row<Y-1;row+=tile)for(int col=0;col<X-1;col+=tile){
  int end=min(col+tile,X-1),last=min(row+tile,Y-1);
  V ref={15.f*(col+end)-42000,710.f,15.f*(row+last)-36000};
  V z=ref-eye;
  float r=tile*21.3f+800.f,fz=forward.dot(z),s=ortho?1:fz;
  if(fz+r<0||fabsf(z.dot(right))>s*(mx/fx)+r*(1.f+(ortho?0:mx/fx))||fabsf(z.dot(up))>s*(my/fx)+r*(1+(ortho?0:my/fx)))continue;
  for(int j=row;j<=last;j+=inc){
   for(int i=col,k=0;i<=end;i+=inc,k++){
    thisrow[k]=project({30.f*i-42000,H[j][i],30.f*j-36000});
    if(j>row&&k){
     tri(prev[k-1],thisrow[k-1],thisrow[k]);tri(prev[k-1],thisrow[k],prev[k]);
    }
   }
   memcpy(prev,thisrow,sizeof(prev));
  }
 }
 V horizon=mix(V{246,222,170},V{248,175,102},dawn);
 V zenith=mix(V{55,125,149},V{88,110,135},dawn);
 V mist=mix(V{218,221,177},V{228,169,116},dawn);
 V blue=mix(V{126,176,174},V{125,127,139},dawn);
 V sun=(forward+right*((p[11]-.5f)*W/(ortho?L*1.54f:fx))+up*((.5f-p[12])*L/(ortho?L*1.54f:fx))).unit();
 const V gleam=mix(V{255,240,174},V{255,184,82},dawn);
 for(int y=0,k=0;y<L;y++)for(int x=0;x<W;x++,k++){
  V off=right*((x-mx)/fx)+up*((my-y)/fx);
  V ray=ortho?forward:(forward+off);
  V dir=ray.unit();
  float z=depth[k];
  float dist=z>0?(ortho?3*d-z:1/z):1e6;
  V pos=eye+ray*dist;if(ortho)pos=pos+off;
  float Xs=x/float(W),Ys=y/float(L);
  float radius=hypotf((Xs-p[11])*W/L,Ys-p[12]);
  float halo=.018f/(.029f+radius*radius);
  V mainSky=ortho?mix(horizon,zenith,step(.84f,-.75f,Ys)):mix(horizon,zenith,step(-.04f,.27f,dir.y));
  V sky=mainSky;
  if(ortho||dir.y>-.27f){
   float sx=(x-mx)/L,sy=(y-my)/L;
   float u=ortho?sx*.37f:dir.x*3+dir.z;
   float v=ortho?sy*6.8f:dir.y*32;
   float mass=fb(u+t*.008f,v);
   float cloud=step(.36f,.82f,mass+.16f*(fb(2.7f*u-.011f*t,2.11f*v+.45f*mass)-.45f));
   sky=mix(sky,V{255,242,203},.47f*cloud);
   sky=sky+gleam*(.283f*halo);
   sky=mix(sky,V{251,210,133},.22f*step(.17f,.015f,radius));
   float disk=.036f+.009f*dawn;
   sky=mix(sky,V{255,255,247},step(disk+.0025f,disk-.002f,radius));
  }
  if(z<=0){pix[k]=sky;continue;}
  float u=clamp((pos.x+42000)/30,0.f,X-1.001f),v=clamp((pos.z+36000)/30,0.f,Y-1.001f);
  int i=u,j=v;float l=u-i,m=v-j;
  V dye0=mix(mix(dye(i,j),dye(i+1,j),l),mix(dye(i,j+1),dye(i+1,j+1),l),m);
  float wet=mix(mix(float(C[j][i][3]),float(C[j][i+1][3]),l),mix(float(C[j+1][i][3]),float(C[j+1][i+1][3]),l),m)/255.f;
  float space=ortho?dist-d:dist;
  float grad=ortho?step(-9500,14000,space):step(.34f*d,2.06f*d+3200,dist);
  float low=step(940,30,pos.y);
  float fog=ortho?.031f+.615f*grad:.027f+.52f*grad+.35f*step(d+6100,d+27000,dist);
  float sw=fb(u*.021f+t*.009f+.41f*pos.y/400,v*.017f-t*.005f);
  float valley=step(1370.f,490.f,pos.y)*step(95.f,478.f,pos.y);
  float wisps=step(.38f,.83f,sw)*(.094f+.406f*grad)*low;
  wisps+=.445f*step(.418f,.769f,sw)*valley*step(-.5f,.64f,grad);
  fog+=wisps*(1-fog)*(.82f+.55f*dawn);
  float edge=min(42000-fabsf(pos.x),36000-fabsf(pos.z));
  float cut=step(6900,260,edge);
  cut=max(cut,ortho?step(11700,21800,space):step(d+8300,d+25300,dist)*.8f);
  float gran=noise(u*1.86f,v*1.81f);
  float stripe=noise(u*2.8f+1.45f*gran+pos.y*.006f,v*1.95f+.008f*pos.y);
  float scribble=noise(7.7f*u+2.8f*stripe,.028f*pos.y+5.3f*v);
  V land=dye0*(.976f+.045f*gran+.19f*(stripe-.5f)+.091f*(scribble-.5f)-.175f*step(.75f,1,gran)*step(.42f,.87f,scribble));
  land=land*mix(V{1,.993f,.918f},V{1.12f,.834f,.72f},dawn);
  if(wet>.03f){
   float q=u*.87f+v*.42f,s=v*.87f-u*.42f;
   float r=noise(q*.87f+t*.42f,s*3.12f+.44f*t)-.5f;
   float e=noise(q*.42f-.22f*t,s*1.7f+.59f*t)-.5f;
   float tiny=noise(q*1.93f-.6f*t,s*6.8f+t)-.5f;
   float reflection=ortho?expf(-sq((Xs-p[11])/.098f)):sq(sat(1-abs((dir.x*sun.z-dir.z*sun.x)+.035f*r)/.277f));
   float glitter=step(.18f,.55f,.57f*r+.61f*e+.34f*tiny);
   V lake=mix(dye0,V{62,132,132},.39f);
   lake=mix(lake,sky,ortho?.23f:.095f+.325f*sq(sat(dir.y+1)));
   lake=lake+gleam*(.038f*(r+e)+(.167f+reflection*1.14f)*glitter+reflection*(.19f+.16f*dawn+.195f*r+.15f*e));
   land=mix(land,lake,step(.08f,.92f,wet));
   fog*=1-.17f*wet;
  }
  V tint=mix(blue,mist,.297f+.453f*low+.22f*grad);
  V out=mix(land,tint,sat(fog));
  out=mix(out,sky,cut);
  pix[k]=out;
 }
 for(int y=0,k=0;y<L;y++)for(int x=0;x<W;x++,k++){
  V c=pix[k];
  if(depth[k]&&x>0&&y>0&&x<W-1&&y<L-1){
   float f=min({depth[k-1],depth[k+1],depth[k-W],depth[k+W]});
   float jump=ortho?(depth[k]-f)/2200:(depth[k]-f)/depth[k]*3.7f;
   float alpha=ortho?step(-15100,-3300,3*d-depth[k]-d):step(d+16400,d+3100,1.f/depth[k]);
   if(ortho)alpha=step(10800,0,2*d-depth[k]);
   if(f>0)c=c*(1-.258f*step(.075f,.85f,jump)*alpha);
  }
  float vignette=ortho?1.f:1-.177f*(sq((x-mx)/W)+sq((y-my)/L));
  float speck=(hash2(x,y)-.5f)*3.97f+(hash2(x/7,y)-.5f)*1.7f;
  auto byte=[&](float a){a=a*vignette+speck;return B(clamp(a,0.f,255.f));};
  pixels[k*3]=byte(c.x);pixels[k*3+1]=byte(c.y);pixels[k*3+2]=byte(c.z);
 }
}
