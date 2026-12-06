/**
 * Windows & WebGPU hardware tier detection and zero-config quality adaptation.
 *
 * Chromium on Windows currently ignores `requestAdapter({ powerPreference: 'high-performance' })`
 * and defers GPU selection to Windows DXGI Graphics Settings, causing dual-GPU laptops
 * (Intel/AMD iGPU + NVIDIA/AMD dGPU) to frequently run WebGPU on the integrated GPU.
 */

export type GpuHardwareTier = 'discrete' | 'integrated' | 'software';

export interface AdapterInfoShape {
  readonly vendor?: string;
  readonly architecture?: string;
  readonly device?: string;
  readonly description?: string;
  readonly isFallbackAdapter?: boolean | null;
  readonly nativeBackend?: string;
}

export interface WindowsStartupProfileInput {
  readonly userAgent?: string;
  readonly platform?: string;
  readonly search?: string;
  readonly adapterInfo?: AdapterInfoShape | null;
  readonly maxBufferSize?: number;
}

export interface WindowsStartupProfile {
  readonly isWindows: boolean;
  readonly gpuTier: GpuHardwareTier;
  readonly samplingMode: 'high' | 'balanced';
  readonly textureMipSkip: 0 | 1 | 2;
  readonly autoPerformancePreset: boolean;
  readonly adapterLabel: string;
  readonly windowsDualGpuHint?: string;
}

export function isWindowsPlatform(userAgent = '', platform = ''): boolean {
  return /\bWindows\b/i.test(userAgent) || /^Win/i.test(platform);
}

export function formatAdapterLabel(info?: AdapterInfoShape | null): string {
  if (!info) return 'WebGPU 默认显卡';
  const desc = (info.description ?? '').trim();
  const device = (info.device ?? '').trim();
  const vendor = (info.vendor ?? '').trim();
  const arch = (info.architecture ?? '').trim();
  if (desc && !/^0x[0-9a-f]+$/i.test(desc)) return desc;
  if (device && !/^0x[0-9a-f]+$/i.test(device)) {
    return vendor && !device.toLowerCase().includes(vendor.toLowerCase()) ? `${vendor.toUpperCase()} ${device}` : device;
  }
  if (vendor && arch) return `${vendor.toUpperCase()} (${arch})`;
  if (vendor) return vendor.toUpperCase();
  return 'WebGPU 默认显卡';
}

export function classifyGpuHardwareTier(info?: AdapterInfoShape | null): GpuHardwareTier {
  if (!info) return 'discrete';
  if (info.isFallbackAdapter === true) return 'software';
  const combined = `${info.vendor ?? ''} ${info.architecture ?? ''} ${info.device ?? ''} ${info.description ?? ''}`
    .toLowerCase()
    .trim();
  if (!combined) return 'discrete';

  if (
    /\bswiftshader\b|\bmicrosoft basic render\b|\bwarp\b|\bllvmpipe\b|\blavapipe\b|\bsoftware\b/.test(combined)
  ) {
    return 'software';
  }

  const vendor = (info.vendor ?? '').toLowerCase().trim();
  const isDiscreteIntelArc =
    /\balchemist\b|\bbattlemage\b|\bdg2\b|\barc(?:\(tm\))?\s+[ab]\d{3}\b/.test(combined);

  if (vendor === 'intel' || /\bintel\b/.test(combined)) {
    return isDiscreteIntelArc ? 'discrete' : 'integrated';
  }

  if (vendor === 'qualcomm' || /\badreno\b/.test(combined)) {
    return 'integrated';
  }

  if (vendor === 'amd' || /\bamd\b|\bradeon\b/.test(combined)) {
    if (
      /\bradeon(?:\(tm\))?\s+(?:graphics|(?:610|660|680|740|760|780|840|860|880|890)m)\b|\bvega\s*(?:[3-9]|1[01])\b/.test(
        combined,
      )
    ) {
      return 'integrated';
    }
    return 'discrete';
  }

  return 'discrete';
}

function parseMipSkipParam(params: URLSearchParams): 0 | 1 | 2 | undefined {
  const raw = params.get('forgeax-texture-mip-skip') ?? params.get('mipSkip');
  if (raw === '0') return 0;
  if (raw === '1') return 1;
  if (raw === '2') return 2;
  return undefined;
}

export function resolveWindowsStartupProfile(input: WindowsStartupProfileInput): WindowsStartupProfile {
  const isWindows = isWindowsPlatform(input.userAgent ?? '', input.platform ?? '');
  const gpuTier = classifyGpuHardwareTier(input.adapterInfo);
  const adapterLabel = formatAdapterLabel(input.adapterInfo);
  const params = new URLSearchParams((input.search ?? '').replace(/^\?/, ''));

  const explicitSampling = params.get('sampling');
  const explicitPreset = params.get('preset');
  const constrainedGpu = gpuTier === 'integrated' || gpuTier === 'software';
  const autoConstrainedOnWindows = isWindows && constrainedGpu;

  const samplingMode: 'high' | 'balanced' =
    explicitSampling === 'high' || explicitSampling === 'balanced'
      ? explicitSampling
      : explicitPreset === 'high'
        ? 'high'
        : explicitPreset === 'balanced' || autoConstrainedOnWindows
          ? 'balanced'
          : 'high';

  const explicitMipSkip = parseMipSkipParam(params);
  const lowMaxBuffer =
    typeof input.maxBufferSize === 'number' &&
    Number.isFinite(input.maxBufferSize) &&
    input.maxBufferSize > 0 &&
    input.maxBufferSize <= 536_870_912;

  const textureMipSkip: 0 | 1 | 2 =
    explicitMipSkip !== undefined
      ? explicitMipSkip
      : gpuTier === 'software'
        ? 2
        : autoConstrainedOnWindows || lowMaxBuffer
          ? 1
          : 0;

  const autoPerformancePreset =
    explicitPreset === 'balanced' ||
    (explicitPreset !== 'high' && explicitSampling !== 'high' && autoConstrainedOnWindows);

  const windowsDualGpuHint =
    isWindows && constrainedGpu
      ? `检测到浏览器当前运行在${gpuTier === 'software' ? '软件渲染器' : '集成显卡'}（${adapterLabel}），已自动启用流畅优化档；若电脑配有 NVIDIA / AMD 独显，可在「Windows 设置 → 系统 → 屏幕 → 图形」中将 Chrome / Edge 设为“高性能”以获得完整高画质。`
      : undefined;

  return {
    isWindows,
    gpuTier,
    samplingMode,
    textureMipSkip,
    autoPerformancePreset,
    adapterLabel,
    ...(windowsDualGpuHint ? { windowsDualGpuHint } : {}),
  };
}
