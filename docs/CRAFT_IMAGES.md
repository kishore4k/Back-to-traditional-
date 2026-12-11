# Craft imagery

All artwork is original vector illustration created for this repository. It is illustrative, not documentary photography. No third-party photographs are embedded. Depictions are simplified interpretations based on the project craft metadata and research descriptions; exact motifs, materials and colors should not be treated as proof of GI authenticity. Existing research source links remain unchanged.

| Craft | Local asset |
|---|---|
| Thanjavur Doll | `public/crafts/thanjavur_doll.svg` |
| Arumbavur Wood Carving | `public/crafts/arumbavur_wood_carving.svg` |
| Nachiarkoil Kuthuvilakku | `public/crafts/nachiarkoil_kuthuvilakku.svg` |
| Mahabalipuram Stone Sculpture | `public/crafts/mahabalipuram_stone_sculpture.svg` |
| Pattamadai Pai | `public/crafts/pattamadai_pai.svg` |
| Toda Embroidery | `public/crafts/toda_embroidery.svg` |
| Thanjavur Painting | `public/crafts/thanjavur_painting.svg` |
| Thanjavur Veena | `public/crafts/thanjavur_veenai.svg` |
| Chettinad Kottan | `public/crafts/chettinad_kottan.svg` |
| Madurai Sungudi | `public/crafts/madurai_sungudi.svg` |
| Bhavani Jamakkalam | `public/crafts/bhavani_jamakkalam.svg` |
| Kallakurichi Wood Carving | `public/crafts/kallakurichi_wood_carving.svg` |
| Karuppur Kalamkari | `public/crafts/karuppur_kalamkari.svg` |
| Temple Jewellery of Nagercoil | `public/crafts/temple_jewellery_nagercoil.svg` |
| Thanjavur Netti Works | `public/crafts/thanjavur_netti_works.svg` |
| Thanjavur Art Plate | `public/crafts/thanjavur_art_plate.svg` |

Unknown IDs use `public/crafts/_fallback.svg`. Assets are served by Vite and respect `BASE_URL`. To use authentic photos, obtain appropriate reuse rights, add the images locally, update the mapping and label and record attribution.

Run `node --test tests/craft-images.test.mjs` for mapping checks.

## Verification

- All 16 indexed SVGs rendered successfully.
- Four Node mapping/asset tests passed.
- ESLint passed using the existing dependency tree.
- Vite build remains blocked in this environment by the unavailable Linux Rolldown native binding. Full browser rendering of the application is not verified.
- Backend source, knowledge data, LangChain/FAISS and AWS setup were not changed by this imagery update.
