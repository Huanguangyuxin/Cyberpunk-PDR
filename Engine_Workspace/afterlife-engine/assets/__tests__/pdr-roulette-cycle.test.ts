import {describe, expect, it} from 'vitest';
import {CHIP_COUNT, CHIP_PITCH, CHIP_THICKNESS, CREDIT_POST, DISSOLVE, LAST_LANDING, RETURN_START, TABLE_SLOT_SECONDS as slot, sampleSettlement} from '../pdr-roulette-cycle';

describe('foyer roulette settlement display', () => {
  it('posts only after the fifth chip lands, including when frames are skipped', () => {
    for (const table of [0,1] as const) {
      const offset = table*slot;
      const previous = sampleSettlement(offset, table).displayedCredit;
      expect(sampleSettlement(offset+LAST_LANDING-.01,table).landed).toBe(4);
      expect(sampleSettlement(offset+LAST_LANDING+.01,table).landed).toBe(5);
      expect(sampleSettlement(offset+CREDIT_POST-.01,table).displayedCredit).toBe(previous);
      const current = previous+CHIP_COUNT*(table===0?25:50);
      expect(sampleSettlement(offset+CREDIT_POST+.02,table).displayedCredit).toBe(current);
      expect(sampleSettlement(offset+2*slot+.05,table).displayedCredit).toBe(current);
    }
  });
  it('settles five full-thickness pieces on the betting field, then returns them in top-first order', () => {
    const stack = sampleSettlement(CREDIT_POST,0).chips;
    for (let i=0; i<stack.length; i++) {
      expect(CHIP_PITCH).toBeGreaterThan(CHIP_THICKNESS);
      expect(stack[i].y).toBeCloseTo(.006+i*CHIP_PITCH);
      expect(stack[i].travel).toBe(1);
      expect(stack[i].tilt).toBeCloseTo(0);
    }
    const clearing = sampleSettlement(RETURN_START+DISSOLVE+.02,0);
    expect(clearing.chips[4].shown).toBe(false);
    expect(clearing.chips[0].progress).toBe(1);
  });
  it('keeps distinct formation and dissolution frames at five frames per second',()=>{
    const poses=Array.from({length:90},(_,n)=>sampleSettlement(n/5,0).chips[0]);
    const forming=poses.filter(c=>c.stage==='forming');
    expect(forming.length).toBeGreaterThanOrEqual(2);
    expect(forming[0].scale).toBeLessThan(forming[1].scale);
    expect(Math.abs(forming[0].tilt)).toBeGreaterThan(.7);
    const retiring=poses.filter(c=>c.stage==='dissolving');
    expect(retiring.length).toBeGreaterThanOrEqual(3);
    for(const c of retiring)expect(c.travel).toBe(1);
    expect(retiring.at(-1)!.scale).toBeLessThan(retiring[0].scale);
    expect(retiring.at(-1)!.y).toBeGreaterThan(retiring[0].y);
  });
  it('alternates tables and never flies two chips simultaneously', () => {
    for (let t=0;t<4*slot;t+=.071) {
      const tables=([0,1] as const).map(i=>sampleSettlement(t,i));
      expect(tables.filter(s=>s.visible>0).length).toBeLessThanOrEqual(1);
      expect(tables.flatMap(s=>s.chips.filter(c=>c.shown&&c.progress<1)).length).toBeLessThanOrEqual(1);
    }
  });
});
