// Original illustrative artwork, bundled locally. Keys match the backend craft IDs.
const images = {
  "thanjavur_doll": {
    "file": "thanjavur_doll.svg",
    "alt": "Two painted Thanjavur bobblehead dancing dolls with flared, rounded bases."
  },
  "arumbavur_wood_carving": {
    "file": "arumbavur_wood_carving.svg",
    "alt": "Carved wooden relief panel with a horse motif and floral temple-style border."
  },
  "nachiarkoil_kuthuvilakku": {
    "file": "nachiarkoil_kuthuvilakku.svg",
    "alt": "Tall turned brass kuthuvilakku with circular oil bowl, wick flames, and bird finial."
  },
  "mahabalipuram_stone_sculpture": {
    "file": "mahabalipuram_stone_sculpture.svg",
    "alt": "Granite elephant sculpture carved in relief-like three-dimensional form on a stone plinth."
  },
  "pattamadai_pai": {
    "file": "pattamadai_pai.svg",
    "alt": "Fine pale korai-grass woven mat with thin red and green border bands."
  },
  "toda_embroidery": {
    "file": "toda_embroidery.svg",
    "alt": "White Toda textile decorated with red and black stepped geometric embroidery."
  },
  "thanjavur_painting": {
    "file": "thanjavur_painting.svg",
    "alt": "Framed Tanjore-style devotional painting with gold relief ornament, halo and jewel-like accents."
  },
  "thanjavur_veenai": {
    "file": "thanjavur_veenai.svg",
    "alt": "Wooden Saraswati veena with large carved resonator, long fretted neck, strings and secondary gourd."
  },
  "chettinad_kottan": {
    "file": "chettinad_kottan.svg",
    "alt": "Handwoven palm-leaf Chettinad basket with interlaced natural and dyed strips."
  },
  "madurai_sungudi": {
    "file": "madurai_sungudi.svg",
    "alt": "Deep red Madurai Sungudi sari cloth with repeated small white tie-dye dots and contrast borders."
  },
  "bhavani_jamakkalam": {
    "file": "bhavani_jamakkalam.svg",
    "alt": "Heavy handwoven cotton jamakkalam floor rug with broad multicolored stripes and fringe."
  },
  "kallakurichi_wood_carving": {
    "file": "kallakurichi_wood_carving.svg",
    "alt": "Freestanding carved wooden devotional figurine with crown, ornaments and a carved pedestal."
  },
  "karuppur_kalamkari": {
    "file": "karuppur_kalamkari.svg",
    "alt": "Hand-painted Kalamkari textile panel with natural-dye red, green and black floral tree motifs."
  },
  "temple_jewellery_nagercoil": {
    "file": "temple_jewellery_nagercoil.svg",
    "alt": "Temple jewellery necklace and jhumka earrings with gold-toned settings and red/green stones."
  },
  "thanjavur_netti_works": {
    "file": "thanjavur_netti_works.svg",
    "alt": "Ivory-colored miniature temple tower built from carved and assembled lightweight netti plant pith."
  },
  "thanjavur_art_plate": {
    "file": "thanjavur_art_plate.svg",
    "alt": "Round Thanjavur art plate with concentric brass, copper and silver embossed decorative motifs."
  },
  "_fallback": {
    "file": "_fallback.svg",
    "alt": "Illustration unavailable for this craft."
  }
};

export function getCraftImage(craftId, base = "/") {
  const entry = Object.hasOwn(images, craftId) ? images[craftId] : images._fallback;
  const prefix = base.endsWith("/") ? base : `${base}/`;
  return { image: `${prefix}crafts/${entry.file}`, imageAlt: entry.alt };
}
