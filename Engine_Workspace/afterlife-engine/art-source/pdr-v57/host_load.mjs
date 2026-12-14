// Optional macOS collection guard. No process is signalled or suspended.
// Keep all measurements. Only an independent CPU reading delays the START of a view.
import {execFileSync} from 'node:child_process';
import {appendFileSync} from 'node:fs';
import {resolve} from 'node:path';
import {setTimeout as sleep} from 'node:timers/promises';

export function loadMonitor(folder) {
  if(process.env.PDR_LOAD_GUARD!=='1')return {async ready(){},close(){}};
  const log=resolve(folder,'node-cpu.jsonl');
  let label='armed',quiet=0,budget=360000;
  function record(){
    const lines=execFileSync('/bin/ps',['-A','-o','pcpu=,comm='],{encoding:'utf8'}).split('\n');
    const vals=lines.filter(s=>/\bnode$/.test(s)).map(s=>parseFloat(s));
    if(!vals.length)throw Error('Could not verify external load');
    const peak=Math.max(...vals);
    appendFileSync(log,JSON.stringify({time:new Date(),label,peak})+'\n');
    quiet=peak<40?quiet+1:0;
  }
  record();
  const timer=setInterval(record,2000);
  return {
    async ready(name){
      label='wait '+name;
      record();
      while(quiet<4 && budget>0){await sleep(1000);budget-=1000}
      if(quiet<4)throw Error('No quiet measurement window in six minutes');
      label=name;
      record();
    },
    close(){clearInterval(timer)}
  };
}
