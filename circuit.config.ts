import type { CircuitConfig } from "@takazudo/zudo-circuit-doc/config";

export default {
  configVersion: 1,
  project: {
    name: "zudo-bus",
    title: "zudo-bus",
  },
  docs: {
    root: "doc",
    generatedContent: "doc/src/content/docs/components",
    preflight: "circuit/generated/preflight.json",
    publicRoot: "doc/public",
    dist: "doc/dist",
    agentResources: false, generatedNotice: true,
    integrationGloss: "circuit/publication/integration-gloss.json",
  },
  evidence: {
    contractVersion: 1,
    bundlesRoot: ".circuit-cache/bundles",
    ownerPrefix: "component-",
    auditSkill: "component-spec-audit",
    integrationSkill: "circuit-spec-integration",
    inventory: ".circuit-cache/bundles/component-spec-audit/references/inventory.json",
    integrationRules: ".circuit-cache/bundles/circuit-spec-integration/references/rules.json",
    directRouting: ".circuit-cache/bundles/component-spec-audit/references/direct-routing.json",
    vendorQualifiers: ".circuit-cache/bundles/component-spec-audit/references/external-vendor-qualifiers.json",
    sourceCache: ".circuit-cache/sources",
  },
  inventoryProvider: { kind: "manual" },
  publication: {
    selection: "circuit/publication/selection.json",
    assets: "circuit/publication/assets.json",
    matrix: "circuit/publication/matrix.json",
  },
  cad: { enabled: false, libraryName: "zudo-bus" },
  validation: {},
  scan: { minimumSiteCanaries: 17, minimumSiteFiles: 20, positiveControlRecord: "c4749189", expectedWithheld: 0 },
} satisfies CircuitConfig;
