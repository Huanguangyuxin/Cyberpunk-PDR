/** Installed optical axes for the 35 fittings in gallery_ceiling_optics.py. Engine metres, Y up. */
export type OpticalPoint = [number,number,number];
const angle=16*Math.PI/180;
function fitting(x:number, depth:number, alongX:boolean, vestibule=false) {
  const y=vestibule?2.867:2.906;
  const apertures=[-1,0,1].map(wing=>{
    const origin:OpticalPoint=[x+(alongX?wing*.4:0),y,-depth+(alongX?0:wing*.4)];
    const side=wing*Math.sin(angle);
    const direction:OpticalPoint=[alongX?0:side,wing?-Math.cos(angle):-1,alongX?-side:0];
    return {origin,direction,wing};
  });
  return {x,depth,alongX,vestibule,apertures};
}
export const ringFittings=[
  ...[-1,1].flatMap(side=>Array.from({length:10},(_,i)=>fitting(side*15.93,1.70+i*4.25,false))),
  ...[-14.4,-10.35,-5.45,-.80,3.95,8.65,13.5].map(x=>fitting(x,45.99,true)),
  ...[-14.1,-9.55,-5.15,0,5.15,9.55,14.1].map(x=>fitting(x,-1.98,true)),
  fitting(0,-5.52,false,true),
];
