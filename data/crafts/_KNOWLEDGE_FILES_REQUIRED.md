# Knowledge Files Required

## Current Status

Sample structure created with one complete example (Thanjavur Doll).

## Required Files

For each of the 15 crafts, the following files are needed:

1. **knowledge.md** (PRIMARY - for RAG)
   - Comprehensive craft knowledge in Markdown format
   - This will be ingested into Amazon Bedrock Knowledge Base
   - Should include: history, materials, techniques, cultural significance, etc.

2. **knowledge.json** (METADATA)
   - Structured metadata for application use
   - craft_id, craft_name, state, district, category, materials, tools, etc.

3. **knowledge.pdf** (REFERENCE ONLY)
   - Documentation/reference copy
   - NOT for RAG ingestion (to avoid duplication)

## Craft List

1. ✅ Thanjavur Doll - COMPLETE (example)
2. ⏳ Arumbavur Wood Carving - PENDING
3. ⏳ Nachiarkoil Kuthuvilakku - PENDING
4. ⏳ Mahabalipuram Stone Sculpture - PENDING
5. ⏳ Pattamadai Pai - PENDING
6. ⏳ Toda Embroidery - PENDING
7. ⏳ Thanjavur Painting - PENDING
8. ⏳ Thanjavur Veenai - PENDING
9. ⏳ Chettinad Kottan - PENDING
10. ⏳ Madurai Sungudi - PENDING
11. ⏳ Bhavani Jamakkalam - PENDING
12. ⏳ Kallakurichi Wood Carving - PENDING
13. ⏳ Karuppur Kalamkari - PENDING
14. ⏳ Temple Jewellery of Nagercoil - PENDING
15. ⏳ Thanjavur Netti Works - PENDING

## Next Steps

1. Place the actual knowledge.md files for all 15 crafts in their respective directories
2. Create knowledge.json metadata files
3. (Optional) Add knowledge.pdf reference files
4. Update crafts_index.json with accurate metadata
5. Configure AWS Bedrock Knowledge Base
6. Ingest knowledge.md files into the Knowledge Base

## Important

- Use ONLY knowledge.md for RAG ingestion (avoid duplication)
- Ensure proper craft metadata in knowledge.json
- Keep structure consistent across all crafts
