// A real 3D storm cloud, worked out at one sample per letter, then handed back as light and colour for each letter.
const VS = `#version 300 es
in vec2 p; void main(){ gl_Position=vec4(p,0,1); }`;
const FS = `#version 300 es
precision highp float; out vec4 o;
uniform vec2 R, org, span; uniform float T, soft, dens, ero, absb, det; uniform int nP, nF; uniform vec4 P[28]; uniform vec4 F[6]; uniform vec3 Fc[6]; uniform vec3 moon, amb, moonDir, low;
float h(vec3 p){ p=fract(p*.1031); p+=dot(p,p.zyx+31.32); return fract((p.x+p.y)*p.z); }
float vn(vec3 p){ vec3 i=floor(p),f=fract(p); f=f*f*(3.-2.*f);
  return mix(mix(mix(h(i),h(i+vec3(1,0,0)),f.x),mix(h(i+vec3(0,1,0)),h(i+vec3(1,1,0)),f.x),f.y),mix(mix(h(i+vec3(0,0,1)),h(i+vec3(1,0,1)),f.x),mix(h(i+vec3(0,1,1)),h(i+vec3(1,1,1)),f.x),f.y),f.z); }
const mat3 M=mat3(0.,.8,.6,-.8,.36,-.48,-.6,-.48,.64);
float fb(vec3 p,int n){ float a=.5,s=0.; for(int i=0;i<n;i++){ s+=a*vn(p); p=M*p*2.03; a*=.5; } return s; }
float wo(vec3 p){ vec3 i=floor(p),f=fract(p); float m=1.; for(int x=-1;x<=1;x++)for(int y=-1;y<=1;y++)for(int z=-1;z<=1;z++){ vec3 g=vec3(x,y,z),c=i+g; vec3 q=g+vec3(h(c),h(c+17.3),h(c+41.7))-f; m=min(m,dot(q,q)); } return sqrt(m); }
float shape(vec3 p){ float s=0.; for(int i=0;i<nP;i++){ vec3 d=p-P[i].xyz; float r=abs(P[i].w); if(P[i].w<0.) d.y*=2.6; float v=1.-length(d)/r; s+=exp(9.*v); } return log(s+1e-6)/9.; }
float den(vec3 p,int n){ float s=shape(p); if(s<-ero*.62) return 0.; vec3 q=p+vec3(-T*.030,0.,T*.012); q+=.10*(vec3(fb(q*2.3,3),fb(q*2.3+9.,3),fb(q*2.3+21.,3))-.45);
  float b=(1.-wo(q*2.7))*.58; if(n>1) b+=(1.-wo(q*6.1+3.))*.28; else b+=.14; if(n>2) b+=(1.-wo(q*13.+9.))*.14; else b+=.07;
  float base=smoothstep(-1.05,-.55,p.y*1.); return clamp((s+(b-.56)*ero)*soft,0.,1.); }
void main(){
  vec2 uv=org+span*(gl_FragCoord.xy/R); vec3 ro=vec3(uv,-1.1); float tr=1.; vec3 col=vec3(0.); const int N=60; float dz=2.2/float(N); float j=h(vec3(gl_FragCoord.xy,3.));
  for(int i=0;i<N;i++){ vec3 p=ro+vec3(0,0,dz*(float(i)+j)); float d=den(p,3); if(d<.004) continue;
    float l=0., st=.035, ds=0.; for(int k=0;k<5;k++){ ds+=st; l+=den(p+moonDir*ds,k<2?2:1)*st; st*=1.75; }
    float up=den(p+vec3(0.,.10,-.05),2), dn=den(p+vec3(0.,-.09,-.06),2);                       // how buried this point is: gives the folds their own shadow
    float sh=exp(-l*absb*9.)*.78+exp(-l*absb*2.0)*.22, pw=.35+.65*(1.-exp(-d*3.));
    vec3 c=moon*sh*pw+amb*(.30+1.5*(1.-up))*(.6+.8*clamp(p.y+.35,0.,1.))+low*(1.-dn)*(1.-clamp(p.y+.55,0.,1.));
    for(int k=0;k<nF;k++){ vec3 e=p-F[k].xyz; float q=dot(e,e); c+=Fc[k]*F[k].w*(exp(-q*20.)*.9+.010/(q+.035))*(.25+d)*(.45+.75*(1.-up)); }
    float a=1.-exp(-d*dens*dz); col+=tr*a*c; tr*=1.-a; if(tr<.01) break; }
  o=vec4(col,1.-tr); }`;
export function makeCloud(){
  const cv=new OffscreenCanvas(16,16), gl=cv.getContext('webgl2',{premultipliedAlpha:false}); gl.getExtension('EXT_color_buffer_float');
  const sh=(t,s)=>{ const x=gl.createShader(t); gl.shaderSource(x,s); gl.compileShader(x); if(!gl.getShaderParameter(x,gl.COMPILE_STATUS)) throw Error(gl.getShaderInfoLog(x)); return x; };
  const pr=gl.createProgram(); gl.attachShader(pr,sh(gl.VERTEX_SHADER,VS)); gl.attachShader(pr,sh(gl.FRAGMENT_SHADER,FS)); gl.linkProgram(pr); if(!gl.getProgramParameter(pr,gl.LINK_STATUS)) throw Error(gl.getProgramInfoLog(pr));
  gl.useProgram(pr); const b=gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER,b); gl.bufferData(gl.ARRAY_BUFFER,new Float32Array([-1,-1,3,-1,-1,3]),gl.STATIC_DRAW); const a=gl.getAttribLocation(pr,'p'); gl.enableVertexAttribArray(a); gl.vertexAttribPointer(a,2,gl.FLOAT,false,0,0);
  const U=n=>gl.getUniformLocation(pr,n); let tex=null,fb=gl.createFramebuffer(),size='';
  // o: {cols,rows,t,puffs:[[x,y,z,r]],flashes:[{p:[x,y,z],i,c:[r,g,b]}],org,span,...}; answer: Float32Array rgba per letter, top row first
  return o=>{ const {cols:W,rows:H}=o; if(size!==W+'x'+H){ size=W+'x'+H; if(tex) gl.deleteTexture(tex); tex=gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D,tex); gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA32F,W,H,0,gl.RGBA,gl.FLOAT,null); gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MIN_FILTER,gl.NEAREST); gl.bindFramebuffer(gl.FRAMEBUFFER,fb); gl.framebufferTexture2D(gl.FRAMEBUFFER,gl.COLOR_ATTACHMENT0,gl.TEXTURE_2D,tex,0); }
    gl.viewport(0,0,W,H); gl.uniform2f(U('R'),W,H); gl.uniform2f(U('org'),...(o.org||[-1.78,-1])); gl.uniform2f(U('span'),...(o.span||[3.56,2])); gl.uniform1f(U('T'),o.t||0); gl.uniform1f(U('soft'),o.soft||4.6); gl.uniform1f(U('dens'),o.dens||46); gl.uniform1f(U('ero'),o.ero??1.15); gl.uniform1f(U('absb'),o.absb??2.3); gl.uniform1f(U('det'),o.det??.42);
    gl.uniform1i(U('nP'),o.puffs.length); gl.uniform4fv(U('P'),new Float32Array(o.puffs.flat())); const f=o.flashes||[]; gl.uniform1i(U('nF'),f.length);
    if(f.length){ gl.uniform4fv(U('F'),new Float32Array(f.flatMap(k=>[...k.p,k.i]))); gl.uniform3fv(U('Fc'),new Float32Array(f.flatMap(k=>k.c))); }
    gl.uniform3f(U('moon'),...(o.moon||[1.25,1.32,1.6])); gl.uniform3f(U('amb'),...(o.amb||[.035,.045,.15])); gl.uniform3f(U('low'),...(o.low||[.10,.02,.12])); const m=o.moonDir||[-.4,.85,-.12],ml=Math.hypot(...m); gl.uniform3f(U('moonDir'),...m.map(v=>v/ml));
    gl.drawArrays(gl.TRIANGLES,0,3); const px=new Float32Array(W*H*4); gl.readPixels(0,0,W,H,gl.RGBA,gl.FLOAT,px);
    const out=new Float32Array(W*H*4); for(let y=0;y<H;y++) out.set(px.subarray((H-1-y)*W*4,(H-y)*W*4),y*W*4); return out; };
}
