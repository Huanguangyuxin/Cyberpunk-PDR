import { describe, expect, it } from 'vitest';
import {
  classifyGpuHardwareTier,
  formatAdapterLabel,
  isWindowsPlatform,
  resolveWindowsStartupProfile,
} from '../pdr-windows-platform';

describe('Windows WebGPU hardware tier detection and startup profile', () => {
  it('identifies Windows userAgent and platform strings accurately', () => {
    expect(
      isWindowsPlatform(
        'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/134.0.0.0',
        'Win32',
      ),
    ).toBe(true);
    expect(
      isWindowsPlatform(
        'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36',
        'MacIntel',
      ),
    ).toBe(false);
  });

  it('distinguishes discrete NVIDIA/AMD/Intel-Arc GPUs from Intel/AMD/Qualcomm iGPUs and software adapters', () => {
    expect(
      classifyGpuHardwareTier({
        vendor: 'nvidia',
        architecture: 'ada-lovelace',
        description: 'NVIDIA GeForce RTX 4070 Laptop GPU',
      }),
    ).toBe('discrete');

    expect(
      classifyGpuHardwareTier({
        vendor: 'amd',
        architecture: 'rdna-3',
        description: 'AMD Radeon RX 7800 XT',
      }),
    ).toBe('discrete');

    expect(
      classifyGpuHardwareTier({
        vendor: 'intel',
        architecture: 'alchemist',
        description: 'Intel(R) Arc(TM) A770 Graphics',
      }),
    ).toBe('discrete');

    expect(
      classifyGpuHardwareTier({
        vendor: 'intel',
        architecture: 'xe-lpg',
        description: 'Intel(R) Iris(R) Xe Graphics',
      }),
    ).toBe('integrated');

    expect(
      classifyGpuHardwareTier({
        vendor: 'amd',
        description: 'AMD Radeon(TM) 780M',
      }),
    ).toBe('integrated');

    expect(
      classifyGpuHardwareTier({
        vendor: 'qualcomm',
        description: 'Qualcomm(R) Adreno(TM) X1-85 GPU',
      }),
    ).toBe('integrated');

    expect(
      classifyGpuHardwareTier({
        vendor: 'microsoft',
        description: 'Microsoft Basic Render Driver',
        isFallbackAdapter: true,
      }),
    ).toBe('software');
  });

  it('auto-selects balanced 720p sampling, mipSkip=1, and dual-GPU hint on Windows iGPUs while keeping discrete GPUs at full 1080p high preset', () => {
    const winIgpu = resolveWindowsStartupProfile({
      userAgent: 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/134.0.0.0',
      platform: 'Win32',
      adapterInfo: {
        vendor: 'intel',
        description: 'Intel(R) UHD Graphics 770',
      },
    });
    expect(winIgpu.isWindows).toBe(true);
    expect(winIgpu.gpuTier).toBe('integrated');
    expect(winIgpu.samplingMode).toBe('balanced');
    expect(winIgpu.textureMipSkip).toBe(1);
    expect(winIgpu.autoPerformancePreset).toBe(true);
    expect(winIgpu.windowsDualGpuHint).toContain('Windows 设置');

    const winDgpu = resolveWindowsStartupProfile({
      userAgent: 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/134.0.0.0',
      platform: 'Win32',
      adapterInfo: {
        vendor: 'nvidia',
        description: 'NVIDIA GeForce RTX 4060',
      },
    });
    expect(winDgpu.isWindows).toBe(true);
    expect(winDgpu.gpuTier).toBe('discrete');
    expect(winDgpu.samplingMode).toBe('high');
    expect(winDgpu.textureMipSkip).toBe(0);
    expect(winDgpu.autoPerformancePreset).toBe(false);
    expect(winDgpu.windowsDualGpuHint).toBeUndefined();
    expect(winDgpu.adapterLabel).toBe('NVIDIA GeForce RTX 4060');
    expect(formatAdapterLabel({ vendor: 'nvidia', description: 'NVIDIA GeForce RTX 4060' })).toBe(
      'NVIDIA GeForce RTX 4060',
    );
  });

  it('respects explicit URL query overrides (?sampling=high&mipSkip=0)', () => {
    const overridden = resolveWindowsStartupProfile({
      userAgent: 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/134.0.0.0',
      platform: 'Win32',
      search: '?sampling=high&mipSkip=0',
      adapterInfo: {
        vendor: 'intel',
        description: 'Intel(R) Iris(R) Xe Graphics',
      },
    });
    expect(overridden.samplingMode).toBe('high');
    expect(overridden.textureMipSkip).toBe(0);
    expect(overridden.autoPerformancePreset).toBe(false);
  });
});
