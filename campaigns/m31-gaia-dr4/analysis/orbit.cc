// Four rigid haloes. Stop at first MW-M31 crossing of 20 kpc.
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <vector>
#include <algorithm>
#include <cstring>
constexpr double G=4.498502151469554e-6,K=1.0227121650537077,PI=3.141592653589793,RHO=277.536627*.677*.677;
struct Body{double x[3],v[3],m,m0,c,r,rs,mf,vm;bool alive;void shape(){r=cbrt(3*m0/(4*PI*200*RHO));rs=r/c;mf=log1p(c)-c/(1+c);vm=sqrt(G*m0/r*.216*c/mf);}};
void accel(Body* b,double a[][3]){memset(a,0,12*sizeof(double));for(int i=0;i<3;i++)for(int j=i+1;j<4;j++){if(!b[i].alive||!b[j].alive)continue;double d[3],r2=0;for(int k=0;k<3;k++){d[k]=b[j].x[k]-b[i].x[k];r2+=d[k]*d[k];} double r=sqrt(r2)+1.e-9,rr=r*r+400,ff=G/(sqrt(rr)*rr);for(int k=0;k<3;k++){a[i][k]+=ff*b[j].m*d[k];a[j][k]-=ff*b[i].m*d[k];}int h=b[i].m>=b[j].m?i:j,s=i+j-h;auto& H=b[h]; auto& S=b[s];r=std::max(r,10.);if(r>=H.r)continue;double eps=S.rs>=8?2.2*S.rs-14:.45*S.rs;if(r<=eps)continue;double x=r/H.rs,rho=H.m/(4*PI*H.rs*H.rs*H.rs*H.mf*x*(1+x)*(1+x));double sig=H.vm*1.4393*pow(x,.354)/(1+1.1756*pow(x,.725)),dv[3],v2=0;for(int k=0;k<3;k++){dv[k]=S.v[k]-H.v[k];v2+=dv[k]*dv[k];}double v=std::max(sqrt(v2),5*K),z=v/(sqrt(2.)*sig),bf=erf(z)-2*z/sqrt(PI)*exp(-z*z),ad=-4*PI*G*G*S.m*rho*log(r/eps)*bf/(v*v*v*(H.m+S.m));for(int k=0;k<3;k++){a[s][k]+=ad*H.m*dv[k];a[h][k]-=ad*S.m*dv[k];}}}
double dist2(Body &p,Body &q){double d=0;for(int k=0;k<3;k++){double t=p.x[k]-q.x[k];d+=t*t;}return d;}
double first(const double* in,double dt){Body b[4];double a[4][3];int nt=lround(10/dt);for(int i=0;i<4;i++){for(int k=0;k<3;k++){b[i].x[k]=in[3*i+k];b[i].v[k]=in[12+3*i+k];}b[i].m=b[i].m0=in[24+i];b[i].c=in[28+i];b[i].alive=true;b[i].shape();}accel(b,a);for(int t=1;t<=nt;t++){for(int i=0;i<4;i++)if(b[i].alive)for(int k=0;k<3;k++){b[i].v[k]+=.5*dt*a[i][k];b[i].x[k]+=dt*b[i].v[k];}accel(b,a);for(int i=0;i<4;i++)if(b[i].alive)for(int k=0;k<3;k++)b[i].v[k]+=.5*dt*a[i][k];for(int s:{3,2})for(int h:{0,1,2})if(s!=h&&b[s].alive&&b[h].alive&&dist2(b[s],b[h])<400){auto& S=b[s];auto& H=b[h];double mass=S.m+H.m;for(int k=0;k<3;k++){H.v[k]=(S.m*S.v[k]+H.m*H.v[k])/mass;H.x[k]=(S.m*S.x[k]+H.m*H.x[k])/mass;}if(S.m>H.m){H.c=S.c;H.shape();}H.m=mass;S.alive=false;}if(dist2(b[0],b[1])<400)return dt*t;}return INFINITY;}
int main(int argc,char**argv){if(argc!=5)return 2;int n=atoi(argv[1]);double dt=atof(argv[2]);FILE*f=fopen(argv[3],"rb");if(!f)return 3;std::vector<double>in(32*n),out(n);if(fread(in.data(),sizeof(double),in.size(),f)!=in.size())return 4;fclose(f);
#pragma omp parallel for schedule(dynamic,32)
for(int i=0;i<n;i++)out[i]=first(&in[32*i],dt);f=fopen(argv[4],"wb");if(!f)return 5;bool ok=fwrite(out.data(),sizeof(double),n,f)==size_t(n);fclose(f);return ok?0:6;}
