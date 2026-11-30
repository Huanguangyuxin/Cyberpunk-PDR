// Two noninteractive projection sequences; dimensions are metres, clock is in seconds.
export const CHIP_COUNT = 5;
export const CHIP_THICKNESS = .00869;
export const CHIP_PITCH = .011;
export const TABLE_SLOT_SECONDS = 16;
const FLIGHT = 1.55;
const CADENCE = 1.65;
const START = .64;
export const LAST_LANDING = START + (CHIP_COUNT - 1) * CADENCE + FLIGHT;
export const CREDIT_POST = LAST_LANDING + .55;
export const RETURN_START = 11.35;
export const DISSOLVE = .78;
const INITIAL = [1250, 3600] as const;
export const DENOMINATION = [25, 50] as const;

function smooth(x:number) {
  const p=Math.max(0,Math.min(1,x));
  return p*p*(3-2*p);
}

function chipPose(t:number,i:number,round:number,table:number) {
  const age=t-(START+i*CADENCE);
  const clearing=t-(RETURN_START+(CHIP_COUNT-1-i)*DISSOLVE);
  const floor=.006+i*CHIP_PITCH;
  // Stable variations per issue, including when simulation frames are skipped.
  const spin=(i*2.39996+round*1.179+table*2.17);
  const handed=Math.cos(spin)>=0?1:-1;
  const turn=handed*(1.30+.38*Math.cos(spin*.65));
  if(age<=0 || clearing>=DISSOLVE) {
    return {stage:'hidden',shown:false,progress:0,travel:0,side:0,y:.148,scale:0,yaw:0,tilt:0};
  }
  if(clearing>=0) {
    const p=smooth(clearing/DISSOLVE);
    // Disassemble over the bet, peeling the upper edge clear of the next chip.
    return {stage:'dissolving',shown:true,progress:1-p,travel:1,side:handed*.012*p,
      y:floor+.065*p,scale:1-p,yaw:spin+handed*1.4*p,tilt:handed*.93*p};
  }
  if(age>=FLIGHT) {
    return {stage:'stacked',shown:true,progress:1,travel:1,side:0,y:floor,scale:1,yaw:spin,tilt:0};
  }
  // Hold the forming silhouette at the optical source before starting translation.
  const p=age/FLIGHT;
  const travel=smooth((p-.19)/.81);
  const arc=Math.sin(Math.PI*travel);
  const scale=.07+.93*smooth(p/.31);
  const turnRemaining=1-smooth((p-.15)/.85);
  return {stage:p<.30?'forming':p<.70?'travelling':'settling',shown:true,progress:p,travel,
    side:.047*handed*arc,y:.148*(1-travel)+floor*travel+(.083+.012*Math.sin(spin))*arc,
    scale,yaw:spin-turn*1.8*turnRemaining,tilt:turn*turnRemaining};
}

export function sampleSettlement(elapsed:number, table:0|1) {
  const time=Math.max(0,elapsed)-table*TABLE_SLOT_SECONDS;
  const period=2*TABLE_SLOT_SECONDS;
  const round=Math.floor(time/period);
  const t=time-period*round;
  const completed=Math.max(0,round+Number(t>=CREDIT_POST));
  const displayedCredit=(INITIAL[table]+completed*CHIP_COUNT*DENOMINATION[table])%10000;
  const chips=Array.from({length:CHIP_COUNT},(_,i)=>chipPose(t,i,round,table));
  const landed=chips.filter(c=>c.stage==='stacked').length;
  const visible=chips.filter(c=>c.shown).length;
  const phase=t<START || t>=RETURN_START+CHIP_COUNT*DISSOLVE?'idle'
    :t<LAST_LANDING?'issuing':t<CREDIT_POST?'settled':t<RETURN_START?'posted':'clearing';
  return {phase,localSeconds:t,displayedCredit,completed,landed,visible,chips};
}
