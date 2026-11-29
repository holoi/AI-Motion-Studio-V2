// v2_catalog.js — sinh v2/data/catalog.json từ CHÍNH runtime đã dựng (dist/character.iife.js).
// Chạy: node tools/v2_catalog.js   (được tools/serve.py gọi sau mỗi lần rebuild)
// Không đoán số liệu: mọi count lấy từ VGCharacter.list().
const fs = require('fs');
const path = require('path');
const vm = require('vm');

const ROOT = path.resolve(__dirname, '..');
vm.runInThisContext(fs.readFileSync(path.join(ROOT, 'dist', 'character.iife.js'), 'utf8'));
const live = VGCharacter.list();
const names = (obj) => Array.isArray(obj) ? [...obj] : Object.keys(obj || {});
const actions = names(live.personActions);
const combos = names(live.combos);
const petActionsByGroup = live.petActions && typeof live.petActions === 'object' ? live.petActions : {};
const petActionGroups = Object.keys(petActionsByGroup);
const petActionIds = [...new Set(petActionGroups.flatMap((group) => petActionsByGroup[group] || []))];
const petActions = petActionGroups; // back-compatible field: these are GROUP keys, not action IDs
const people = names(live.people);
const pets = names(live.pets);
const petTemplates = pets.map((id) => VGCharacter.petTemplate(id));
const petExpressions = [...new Set(petTemplates.flatMap((item) => item.expressions))];
const anthroProfiles = live.anthropomorphicProfiles || {};
const anthroActions = names(live.anthropomorphicActions || []);
const petCapabilities = Object.fromEntries(petTemplates.map((item) => [item.id, {
  name: item.name, group: item.group, actions: item.actions, expressions: item.expressions,
  wear: item.wear, colors: item.colors, shapeRanges: item.shapeRanges,
  configSchema: { colors: Object.keys(item.colors), shape: Object.keys(item.shapeRanges) },
  extension: item.extension,
}]));
const capabilities = VGCharacter.characterCapabilities();
const speciesForAction = (id) => petActionGroups.filter((group) => (petActionsByGroup[group] || []).includes(id));
const actionCompatibility = {
  human: Object.fromEntries(actions.map((id) => [id, {
    action: id, characterTypes: ['human'], rigFamilies: ['humanoid'], species: [],
    propRequirements: [], partnerRequirements: [], runtimeVerified: true,
    visualQualification: 'PENDING_USER',
  }])),
  animal: Object.fromEntries(petActionIds.map((id) => [id, {
    action: id, characterTypes: ['animal'], rigFamilies: ['quadruped'], species: speciesForAction(id),
    propRequirements: [], partnerRequirements: [], runtimeVerified: true,
    visualQualification: 'PENDING_USER',
  }])),
  anthropomorphic: Object.fromEntries(anthroActions.map((id) => {
    const profiles = Object.values(anthroProfiles).filter((p) => p.actions.includes(id)).map((p) => p.id);
    return [id, {
      action: id, characterTypes: ['anthropomorphic'], rigFamilies: ['humanoid_compatible'], species: profiles,
      propRequirements: [], partnerRequirements: [], runtimeVerified: true,
      visualQualification: 'PENDING_USER',
    }];
  })),
  note: 'propRequirements/partnerRequirements are not remeasured in M5.4; empty means "not declared", not "proven absent". Visual qualification is never granted by the catalog.',
};

const upstream = JSON.parse(fs.readFileSync(path.join(ROOT, 'docs', 'qa', 'runtime-catalog.json'), 'utf8'));
const catalog = JSON.parse(fs.readFileSync(path.join(ROOT, 'tools', 'action-catalog.json'), 'utf8'));
const actionLabels = new Set(actions);
const comboLabels = new Set(combos);

function classify(label) {
  if (comboLabels.has(label) || label.startsWith('combo ')) return 'combo';
  if (actionLabels.has(label)) return 'action';
  if (label.includes(' → ') || label.includes(':')) return 'variant';
  return 'alias';
}

const demoRows = (catalog.people || []).map((row) => ({ label: row.label, kind: classify(row.label), steps: row.steps }));
const petRows = (catalog.pets || []).map((row) => ({ label: row.label, kind: petActionIds.includes(row.label) ? 'action' : classify(row.label) }));

const presetsDir = path.join(ROOT, 'v2', 'data', 'presets');
const presets = fs.readdirSync(presetsDir).filter((f) => f.endsWith('.json')).sort().map((f) => {
  const record = JSON.parse(fs.readFileSync(path.join(presetsDir, f), 'utf8'));
  return { id: record.id, name: record.name, group: record.group, description: record.source };
});

const out = {
  generatedBy: 'tools/v2_catalog.js — VGCharacter.list() từ dist/character.iife.js',
  runtimeVersion: VGCharacter.VERSION,
  upstream: 'f7f3512ea5a5b0d2e69469c90ca387e684803a1d',
  counts: {
    people: people.length, pets: pets.length,
    personActions: actions.length, petActions: petActionIds.length, petActionGroups: petActionGroups.length,
    combos: combos.length, expressions: names(live.expressions).length,
    props: names(live.props).length, v2Presets: presets.length,
    anthropomorphicProfiles: Object.keys(anthroProfiles).length, anthropomorphicActions: anthroActions.length,
  },
  people: people.map((id) => ({ id, name: upstream.people?.[id] || id, v2: presets.some((p) => p.id === id) })),
  pets: pets.map((id) => ({ id, name: upstream.pets?.[id] || id })),
  personActions: actions,
  petActions,
  petActionGroups,
  petActionIds,
  petActionsByGroup,
  petExpressions,
  petCapabilities,
  anthropomorphicProfiles: anthroProfiles,
  anthropomorphicActions: anthroActions,
  characterCapabilities: capabilities,
  actionCompatibility,
  combos,
  expressions: names(live.expressions),
  props: names(live.props),
  v2Presets: presets,
  demoRows,
  petDemoRows: petRows,
  explanation: {
    galleryImage: 'evidence/character-gallery.png (Milestone 0/1) chỉ chụp 7 con thú do khung nhìn/crop của tools/gallery.html; runtime list() trả về 12 loài.',
    kinds: 'action = một động tác đơn trong personActions; combo = chuỗi có tên trong combos; alias = cùng động tác với nhãn ngữ cảnh; variant = nhiều bước/đạo cụ/kiểu ngồi → xem steps.',
  },
};

const target = path.join(ROOT, 'v2', 'data', 'catalog.json');
fs.writeFileSync(target, JSON.stringify(out, null, 2) + '\n');
console.log(`[catalog] ${people.length} people · ${pets.length} pets · ${actions.length} actions · ${combos.length} combos → v2/data/catalog.json`);
