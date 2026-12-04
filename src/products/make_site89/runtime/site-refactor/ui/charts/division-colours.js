// The Division Stability palette, keyed by division so trace order cannot change it.
const DIVISION_COLOURS = {
  Makuuchi: "#1f77b4",
  Juryo: "#ff7f0e",
  Makushita: "#2ca02c",
  Sandanme: "#d62728",
  Jonidan: "#9467bd",
  Jonokuchi: "#8c564b",
};

const DIVISION_BY_PREFIX = new Map([
  ["Y", "Makuuchi"], ["O", "Makuuchi"], ["S", "Makuuchi"],
  ["K", "Makuuchi"], ["M", "Makuuchi"], ["J", "Juryo"],
  ["Ms", "Makushita"], ["Sd", "Sandanme"], ["Jd", "Jonidan"], ["Jk", "Jonokuchi"],
]);

function divisionForChii(chii) {
  const prefix = /^[A-Za-z]+/.exec(String(chii))?.[0];
  return DIVISION_BY_PREFIX.get(prefix) || "Other";
}

export { DIVISION_COLOURS, divisionForChii };
