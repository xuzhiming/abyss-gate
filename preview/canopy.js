import * as T from 'three'

// View-dependent scattering all the way to the zenith. No visible cylinder cap at walking height.
export function canopy(){
 const material=new T.ShaderMaterial({
    side:T.BackSide,depthWrite:false,
    vertexShader:`
     varying vec3 dir;
     void main(){
       dir=position;
       gl_Position=projectionMatrix*viewMatrix*modelMatrix*vec4(position,1.);
     }`,
    fragmentShader:`
     varying vec3 dir;
     float hash(vec2 p){
       vec3 p3=fract(vec3(p.xyx)*.1031);p3+=dot(p3,p3.yzx+33.33);
       return fract((p3.x+p3.y)*p3.z);
     }
     float cloud(vec2 p){
       vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);
       return mix(mix(hash(i),hash(i+vec2(1.,0.)),f.x),
         mix(hash(i+vec2(0.,1.)),hash(i+vec2(1.,1.)),f.x),f.y);
     }
     void main(){
       vec3 d=normalize(dir);
       float up=smoothstep(-.28,1.,d.z);
       vec2 p=d.xy/max(.2,d.z+.18)*4.;
       float a=cloud(p*.7)+.6*cloud(p*1.5)+.27*cloud(p*3.9);
       float b=cloud(p*3.7+a*.9)+.4*cloud(p*9.+a);
       float net=exp(-12.*abs(b-.61));
       vec2 ang=normalize(d.xy+vec2(.001))*22.;
       float ray=cloud(ang*.65+d.z*.4)*.63+.37*cloud(ang*2.+d.z*.5);
       float shaft=pow(ray,4.)*(1.-smoothstep(.4,.99,d.z));
       float disc=pow(max(0.,dot(d,normalize(vec3(.13,.35,.86)))),13.);
       vec3 col=vec3(.001,.023,.041)+vec3(.003,.088,.119)*up
           +vec3(.003,.45,.51)*(shaft*2.+up*up*(.28*a+net*.16))
           +vec3(.24,.89,.91)*disc*max(0.,a-.4)*(.81+net);
       gl_FragColor=vec4(col*smoothstep(-.61,.13,d.z),1.);
       #include <tonemapping_fragment>
       #include <colorspace_fragment>
     }`
 })
 const sky=new T.Mesh(new T.SphereGeometry(55,48,24),material)
 sky.visible=false
 return sky
}
