import * as THREE from 'three';
export function createScene(canvas:HTMLCanvasElement): {pause:()=>void;resume:()=>void;dispose:()=>void} | null {
  let renderer:THREE.WebGLRenderer;
  try {renderer=new THREE.WebGLRenderer({canvas,alpha:true,antialias:window.devicePixelRatio<2,powerPreference:'low-power'});} catch {return null;}
  const scene=new THREE.Scene();
  const camera=new THREE.PerspectiveCamera(38,1,.1,100); camera.position.set(0,1.5,11);
  renderer.setPixelRatio(Math.min(window.devicePixelRatio,window.innerWidth<768?1:1.5));
  const group=new THREE.Group();scene.add(group);
  const light=new THREE.HemisphereLight(0xffffff,0x3d3321,2.4);scene.add(light);
  const sun=new THREE.DirectionalLight(0xffdfb6,2.6);sun.position.set(4,8,7);scene.add(sun);
  const geometry=new THREE.BoxGeometry(3.2,.18,.73);
  const materials=[new THREE.MeshStandardMaterial({color:0xa67649,roughness:.8}),new THREE.MeshStandardMaterial({color:0x82583b,roughness:.82}),new THREE.MeshStandardMaterial({color:0xc18d5b,roughness:.75})];
  for(let i=0;i<9;i++){const plank=new THREE.Mesh(geometry,materials[i%materials.length]);const row=Math.floor(i/3),column=i%3;plank.position.set((column-1)*.9,(row-1)*.82,((row+column)%2)*.16);plank.rotation.z=(row+column)%2?Math.PI/4:-Math.PI/4;group.add(plank);}
  group.rotation.x=-.55;group.rotation.y=-.35;group.rotation.z=.12;
  let targetX=0,targetY=0,frame=0,running=false,visible=true;
  const pointer=(e:PointerEvent)=>{targetX=(e.clientX/window.innerWidth-.5)*.22;targetY=(e.clientY/window.innerHeight-.5)*.14;};
  const resize=()=>{const bounds=canvas.getBoundingClientRect();if(!bounds.width||!bounds.height)return;camera.aspect=bounds.width/bounds.height;camera.updateProjectionMatrix();renderer.setSize(bounds.width,bounds.height,false);};
  const draw=()=>{if(!running||!visible)return;group.rotation.y+=(-.35+targetX-group.rotation.y)*.035;group.rotation.x+=(-.55+targetY-group.rotation.x)*.035;renderer.render(scene,camera);frame=requestAnimationFrame(draw);};
  const onVisibility=()=>{visible=!document.hidden;if(visible&&running){cancelAnimationFrame(frame);frame=requestAnimationFrame(draw);}else cancelAnimationFrame(frame);};
  window.addEventListener('resize',resize,{passive:true});window.addEventListener('pointermove',pointer,{passive:true});document.addEventListener('visibilitychange',onVisibility);resize();renderer.render(scene,camera);
  return {pause(){running=false;cancelAnimationFrame(frame);},resume(){if(running)return;running=true;frame=requestAnimationFrame(draw);},dispose(){running=false;cancelAnimationFrame(frame);window.removeEventListener('resize',resize);window.removeEventListener('pointermove',pointer);document.removeEventListener('visibilitychange',onVisibility);geometry.dispose();materials.forEach(m=>m.dispose());renderer.dispose();}};
}
