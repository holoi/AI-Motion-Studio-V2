// rig-anthro.js — M5.8 MINIMAL geometry extension for anthropomorphic animals.
//
// This module does NOT own a skeleton, action engine or lip-sync. It registers a
// data-driven RigSVG definition: the native humanoid frame draws a bipedal body,
// arms, hands, mouth channels and expressions; only the head/face drawing slots
// are replaced with a species silhouette. No quadruped rig is rotated or scaled.

export const ANTHROPOMORPHIC_RUNTIME = 'm5-8-anthro/1';

/** One verified profile. Additional species need their own reviewed geometry entry. */
export const ANTHRO_PROFILES = {
  capybara: {
    id: 'capybara',
    name: 'Capybara (QA biped)',
    rigFamily: 'humanoid_compatible',
    geometryClass: 'B_geometry_extension',
    version: 1,
    actions: ['idle', 'march', 'wave', 'speak', 'sitDown', 'standUp'],
    expressions: ['neutral', 'happy', 'sad', 'angry', 'surprised'],
    speech: true,
    props: ['cup', 'clipboard', 'phone'],
    wear: ['mask', 'gloves', 'cap'],
    limits: ['no long tail', 'no phoneme-level lip-sync', 'no quadruped actions', 'not visually approved'],
  },
};

/** Public read-only template for the Builder and Director context. */
export function anthroTemplate(profile) {
  const p = ANTHRO_PROFILES[profile];
  if (!p) throw new Error(`[anthro] unsupported geometryProfile "${profile}" (available: ${Object.keys(ANTHRO_PROFILES).join(', ')})`);
  return { ...p, actions: [...p.actions], expressions: [...p.expressions], wear: [...p.wear], props: [...p.props],
           configGroups: ['proportions', 'arms', 'legs', 'faceShape', 'features', 'colors'] };
}

/**
 * Build a RigSVG definition from the existing humanoid base + one geometry
 * profile. `outfit` is the already-public kit.outfits.<name> object supplied by
 * index.js; no drawing function is generated from user JSON.
 */
export function anthroDefinition(profile, outfit, definitionToInternal) {
  const p = anthroTemplate(profile);
  const fur = '#876442', furDark = '#63472e', furLight = '#a98258';
  const publicDefinition = {
    ...(outfit || {}),
    name: p.name,
    backHair: 'none',
    mauSoSau: 'skin',
    colors: { skin: fur, skinShadow: furDark, hair: furDark, hairHighlight: furLight,
              top: '#4a6b78', topShadow: '#39515c', trousers: '#4b4438', shoes: '#3d352b',
              accent: '#b98452', lips: '#70483c', iris: '#241a12', brows: furDark,
              fur: fur, furLight: furLight, furDark: furDark, nose: '#39291f', earInner: '#c08e79' },
    proportions: undefined,
    // Bipedal chibi proportions: broad head and barrel torso, short but real legs.
    coDau: 1.24, coThan: 0.94, coChan: 0.92, dauLech: 10, torsoWidth: 1.12,
    daiCanhTay: 1.02, daiCangTay: 0.82, dayTay: 0.88, coBanTay: 1.05,
    daiDui: 1.18, daiOng: 1.08, dayChan: 1.12, cachChan: 15, coBanChan: 1.08,
    tayDai: false, skirt: null,
    khuon: { rong: 50, cao: 40, cam: 40, yRong: -8, tranVuong: 0.42, hamVuong: 0.34, rongTran: 0.98, rongCam: 0.9 },
    matX: 22, matY: -2, mayY: -24, maY: 20, maX: 33, miengY: 35, moiRong: 2,
    taiX: 43, maRong: 9, miengRong: 1.65, netLech: 20,
    muiY: 12, muiCo: 1,
    may: { dai: 8, day: 3, cong: 1.4, thon: 0.2, xech: 0 },
    nghi: { cuoi: 0.2, mieng: 0.12, batL: 8, batR: 8, cangL: -18, cangR: -18 },
    // Capybara silhouette: square blunt snout, small round ears, no human hair.
    dau: () => 'M -48 -40 Q -48 -54 -32 -57 Q 0 -63 32 -57 Q 48 -54 48 -40 '
             + 'L 47 6 Q 46 26 30 36 Q 0 46 -30 36 Q -46 26 -47 6 Z',
    toc: (p, m) => `<g id="${p}-tocTruoc" fill="${m.toc}">
      <path d="M -30 -52 Q -16 -62 0 -55 Q 16 -62 30 -52 Q 12 -57 0 -51 Q -12 -57 -30 -52 Z"/>
      <path d="M -42 -45 Q -46 -58 -34 -61" fill="none" stroke="${m.tocSang}" stroke-width="2" opacity=".5"/>
    </g>`,
    mat: (p, ben, m) => `<g id="${p}-mat${ben}">
      <ellipse rx="8" ry="7" fill="#f7ead8"/>
      <g id="${p}-nguoi${ben}"><ellipse rx="6.4" ry="6" fill="${m.mat}"/>
        <circle cx="1.6" cy="-1.8" r="1.8" fill="#fff"/><circle cx="-2" cy="2" r=".7" fill="#fff" opacity=".7"/></g>
    </g>`,
    mui: (m) => `<ellipse cx="0" cy="2" rx="9" ry="5.5" fill="${m.nose || '#39291f'}"/>
      <path d="M -2.5 6 Q 0 9 2.5 6" stroke="#1f1712" stroke-width="1.1" fill="none" stroke-linecap="round"/>`,
    net: (p, m) => `<g>
      <ellipse cx="0" cy="24" rx="25" ry="16" fill="${m.furLight || m.da}" opacity=".9"/>
      <path d="M -21 18 Q -10 12 0 14 Q 10 12 21 18" fill="none" stroke="${m.furDark || m.daToi}" stroke-width="1.3" opacity=".6"/>
      <ellipse cx="-43" cy="-39" rx="6.5" ry="7.5" fill="${m.earInner || '#c08e79'}"/>
      <ellipse cx="43" cy="-39" rx="6.5" ry="7.5" fill="${m.earInner || '#c08e79'}"/>
    </g>`,
    anthropomorphicProfile: profile,
    runtimeRequirements: { runtime: '0.81.0', rig: 'humanoid', geometryClass: p.geometryClass, contract: ANTHROPOMORPHIC_RUNTIME },
  };
  return definitionToInternal(publicDefinition);
}
