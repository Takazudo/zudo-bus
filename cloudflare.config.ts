// Deploy the checked, static zudo-doc artifact without rebundling it.
export default {
  worker: {
    name: "zudo-bus",
    compatibilityDate: "2026-12-12",
    domains: ["zudo-bus.zudolab.dev"],
    workersDev: false,
    previewUrls: false,
    assets: {
      htmlHandling: "auto-trailing-slash",
      notFoundHandling: "404-page",
    },
  },
};
