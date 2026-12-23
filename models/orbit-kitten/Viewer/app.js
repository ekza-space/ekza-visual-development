import * as T from 'three'
import {GLTFLoader} from 'three/examples/jsm/loaders/GLTFLoader.js'
import {OrbitControls} from 'three/examples/jsm/controls/OrbitControls.js'
import {RoomEnvironment} from 'three/examples/jsm/environments/RoomEnvironment.js'

const $=sel=>document.querySelector(sel), buttons=sel=>[...document.querySelectorAll(sel)]
const status=$('#status'), view=$('#view'), canvas=$('canvas'), boundary=$('#drag')
const bytes=Uint8Array.from(atob($('#asset').textContent.trim()), c=>c.charCodeAt(0))
$('#asset').remove()
$('#save').href=URL.createObjectURL(new Blob([bytes],{type:'model/gltf-binary'}))
const V=(...p)=>new T.Vector3(...p)
async function init(){
  const renderer=new T.WebGLRenderer({canvas,alpha:true,antialias:true,powerPreference:'high-performance'})
  renderer.setPixelRatio(Math.min(window.devicePixelRatio,2))
  renderer.toneMapping=T.ACESFilmicToneMapping
  renderer.toneMappingExposure=.885
  renderer.shadowMap.enabled=true
  renderer.shadowMap.type=T.PCFShadowMap
  const cam=new T.PerspectiveCamera(29,1,.01,16), scene=new T.Scene()
  const orbit=new OrbitControls(cam,canvas)
  orbit.enablePan=false;orbit.enableDamping=true;orbit.dampingFactor=.117
  orbit.target.set(0,.532,0)
  orbit.minPolarAngle=.28;orbit.maxPolarAngle=1.89
  const studio=new RoomEnvironment(), pmrem=new T.PMREMGenerator(renderer)
  scene.environment=pmrem.fromScene(studio,.05).texture;scene.environmentIntensity=.28
  studio.dispose();pmrem.dispose()
  function light(c,e,x,y,z){
    const l=new T.DirectionalLight(c,e)
    l.position.set(x,y,z);l.target.position.set(0,.55,0)
    scene.add(l,l.target)
    return l
  }
  const key=light(0xffd5b9,1.96,1.8,3.53,2.7)
  key.castShadow=true
  key.shadow.mapSize.set(1024,1024)
  Object.assign(key.shadow.camera,{left:-.71,right:.71,bottom:-.71,top:.71,near:.1,far:8})
  key.shadow.normalBias=.0032;key.shadow.bias=-.00044;key.shadow.radius=3
  light(0x8aa7ff,.86,-2,1.3,1.54)
  light(0x50ceff,3.88,-1.4,1.06,-1.6)
  light(0xffad89,3.21,1.6,2.4,-1.75)
  scene.add(new T.HemisphereLight(0xfff5ec,0x9481ba,.41))
  const floor=new T.Mesh(new T.PlaneGeometry(2.8,2.8),new T.ShaderMaterial({
    transparent:true,depthWrite:false,side:T.DoubleSide,uniforms:{jump:{value:0}},
    vertexShader:'varying vec2 v; void main(){v=position.xy;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
    fragmentShader:'uniform float jump; varying vec2 v;void main(){float d=length(v);float r=abs(d-.477);float w=max(fwidth(d),.0001);float ring=1.-smoothstep(.0007,.002+w,r);float g=exp(-r*41.);float ctr=length(v*vec2(1.,1.8));float a=exp(-ctr*ctr*11.)*(1.-.63*jump);float h=exp(-pow(d*2.15,2.));vec3 c=mix(vec3(.135,.33,.60),vec3(.006,.012,.064),a);c=mix(c,vec3(.10,.74,1.),g);c=mix(c,vec3(.71,.98,1.),ring);gl_FragColor=vec4(c,min(1.,h*.28+ring*.89+g*.49+a*.65));}'
  }))
  floor.rotation.x=-Math.PI/2;floor.position.y=-.002
  const model=await new GLTFLoader().parseAsync(bytes.buffer,'')
  const mixer=new T.AnimationMixer(model.scene),action=mixer.clipAction(model.animations[0])
  action.play()
  const mesh=[],bones=new Map()
  model.scene.traverse(o=>{
    if(o.isSkinnedMesh){
      o.frustumCulled=false;o.castShadow=true;o.receiveShadow=true
      const mat=o.material
      if(mat.name==='Citrine'){
        mat.roughness=.20;mat.color.multiply(new T.Color(1,.70,.65))
        mat.onBeforeCompile=s=>{s.fragmentShader=s.fragmentShader.replace('#include <opaque_fragment>',
           'outgoingLight+=vec3(.95,.21,.005)*(.060+.56*pow(1.-clamp(dot(normal,normalize(vViewPosition)),0.,1.),2.45));\n#include <opaque_fragment>')}
      }
      if(['Cream','Muzzle','Velvet','Lavender','Cable','Rib','Laces'].includes(mat.name)){
        mat.onBeforeCompile=s=>{s.fragmentShader=s.fragmentShader.replace('#include <opaque_fragment>',
        'outgoingLight+=vec3(.29,.32,.43)*pow(1.-clamp(dot(normal,normalize(vViewPosition)),0.,1.),3.3);\n#include <opaque_fragment>')}
      }
      mesh.push({o,mat})
    }
    if(o.isBone) bones.set(o.name,o)
  })
  scene.add(model.scene,floor)
  // Socket markers stay attached to the actual skinned joints. Extra control bones
  // use separate markers, with no artificial link across the eye sockets.
  const rig=new T.Group();scene.add(rig)
  const sphere=new T.SphereGeometry(1,18,12)
  const prism=new T.OctahedronGeometry(1,0)
  const origin=V(0,1,0), a=V(),b=V(),mid=V()
  const joints=[],links=[]
  function overlay(geometry,color,index){
    const material=new T.MeshBasicMaterial({color,depthTest:false,depthWrite:false,transparent:true,toneMapped:false,opacity:1})
    const c=new T.Mesh(geometry,material);c.renderOrder=index;rig.add(c);return c
  }
  for(const [name,o] of bones) {
    const minor=/Lid|Cord|tongue/.test(name), center=/^(head|neck|hips|spine|chest)$/.test(name)
    const ink=center?0xffd78a:minor?0xffb7d9:0x9afffc
    const node=overlay(sphere,ink,32), edge=overlay(sphere,0x0a193a,31)
    const size=minor?.009:.0135
    node.scale.setScalar(size);edge.scale.setScalar(size+.004)
    joints.push({o,node,edge})
    function join(parent,child){
      links.push({parent,child,part:overlay(prism,ink,30),line:overlay(prism,0x071634,29)})
    }
    if(o.parent?.isBone && !minor && !name.endsWith('Ear'))join(o.parent,o)
    let tip
    const dir=name.startsWith('left')?1:-1
    if(name.endsWith('Hand'))tip=V(dir*.061,0,0)
    if(name.endsWith('Foot'))tip=V(0,-.045,.044)
    if(name.endsWith('Ear'))tip=V(dir*.030,.104,0)
    if(name==='head')tip=V(0,.264,0)
    if(name.endsWith('Cord'))tip=V(dir*.027,-.094,.038)
    if(tip){const end=new T.Object3D();end.position.copy(tip);o.add(end);join(o,end)}
  }
  function updateRig(){
    for(const {o,node,edge} of joints){o.getWorldPosition(node.position);edge.position.copy(node.position)}
    for(const {parent,child,part,line} of links){
      parent.getWorldPosition(a);child.getWorldPosition(b)
      const len=b.distanceTo(a),radius=Math.min(.012,len*.17)
      mid.addVectors(a,b).multiplyScalar(.5)
      part.position.copy(mid);line.position.copy(mid)
      part.scale.set(radius,len/2,radius)
      line.scale.set(radius+.003,len/2+.006,radius+.003)
      part.quaternion.setFromUnitVectors(origin,b.sub(a).normalize());line.quaternion.copy(part.quaternion)
    }
  }
  const blueprint=new T.MeshStandardMaterial({color:0x193f61,metalness:.26,roughness:.59,polygonOffset:true,polygonOffsetFactor:1,polygonOffsetUnits:2})
  const lines=new T.MeshBasicMaterial({wireframe:true,color:0x5cdef6,opacity:.23,transparent:true,depthWrite:false,toneMapped:false})
  for(const m of mesh){
    const wire=m.o.clone(false);wire.material=lines;wire.castShadow=false;wire.receiveShadow=false
    wire.renderOrder=5;wire.frustumCulled=false;m.o.parent.add(wire);m.wire=wire
  }
  let mode='beauty',split=.5,width=1,height=1,changed=true
  const poses=buttons('[data-frame]'),modes=buttons('[data-mode]')
  let playing=!matchMedia('(prefers-reduced-motion:reduce)').matches,time=57/30,frame=-1
  function updatePanel(){
    const f=Math.round(time*30)%120
    if(f===frame)return
    frame=f
    $('#frames').value=String(frame)
    $('#frames').style.setProperty('--pct',String(frame/119*100)+'%')
    $('#number').textContent=String(frame+1).padStart(3,'0')
    for(const p of poses)p.setAttribute('aria-pressed',String(frame===Number(p.dataset.frame)&&!playing))
  }
  function play(on){
    playing=on;frame=-1;updatePanel()
    $('#play').setAttribute('aria-label',on?'Пауза':'Воспроизвести')
    $('#symbol').setAttribute('d',on?'M6 4h4v16H6zm8 0h4v16h-4z':'M6 3L21 12 6 21Z')
  }
  function seek(f){
    time=((f%120)+120)%120/30
    play(false);changed=true
  }
  function divide(t){
    split=Math.max(.025,Math.min(.975,t));changed=true
    boundary.style.left=(100*split)+'%';boundary.setAttribute('aria-valuenow',Math.round(split*100))
  }
  for(const el of poses)el.onclick=()=>seek(Number(el.dataset.frame))
  for(const el of modes)el.onclick=()=>{
    mode=el.dataset.mode
    for(const m of modes)m.setAttribute('aria-pressed',String(m===el))
    boundary.hidden=mode!=='split';changed=true
  }
  function drag(ev){divide((ev.clientX-view.getBoundingClientRect().left)/width)}
  boundary.onpointerdown=e=>{boundary.setPointerCapture(e.pointerId);drag(e)}
  boundary.onpointermove=e=>{if(boundary.hasPointerCapture(e.pointerId))drag(e)}
  $('#frames').oninput=e=>seek(Number(e.target.value))
  $('#play').onclick=()=>play(!playing)
  window.addEventListener('keydown',e=>{
    if(e.target.matches('input,button,a'))return
    if(e.code==='Space'){e.preventDefault();play(!playing)}
    if(e.key==='ArrowLeft'||e.key==='ArrowRight'){
      e.preventDefault();const d=e.key==='ArrowLeft'?-1:1
      if(e.target===boundary) divide(split+d*.03)
      else seek(frame+d)
    }
  })
  function reset(){
    const dist=Math.max(1.414,1.083/cam.aspect)/(2*Math.tan(cam.fov*Math.PI/360))
    cam.position.copy(orbit.target).add(V(.125,.148,1).normalize().multiplyScalar(dist))
    orbit.minDistance=dist*.43;orbit.maxDistance=dist*1.35
    orbit.update();changed=true
  }
  orbit.addEventListener('change',()=>{changed=true})
  $('#reset').onclick=()=>{reset();divide(.5)}
  function size(){
    width=view.clientWidth;height=Math.max(1,view.clientHeight)
    cam.aspect=width/height;cam.updateProjectionMatrix()
    renderer.setSize(width,height,false)
    reset()
  }
  new ResizeObserver(size).observe(view)
  function draw(ghost,x,w){
    rig.visible=ghost
    for(const m of mesh){m.o.material=ghost?blueprint:m.mat;m.wire.visible=ghost}
    renderer.setScissor(x,0,w,height)
    renderer.render(scene,cam)
  }
  function render(){
    mixer.setTime(time);model.scene.updateMatrixWorld(true)
    floor.material.uniforms.jump.value=Math.max(0,(bones.get('hips').position.y-.269)/.173)
    if(mode!=='beauty')updateRig()
    const cut=Math.round(width*split)
    renderer.setScissorTest(true)
    if(mode==='split'){draw(true,0,cut);draw(false,cut,width-cut)}
    else draw(mode==='rig',0,width)
    renderer.setScissorTest(false)
  }
  size();play(playing);render()
  status.hidden=true;document.body.dataset.ready='true'
  let last=performance.now()
  function tick(now){
    const dt=Math.min(.1,Math.max(0,(now-last)/1000));last=now
    orbit.update()
    if(playing){time=(time+dt)%4;updatePanel()}
    if(playing||changed)render()
    changed=false;requestAnimationFrame(tick)
  }
  requestAnimationFrame(tick)
}
init().catch(err=>{status.textContent='Не удалось запустить 3D. Проверь поддержку WebGL 2 или открой Orbit-Kitten.mp4.';console.error(err)})
