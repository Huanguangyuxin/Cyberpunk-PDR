export const NAV_CHANNEL='cyberpunk/navigation-hud/v1';
export const ENTRY={eye:[0,1.64,-1.1] as const,yaw:0,pitch:0};
/** D189 phase 2: live AFTERIMAGE inner-door state, published with every HUD tick. */
export interface EntranceDoorReadout {
  mounted:boolean;target:boolean;open:boolean;settled:boolean;angle?:number;label?:string;automatic?:boolean;nearby:boolean;closingObstructed?:boolean;
}
export interface NavigationStatus {
  liquidDiagnostics?:unknown;renderDiagnostics?:unknown;entranceDoor?:EntranceDoorReadout|null;
  kind:'status';channel:typeof NAV_CHANNEL;collisionReady:boolean;admitted:number;total:number;
  firstPerson:boolean;freeMove:boolean;focusAcknowledged:boolean;keyboardAllowed:boolean;
  mouseLook:boolean;mouseLocked:boolean;grounded:boolean;position:number[];
}
export function keyboardStatus(focused:boolean,status:NavigationStatus|null,fresh:boolean):string {
  if(!focused)return '键盘：未接收 · 点击场景画面';
  if(!status||!fresh)return '键盘：等待场景响应';
  if(!status.collisionReady)return '键盘：暂不可移动 · 碰撞加载中';
  if(!status.firstPerson||!status.freeMove)return '键盘：已聚焦 · 固定机位，按 R 回门口';
  if(!status.focusAcknowledged||!status.keyboardAllowed)return '键盘：等待输入同步';
  return '键盘：已就绪 · WASD 可移动';
}
/** Door state stays legible even before the player reaches the entrance. */
export function doorStatus(door:EntranceDoorReadout|null|undefined):string {
  if(!door?.mounted)return '大门：加载中';
  const state=door.settled?(door.open?'已开启 · 通道敞开':'已关闭')
    :(door.target?'开启中…':'关闭中…');
  if(!door.nearby)return `大门：${state}`;
  if(door.automatic)return `${door.label}：${state} · 靠近自动开启，离开自动关闭`;
  const hint=door.target&&door.closingObstructed?'离开门扇范围再关门':`按 F ${door.target?'关门':'开门'}`;
  return `${door.label??'大门'}：${state} · ${hint}`;
}
