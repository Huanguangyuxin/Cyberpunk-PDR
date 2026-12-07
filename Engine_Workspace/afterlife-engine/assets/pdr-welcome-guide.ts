/**
 * Full-screen semi-transparent 2-page Welcome -> Controls Guide controller for AFTERIMAGE Bar.
 *
 * - Page 0 (`#pdr-page-welcome`): Welcome greeting over the live translucent 3D bar entrance;
 *   flip right (`下一页 →`, `›`, `ArrowRight`, `Enter`, or `Space`) to view Page 1.
 * - Page 1 (`#pdr-page-controls`): Full-screen semi-transparent keybindings & interaction guide;
 *   flip left (`← 上一页`, `‹`, `ArrowLeft`) or start roaming (`开始漫游酒吧`, `Enter`, `Space`).
 * - Pressing `W/A/S/D` immediately dismisses the overlay and starts walking without blocking input.
 * - Reopening via top-right `操作指南 · ?` button or `?` (`Slash`) opens directly on Page 1 (Controls)
 *   while keeping `← 上一页` available to revisit the welcome page.
 */

const MOVEMENT_CODES = new Set(['KeyW', 'KeyA', 'KeyS', 'KeyD']);

export function shouldAutoOpenWelcomeGuide(search: string): boolean {
  const params = new URLSearchParams(search.replace(/^\?/, ''));
  const explicit = params.get('tutorial') ?? params.get('guide');
  if (explicit === '0' || explicit === 'off' || explicit === 'false') return false;
  if (explicit === '1' || explicit === 'on' || explicit === 'true') return true;
  if (
    params.has('view') ||
    params.has('renderDebug') ||
    params.get('liquidDebug') === '1' ||
    params.has('forgeaxCapture') ||
    params.has('forgeax-tool-recipe') ||
    params.has('forgeaxWorkspace')
  ) {
    return false;
  }
  return true;
}

export function isGuideToggleShortcut(event: {
  readonly code?: string;
  readonly key?: string;
  readonly ctrlKey?: boolean;
  readonly metaKey?: boolean;
  readonly altKey?: boolean;
}): boolean {
  if (event.ctrlKey || event.metaKey || event.altKey) return false;
  return event.code === 'Slash' || event.key === '?' || event.key === '？';
}

export function isGuideAutoDismissCode(code: string): boolean {
  return MOVEMENT_CODES.has(code);
}

export interface WelcomeGuideBindingOptions {
  readonly root: ShadowRoot;
  readonly canvas: HTMLCanvasElement;
  readonly search: string;
  readonly onOpenChange?: (open: boolean) => void;
}

export interface WelcomeGuideController {
  isOpen(): boolean;
  currentPage(): 0 | 1;
  setPage(page: 0 | 1): void;
  setOpen(open: boolean, initialPage?: 0 | 1): void;
  notifyLoadingScreen(loadingVisible: boolean): void;
  dispose(): void;
}

export function bindWelcomeGuide(options: WelcomeGuideBindingOptions): WelcomeGuideController {
  const { root, canvas, search, onOpenChange } = options;
  const doc = root.ownerDocument;
  const win = doc.defaultView!;

  const toggleBtn = root.querySelector<HTMLButtonElement>('#pdr-guide-toggle');
  const backdrop = root.querySelector<HTMLElement>('#pdr-welcome-backdrop');
  const pageWelcome = root.querySelector<HTMLElement>('#pdr-page-welcome');
  const pageControls = root.querySelector<HTMLElement>('#pdr-page-controls');
  const counterEl = root.querySelector<HTMLElement>('#pdr-page-counter');
  const arrowPrev = root.querySelector<HTMLButtonElement>('#pdr-arrow-prev');
  const arrowNext = root.querySelector<HTMLButtonElement>('#pdr-arrow-next');
  const btnPrev = root.querySelector<HTMLButtonElement>('#pdr-page-prev');
  const btnNext = root.querySelector<HTMLButtonElement>('#pdr-page-next');
  const startBtn = root.querySelector<HTMLButtonElement>('#pdr-welcome-start');
  const closeBtn = root.querySelector<HTMLButtonElement>('#pdr-welcome-close');
  const dot0 = root.querySelector<HTMLButtonElement>('#pdr-dot-0');
  const dot1 = root.querySelector<HTMLButtonElement>('#pdr-dot-1');
  const renderPanel = root.querySelector<HTMLElement>('#pdr-render-panel');
  const renderToggle = root.querySelector<HTMLButtonElement>('#pdr-render-toggle');

  if (
    !toggleBtn ||
    !backdrop ||
    !pageWelcome ||
    !pageControls ||
    !btnPrev ||
    !btnNext ||
    !startBtn ||
    !closeBtn
  ) {
    return {
      isOpen: () => false,
      currentPage: () => 0,
      setPage: () => {},
      setOpen: () => {},
      notifyLoadingScreen: () => {},
      dispose: () => {},
    };
  }

  const autoOpenAllowed = shouldAutoOpenWelcomeGuide(search);
  let hasAutoOpened = false;
  let activePage: 0 | 1 = 0;

  const focusCanvas = () => {
    try {
      canvas.tabIndex = 0;
      canvas.focus({ preventScroll: true });
    } catch {}
  };

  const setPage = (page: 0 | 1) => {
    activePage = page;
    backdrop.dataset.page = String(page);
    pageWelcome.hidden = page !== 0;
    pageControls.hidden = page !== 1;
    if (counterEl) counterEl.textContent = `${page + 1} / 2`;
    if (arrowPrev) arrowPrev.hidden = page === 0;
    if (arrowNext) arrowNext.hidden = page === 1;
    btnPrev.hidden = page === 0;
    btnNext.hidden = page === 1;
    startBtn.hidden = page === 0;
    dot0?.setAttribute('data-active', String(page === 0));
    dot1?.setAttribute('data-active', String(page === 1));
    focusCanvas();
  };

  const setOpen = (open: boolean, initialPage?: 0 | 1) => {
    if (initialPage !== undefined) {
      setPage(initialPage);
    }
    const currentlyOpen = !backdrop.hasAttribute('hidden');
    if (open === currentlyOpen) return;
    backdrop.hidden = !open;
    toggleBtn.setAttribute('aria-expanded', String(open));
    if (open) {
      if (doc.pointerLockElement) {
        try {
          doc.exitPointerLock();
        } catch {}
      }
      if (renderPanel && !renderPanel.hidden) {
        renderPanel.hidden = true;
        renderToggle?.setAttribute('aria-expanded', 'false');
      }
    }
    focusCanvas();
    onOpenChange?.(open);
  };

  // Manual reopen via top-right `操作指南 · ?` goes directly to Page 1 (Controls) with `← 上一页` available
  const onToggleClick = () => {
    if (backdrop.hasAttribute('hidden')) {
      setOpen(true, hasAutoOpened ? 1 : 0);
    } else {
      setOpen(false);
    }
  };
  const onNextClick = () => setPage(1);
  const onPrevClick = () => setPage(0);
  const onDot0Click = () => setPage(0);
  const onDot1Click = () => setPage(1);
  const onDismissClick = () => setOpen(false);
  const onRenderToggleClick = () => {
    if (!backdrop.hasAttribute('hidden')) {
      backdrop.hidden = true;
      toggleBtn.setAttribute('aria-expanded', 'false');
      onOpenChange?.(false);
    }
  };

  const onWindowKeyDown = (event: KeyboardEvent) => {
    const target = event.target as HTMLElement | null;
    if (target && ['INPUT', 'SELECT', 'TEXTAREA'].includes(target.tagName)) return;

    if (isGuideToggleShortcut(event)) {
      event.preventDefault();
      if (backdrop.hasAttribute('hidden')) {
        setOpen(true, hasAutoOpened ? 1 : 0);
      } else {
        setOpen(false);
      }
      return;
    }

    if (backdrop.hasAttribute('hidden')) return;

    if (event.code === 'Escape') {
      event.stopPropagation();
      setOpen(false);
      return;
    }

    if (event.code === 'ArrowRight') {
      event.preventDefault();
      event.stopPropagation();
      if (activePage === 0) setPage(1);
      return;
    }

    if (event.code === 'ArrowLeft') {
      event.preventDefault();
      event.stopPropagation();
      if (activePage === 1) setPage(0);
      return;
    }

    if (event.code === 'Enter' || event.code === 'NumpadEnter' || event.code === 'Space') {
      event.preventDefault();
      event.stopPropagation();
      if (activePage === 0) {
        setPage(1);
      } else {
        setOpen(false);
      }
      return;
    }

    if (isGuideAutoDismissCode(event.code)) {
      setOpen(false);
    }
  };

  setPage(0);

  toggleBtn.addEventListener('click', onToggleClick);
  btnNext.addEventListener('click', onNextClick);
  arrowNext?.addEventListener('click', onNextClick);
  btnPrev.addEventListener('click', onPrevClick);
  arrowPrev?.addEventListener('click', onPrevClick);
  dot0?.addEventListener('click', onDot0Click);
  dot1?.addEventListener('click', onDot1Click);
  startBtn.addEventListener('click', onDismissClick);
  closeBtn.addEventListener('click', onDismissClick);
  renderToggle?.addEventListener('click', onRenderToggleClick);
  win.addEventListener('keydown', onWindowKeyDown, { capture: true });

  return {
    isOpen: () => !backdrop.hasAttribute('hidden'),
    currentPage: () => activePage,
    setPage,
    setOpen,
    notifyLoadingScreen(loadingVisible: boolean) {
      if (!loadingVisible && !hasAutoOpened && autoOpenAllowed) {
        hasAutoOpened = true;
        setOpen(true, 0);
      }
    },
    dispose() {
      toggleBtn.removeEventListener('click', onToggleClick);
      btnNext.removeEventListener('click', onNextClick);
      arrowNext?.removeEventListener('click', onNextClick);
      btnPrev.removeEventListener('click', onPrevClick);
      arrowPrev?.removeEventListener('click', onPrevClick);
      dot0?.removeEventListener('click', onDot0Click);
      dot1?.removeEventListener('click', onDot1Click);
      startBtn.removeEventListener('click', onDismissClick);
      closeBtn.removeEventListener('click', onDismissClick);
      renderToggle?.removeEventListener('click', onRenderToggleClick);
      win.removeEventListener('keydown', onWindowKeyDown, { capture: true });
    },
  };
}
