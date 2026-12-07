import { readFileSync } from 'node:fs';
import { resolve } from 'node:path';
import { describe, expect, it } from 'vitest';
import {
  isGuideAutoDismissCode,
  isGuideToggleShortcut,
  shouldAutoOpenWelcomeGuide,
} from '../pdr-welcome-guide';

describe('2-page full-screen welcome -> controls guide policy', () => {
  it('auto-opens on standard player entry and sampling/mipSkip URLs, while staying hidden in bookmark and capture modes', () => {
    expect(shouldAutoOpenWelcomeGuide('')).toBe(true);
    expect(shouldAutoOpenWelcomeGuide('?sampling=balanced&mipSkip=1')).toBe(true);
    expect(shouldAutoOpenWelcomeGuide('?view=stage')).toBe(false);
    expect(shouldAutoOpenWelcomeGuide('?renderDebug=ssr-off')).toBe(false);
    expect(shouldAutoOpenWelcomeGuide('?liquidDebug=1')).toBe(false);
    expect(shouldAutoOpenWelcomeGuide('?forgeaxCapture=1')).toBe(false);
    expect(shouldAutoOpenWelcomeGuide('?tutorial=off')).toBe(false);
    expect(shouldAutoOpenWelcomeGuide('?view=stage&tutorial=1')).toBe(true);
  });

  it('recognizes ? / Slash shortcut without interfering with Ctrl/Cmd/Alt browser shortcuts', () => {
    expect(isGuideToggleShortcut({ code: 'Slash', key: '/' })).toBe(true);
    expect(isGuideToggleShortcut({ code: 'Slash', key: '?' })).toBe(true);
    expect(isGuideToggleShortcut({ key: '？' })).toBe(true);
    expect(isGuideToggleShortcut({ code: 'Slash', key: '/', ctrlKey: true })).toBe(false);
    expect(isGuideToggleShortcut({ code: 'Slash', key: '/', metaKey: true })).toBe(false);
    expect(isGuideToggleShortcut({ code: 'KeyF', key: 'f' })).toBe(false);
  });

  it('auto-dismisses immediately on WASD movement keys', () => {
    for (const code of ['KeyW', 'KeyA', 'KeyS', 'KeyD']) {
      expect(isGuideAutoDismissCode(code)).toBe(true);
    }
    expect(isGuideAutoDismissCode('ShiftLeft')).toBe(false);
  });

  it('separates Page 1 (酒吧欢迎页) and Page 2 (操作按键页) with right/left pagination controls and zero 夜总会 copy', () => {
    const html = readFileSync(resolve(__dirname, '../pdr-navigation.ui.html'), 'utf8');
    expect(html).toContain('欢迎来到「残影 AFTERIMAGE」酒吧');
    expect(html).toContain('AFTERIMAGE · CYBERPUNK BAR');
    expect(html).not.toContain('夜总会');
    expect(html).not.toContain('NIGHTCLUB');
    expect(html).not.toContain('俱乐部');
    expect(html).not.toContain('<kbd>G</kbd>');
    expect(html).not.toContain('自由飞行');
    expect(html).toContain('id="pdr-page-welcome"');
    expect(html).toContain('id="pdr-page-controls"');
    expect(html).toContain('id="pdr-page-next"');
    expect(html).toContain('id="pdr-page-prev"');
    expect(html).toContain('id="pdr-arrow-next"');
    expect(html).toContain('下一页：查看操作按键');
    expect(html).toContain('开始漫游酒吧');
  });
});
